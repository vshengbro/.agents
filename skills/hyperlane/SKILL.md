---
name: hyperlane
description: "Use when developing, refactoring, or releasing the Hyperlane Rust HTTP framework: workspace architecture, server/hook contracts, wire safety, opt-in plugins, CLI formatting, and release gates. Excludes ltpp.vip uploads."
license: MIT
---

# Hyperlane Architecture and Engineering Standards

## Index

§1 Source and mandatory rules · §2 Fast path · §3 Architecture · §4 API map · §5 Contracts · §6 Errors · §7 Verification and release

## 1. Source and mandatory rules

- Baseline: Hyperlane `23.6.1` at `cd1bf39bdcc26d67fd0c365da8a17930274f7548`. Use the checked-out source, not crates.io or an older local checkout, as truth.
- Apply `~/.agents/skills/rust-standards` before editing `.rs` or `Cargo.toml`, `~/.agents/skills/unit-testing-standards` for test-first behavior coverage, `~/.agents/skills/agents-standards` for `AGENTS.md`/`README.md` governance, and `~/.agents/skills/git-standards` for commits and PRs.
- Keep root and crate READMEs free of `AGENTS.md`, `.agents/`, and AI-skill references.
- Fix protocol, wire, and transport defects in `type/`, `core/src/protocol/`, or the relevant codec—not in routes or plugins.
- Resolve workspace membership and versions from root `Cargo.toml` plus `cargo metadata --locked --no-deps --format-version 1`.
- Examples in this skill and its references are source-checked but **unverified (not compiled)** unless explicitly marked compiled. Do not present them as build-tested.

## 2. Fast path

```sh
cargo metadata --locked --no-deps --format-version 1
cargo run --locked -p hyperlane-cli -- --help
cargo run --locked -p hyperlane-cli -- --version
```

1. Confirm the source HEAD/version and the 49 workspace members; 40 are `hyperlane-plugin-*` crates.
2. Trace consumer API from crate-root `pub use`/`pub mod`, then inspect the exported item and generated accessors.
3. For plugins, read `references/plugins.md` and `references/api-plugins.md`: attribute hooks and explicit helpers have different attachment models.
4. For wire or macro changes, read `references/wire-behaviour.md` and the matching macro reference before editing.
5. Run the checks in §7; report any example that was not compiled as unverified.

## 3. Architecture

| Layer | Path | Responsibility |
|---|---|---|
| Facade | `src/` | Re-exports `hyperlane-core` and `hyperlane-macros`; no protocol logic |
| Constants | `constant/` | Zero-dependency HTTP constants |
| Compression | `compress/` | Bounded Brotli/Deflate/Gzip codecs and `XxHash3_64` |
| Wire types | `type/` | HTTP types, parsers, builders, streams, WebSocket frames, concurrency helpers |
| HTTP client | `request/` | Sync/async client, connection pools, proxy and TLS support |
| Server core | `core/` | HTTP/1.x, HTTP/2, HTTP/3, router, hooks, OpenAPI metadata, TLS and transport |
| Proc macros | `macros/` | Route/lifecycle/middleware registration, handler injection, and static OpenAPI metadata |
| Developer CLI | `cli/` | `watch`, `new`, `template`, `fmt`, help and version |
| Benchmarks | `performance/` | Reproducible native/container performance harness |
| Plugins | `plugin/*/` | Opt-in middleware, protocol and infrastructure crates |

Preserve one-way dependencies from constants/codecs through wire types to core, client, facade, and independent plugins. Keep transport, listener, TLS, and protocol modules crate-private. Encapsulate public data fields behind generated accessors by default; explicit external-consumer DTO/config exceptions such as CLI `Args` may keep public fields.

## 4. API map

- Core server/config/context/hooks: [api-core](references/api-core.md)
- HTTP wire types and generated accessors: [api-type](references/api-type.md)
- HTTP client: [api-request](references/api-request.md)
- Compression and constants: [api-compress](references/api-compress.md), [api-constant](references/api-constant.md)
- All 80 proc macros (79 attributes/functions plus the `OpenApiSchema` derive): [api-macros](references/api-macros.md)
- Compile-time OpenAPI metadata and serving: [openapi](references/openapi.md)
- CLI library and commands: [api-cli](references/api-cli.md)
- Plugin inventory, attachment and initialization: [plugins](references/plugins.md), [api-plugins](references/api-plugins.md)
- Focused guides: [request](references/request.md), [response](references/response.md), [send](references/send.md), [stream](references/stream.md), [cookies](references/cookie.md), [WebSocket](references/websocket.md), [SSE](references/sse.md), [GraphQL](references/plugin-graphql.md), [MQ](references/plugin-mq.md)
- Operational checks: [pitfalls](references/pitfalls.md), [release flow](references/release-bump-flow.md), [bench](references/bench.md)

## 5. Contracts that must not drift

