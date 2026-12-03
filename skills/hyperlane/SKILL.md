---
name: hyperlane
description: "Use when implementing or debugging the Hyperlane Rust HTTP framework: server routes, lifecycle hooks, Context, request targets, the plugin crates, or the perf harness. Publishing to ltpp.vip uses hyperlane-upload instead."
license: MIT
metadata:
  hermes:
    related_skills: [rust-standards, git-standards]
---

# Hyperlane workspace standards and workflow

> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.

## Source of truth

- Load `rust-standards` before editing Rust or Cargo files. Verify claims against the source tree, `cargo metadata --no-deps --format-version 1`, macro expansion, tests, or real CLI output; cached references are secondary.
- The baseline has **49 packages**, including **40 `hyperlane-plugin-*` crates**; `cargo metadata` reports 49 workspace members including the root package. Every package is `23.3.0`.
- The source tree has `CLAUDE.md`, not a root `AGENTS.md`. Cross-repository tier/cascade policy and `verify_english_only.py` are external policy, not verified Hyperlane facts.

## Non-negotiable invariants

1. **Registration is synchronous.** `Server::route`, `request_middleware`, `response_middleware`, `server_config`, and `request_config` return `&mut Self`; never append `.await`.
2. **Startup failures are real.** `Server::run().await` returns `Result<ServerControlHook, Box<ServerError>>`; propagate it with `?` or match it. Never replace it with `unwrap_or_default()`.
3. **Hooks take `stream` first.** Implement `async fn new(&mut Stream, &mut Context) -> Self` and `async fn handle(self, &mut Stream, &mut Context) -> Status`.
4. **Serialize for the wire method.** Prefer `ctx.build_response()` or `ctx.try_send_response(stream).await`. They preserve the original wire `HEAD` even if middleware rewrites the request method. A HEAD response has no body, but may generate `Content-Length` for a nonempty, non-SSE, unencoded representation.
5. **Bodyless statuses stay bodyless.** `1xx`, `204`, `205`, and `304` never serialize a body through `build()` / `build_into()`; `205` emits `Content-Length: 0`.
6. **Keep limits layered.** Codec decode cap: 64 MiB. Compression plugin default decoded-request cap: 16 MiB, checked after full decode. Core default request body cap: 2 MiB (`low_security`: `usize::MAX`; `high_security`: 1 MiB). Chunk metadata bounds: 8 KiB line, 64 KiB extensions, 64 KiB trailers.
7. **Pipeline order is fixed.** `CompiledPipeline::run_request` records original HEAD, resets response/params/attributes/target, runs request middleware, resolves the route, runs the route if matched, then runs response middleware, then decides keep-alive.
8. **`Status::Reject` stops later hooks; it does not force-close.** Keep-alive depends on the request, stream closed state, and response `Connection` policy. A missing route still reaches response middleware; a sender there may produce a default 200.
9. **Macro error semantics are narrow.** No-argument `#[try_send]` discards the `Result`; no-argument `#[send]` retries with one NUL byte and panics only if that second send fails. Use explicit `try_send_response` when errors must be handled.
10. **Keep internals internal.** `listener`, `protocol`, and `tls` stay `pub(crate)`. Public data fields stay crate-internal with generated accessors. Plugins remain opt-in.

## Shortest path: minimal server

```rust
use hyperlane::*;

struct HealthRoute;
impl ServerHook for HealthRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self { Self }
    async fn handle(self, _: &mut Stream, ctx: &mut Context) -> Status {
        ctx.get_mut_response().set_status_code(200).set_body("ok");
        Status::Continue
    }
}

struct SenderMiddleware;
impl ServerHook for SenderMiddleware {
    async fn new(_: &mut Stream, _: &mut Context) -> Self { Self }
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        if ctx.try_send_response(stream).await.is_err() {
            stream.set_closed(true);
            return Status::Reject;
        }
        Status::Continue
    }
}

#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    let mut server: Server = Server::default();
    server
        .response_middleware::<SenderMiddleware>()
        .route::<HealthRoute>("/health");
    let control: ServerControlHook = server.run().await?;
    control.wait().await;
    Ok(())
}
```

A route that sends with `#[send]` already writes the response; do not also install a sender for that route. For manual sends, handle `try_send` / `try_flush` errors and mark the stream closed when the connection is unusable.

## API map

- Server, hooks, lifecycle, internal layout: [api-core](references/api-core.md), [process](references/process.md), [field-visibility](references/field-visibility.md).
- Request/response/stream/cookie types: [api-type](references/api-type.md), [request](references/request.md), [response](references/response.md), [stream](references/stream.md), [cookie](references/cookie.md).
- Sending, HEAD, wire limits: [send](references/send.md), [wire-behaviour](references/wire-behaviour.md), [pitfalls](references/pitfalls.md).
- Macros: [api-macros](references/api-macros.md), [send/flush](references/hyperlane-macros-send-flush.md), [composition](references/hyperlane-macros-composition.md).
- Client and compression: [api-request](references/api-request.md), [api-compress](references/api-compress.md), [api-constant](references/api-constant.md).
- Plugins: [plugins](references/plugins.md), [negotiate](references/plugin-negotiate.md), [compression notes](references/plugins.md#compression-and-negotiate-coexist).
- CLI, bench, release: [api-cli](references/api-cli.md), [bench](references/bench.md), [release](references/release-bump-flow.md), [caret bumps](references/minor-bump-ci-red-by-design.md).

## Formatting workflow

`hyperlane fmt` is not a thin alias for `cargo fmt`:

1. `crate_cli::execute_unified_fmt` formats text files, derives, and runs `cargo fmt`.
2. Workspace `cargo fmt` runs for manifest/workspace targets.
3. Hyperlane normalizes attribute macros.
4. Only when normalization changed Rust files and `--check` is absent, it runs workspace `cargo fmt` again.

Use one formatting pass, then the CI gates:

```sh
cargo run -p hyperlane-cli -- fmt
crate fmt --check
cargo run -p hyperlane-cli -- fmt --check
cargo fmt --all -- --check
cargo clippy --workspace --all-features --all-targets
cargo test --workspace --all-features
cargo check --release --workspace --all-features
```

CI does not pass `-D warnings` to clippy; add it locally as a stricter optional gate. Protocol changes require real request/response byte assertions and cleanup of every task-owned listener/process.

## Release workflow

1. Bump only `[workspace.package].version` in root `Cargo.toml`; internal path-dependency pins are synchronized by CI.
2. On `master`, the `publish` job runs `crate sync`, `crate fmt`, then `./target/release/hyperlane fmt`; if changed, it commits `chore: sync workspace member deps and apply crate fmt and hyperlane fmt`.
3. Publishing is `crate publish`. The release job's 49-entry `PACKAGES` array builds release notes; it is not the publish-order input.
4. Verify the auto-sync commit and tag before downstream work. Any downstream cascade is external policy and must be verified in that repository.

## Documentation governance

Update root `README.md`, the affected crate README, and `plugin/README.md` when public behavior changes. Keep this entry point at or below 160 lines and put API detail in references. Do not add historical execution logs or unverified cross-repository requirements.