- `ServerHook::new(&mut Stream, &mut Context)` and `handle(self, &mut Stream, &mut Context)` are async; registration methods on `Server` are synchronous.
- `Server::run().await` returns `Result<ServerControlHook, Box<ServerError>>`; it starts listeners and does not wait for shutdown.
- Attribute macros submit `HookType` values to `inventory`. `#[hyperlane(server: Server)]` collects, validates and sorts them. A manually built `Server` must collect, validate, sort, and install them explicitly; adding a dependency alone does not mutate an existing server.
- Smaller hook orders run first. `None` sorts before `Some(isize)`; uniqueness is checked per hook kind.
- No-argument `#[try_send]` discards the `Result`. No-argument `#[send]` calls `ctx.try_send_response(stream).await.unwrap()` and panics on the first error; there is no NUL-byte retry.
- `#[try_get_http_request]` and `#[try_get_websocket_request]` loop until read failure/closure and append the final `Status::Continue`; decorated bodies must not end with an unsemicolonized tail expression. The HTTP form without a variable fills the current request in place; the WebSocket form stores each payload in the request body.
- `prologue_hooks`/`epilogue_hooks` await each expression and discard its return value; returning `Status::Reject` from such a helper does not reject the pipeline.
- `epilogue_macros` executes generated statements in macro-list order; use `try_send, flush` when the response must be sent before flushing. Direct `#[try_flush]` / `#[flush]` inject at function entry; `prologue_macros` forces every listed injection before the body, while `epilogue_macros` places it after the body.
- Prefer `ctx.build_response()` or `ctx.try_send_response(stream)` for HEAD-aware serialization. Explicit `stream.send(...)` writes bytes verbatim.
- Neither core WebSocket helpers nor `hyperlane-plugin-websocket` sends the `101` handshake automatically; applications must send it before entering the WebSocket read/broadcast loop.
- `#[closed]` is not a closed-connection detector: it injects `stream.set_closed(true)` at function entry, before the body.
- `#[openapi]` only registers static metadata; it does not register a route or install a plugin. Apply `#[route]` separately, and initialize `OpenApiPlugin` before `#[hyperlane(server: Server)]` installs `OpenapiHook`. `#[derive(OpenApiSchema)]` emits `OPENAPI_SCHEMA_NAME` and `OPENAPI_SCHEMA_JSON`; attach them with `request_schema = Type` or `response(status = 200, schema = Type)`.
- All 48 attribute-registered plugin hooks return `Status::Continue` when uninitialized. Explicit helpers and special plugins follow their own contracts (for example, negotiate can still perform default compression negotiation before initialization). Read each `init` signature and plugin contract; fallible initializers may validate before returning an existing singleton.

## 6. Error handling

- Propagate bind/TLS/DNS/QUIC startup errors from `run().await?`; never replace them with `ServerControlHook::default()`.
- Use `try_*` methods when a missing header, query, cookie, route parameter, attribute, or JSON body is recoverable.
- Treat `Status::Reject` as pipeline control, not as a transport close. Connection closure is decided from keep-alive policy, `stream.closed`, and response headers.
- A missing route is not a parse error. Response middleware still runs; without a sender it may produce zero bytes, while a sender may emit the default response.
- Do not call private codec modules, private protocol modules, or crate-internal generated accessors.

## 7. Verification and release

```sh
crate fmt
crate fmt
cargo run --locked -p hyperlane-cli -- fmt
cargo run --locked -p hyperlane-cli -- fmt
crate fmt --check
cargo run --locked -p hyperlane-cli -- fmt --check
cargo fmt --all -- --check
git diff --exit-code -- Cargo.lock
cargo clippy --locked --workspace --all-features --all-targets -- -D warnings
cargo test --locked --workspace --all-features
cargo check --locked --release --workspace --all-features
crate coverage --locked --line-threshold 100 --branch-threshold 100 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed
```

- Root `Cargo.lock` is tracked and authoritative for CI, release, and pre-commit validation. Use `--locked`; formatting or sync must leave it unchanged, and the pre-commit hook requires the staged lock to match the worktree.
- `hyperlane fmt` runs unified `crate-cli` formatting, workspace `cargo fmt` for workspace/`Cargo.toml` targets, Hyperlane attribute normalization, then a second `cargo fmt` only when attributes changed and not checking. A single non-manifest file skips the workspace `cargo fmt` passes. CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; `dev`, `release`, `test`, and `bench` profiles disable incremental compilation.
- Release preparation must satisfy both source mandates: bump `[workspace.package].version` **and internal `[workspace.dependencies]` pins together**, then run `crate sync` and verify alignment/diffs. The `master` publish workflow also runs `crate sync`; that automation does not replace the aligned pre-merge release diff required by `AGENTS.md`. The workflow then runs formatting, publishing, and release jobs. `publish` requires successful `setup`, `check`, `tests`, `coverage`, `clippy`, and `build`; `release` additionally requires successful `publish`.
- `crate coverage` with 100% full and incremental line/branch thresholds is mandatory. Apply `~/.agents/skills/rust-standards` and `~/.agents/skills/unit-testing-standards` gates: test new behavior first under real wire bytes and never weaken assertions to pass.
- `PACKAGES` in the release workflow is release-note input, not publish order. Downstream repository cascades are external policy and are not established by this source tree.
- Pass structural, dependency-ordering, and pure-English gates without bypassing hooks. Verify remote SHA/content after any push performed by the integrating agent.
