---
name: hyperlane
description: "Use when developing, refactoring, or releasing the Hyperlane Rust HTTP framework: workspace architecture, server/hook contracts, wire safety, opt-in plugins, CLI formatting, and release gates. Excludes ltpp.vip uploads."
license: MIT
---

# Hyperlane Architecture and Engineering Standards

Source baseline: Hyperlane `24.136.0` at `bd38be16d6f784abe60e2bce6087a4cc264bdd1c`.
Use the checked-out source, not crates.io or an older local checkout, as truth.

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

- Apply `~/.agents/skills/rust-standards` before editing `.rs` or `Cargo.toml`, `~/.agents/skills/unit-testing-standards` for test-first behavior coverage, `~/.agents/skills/agents-standards` for `AGENTS.md`/`README.md` governance, and `~/.agents/skills/git-standards` for commits and PRs.
- Keep root and crate READMEs free of `AGENTS.md`, `.agents/`, and AI-skill references.
- Fix protocol, wire, and transport defects in `type/`, `core/src/protocol/`, or the relevant codec—not in routes or plugins.
- Resolve workspace membership and versions from root `Cargo.toml` plus `cargo metadata --locked --no-deps --format-version 1`.
- Examples in this skill and its references are source-checked but **unverified (not compiled)** unless explicitly marked compiled. Do not present them as build-tested.

### Fast Path

```sh
git rev-parse HEAD
cargo metadata --locked --no-deps --format-version 1
cargo run --locked -p hyperlane-cli -- --help
cargo run --locked -p hyperlane-cli -- --version
```

1. Confirm the source HEAD/version and the 149 workspace members; 140 are `hyperlane-plugin-*` crates.
2. Trace consumer API from crate-root `pub use`/`pub mod`, then inspect the exported item and generated accessors.
3. For plugins, read [plugins.md](references/plugins.md) and [api-plugins.md](references/api-plugins.md): attribute hooks and explicit helpers have different attachment models.
4. For wire or macro changes, read [wire-behaviour.md](references/wire-behaviour.md), [contracts.md](references/contracts.md), and the matching macro reference before editing.
5. Run the checks in §3; report any example that was not compiled as unverified.

## 2. Project Architecture & Standards

| Layer | Path | Responsibility |
|---|---|---|
| Facade | `src/` | Re-exports `hyperlane-core` and `hyperlane-macros`; no protocol logic |
| Constants | `constant/` | Zero-dependency HTTP constants |
| Compression | `compress/` | Bounded Brotli/Deflate/Gzip codecs and fast hashing |
| Wire types | `type/` | HTTP types, parsers, builders, streams, WebSocket frames, concurrency helpers |
| HTTP client | `request/` | Sync/async client, connection pools, proxy and TLS support |
| Server core | `core/` | HTTP/1.x, HTTP/2, HTTP/3, router, hooks, OpenAPI metadata, TLS and transport |
| Proc macros | `macros/` | Route/lifecycle/middleware registration, handler injection, and static OpenAPI metadata |
| Developer CLI | `cli/` | `watch`, `new`, `template`, `fmt`, help and version |
| Benchmarks | `benchmarks/` | Reproducible native/container benchmark harness |
| Plugins | `plugin/*/` | Opt-in middleware, protocol and infrastructure crates |

Preserve one-way dependencies from constants/codecs through wire types to core, client, facade, and independent plugins. Keep transport, listener, TLS, and protocol modules crate-private. Encapsulate public data fields behind generated accessors by default; explicit external-consumer DTO/config exceptions such as CLI `Args` may keep public fields.

### API Map

- Core server/config/context/hooks: [api-core.md](references/api-core.md)
- HTTP wire types and generated accessors: [api-type.md](references/api-type.md)
- HTTP client: [api-request.md](references/api-request.md)
- Compression and constants: [api-compress.md](references/api-compress.md), [api-constant.md](references/api-constant.md)
- Proc macros and the OpenAPI derive: [api-macros.md](references/api-macros.md)
- Compile-time OpenAPI metadata and serving: [openapi.md](references/openapi.md)
- CLI library and commands: [api-cli.md](references/api-cli.md)
- Plugin inventory, attachment and initialization: [plugins.md](references/plugins.md), [api-plugins.md](references/api-plugins.md)
- Focused guides: [request](references/request.md), [response](references/response.md), [send](references/send.md), [stream](references/stream.md), [cookies](references/cookie.md), [WebSocket](references/websocket.md), [SSE](references/sse.md), [GraphQL](references/plugin-graphql.md), [MQ](references/plugin-mq.md)
- Operational checks: [pitfalls](references/pitfalls.md), [release flow](references/release-bump-flow.md), [bench](references/bench.md)

### Contracts and Error Handling

- Keep hook registration, validation, ordering, and installation explicit; attribute registration does not mutate a manually built server.
- Preserve HEAD-aware serialization, macro composition and send/flush ordering, explicit WebSocket handshakes, and the separation of OpenAPI metadata from routing and plugin initialization.
- Keep plugin initialization contracts explicit; uninitialized hooks remain transparent unless a plugin documents otherwise.
- Propagate bind/TLS/DNS/QUIC startup errors from `run().await?`; never replace them with `ServerControlHook::default()`.
- Use `try_*` methods when a missing header, query, cookie, route parameter, attribute, or JSON body is recoverable.
- Treat `Status::Reject` as pipeline control, not as a transport close. Connection closure is decided from keep-alive policy, `stream.closed`, and response headers.
- A missing route is not a parse error. Response middleware still runs; without a sender it may produce zero bytes, while a sender may emit the default response.
- Do not call private codec modules, private protocol modules, or crate-internal generated accessors.
- Detailed signatures, macro contracts, and hook invariants: [contracts.md](references/contracts.md).

## 3. Verification & Delivery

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
# CI and release gate
crate coverage --locked --line-threshold 100 --branch-threshold 100 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed
# Pre-commit hook
crate coverage --locked --line-threshold 99 --branch-threshold 99 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed
```

- Root `Cargo.lock` is tracked and authoritative for CI, release, and pre-commit validation. Use `--locked`; formatting or sync must leave it unchanged, and the pre-commit hook requires the staged lock to match the worktree.
- `hyperlane fmt` runs unified `crate-cli` formatting, workspace `cargo fmt` for workspace/`Cargo.toml` targets, Hyperlane attribute normalization, then a second `cargo fmt` only when attributes changed and not checking. A single non-manifest file skips the workspace `cargo fmt` passes. The pre-merge gate runs `crate fmt` and `hyperlane fmt` twice to prove double-run idempotency. CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; `dev`, `release`, `coverage`, `test`, and `bench` profiles disable incremental compilation.
- Release preparation must satisfy both source mandates: bump `[workspace.package].version` **and internal `[workspace.dependencies]` pins together**, then run `crate sync` and verify alignment/diffs. The `master` publish workflow also runs `crate sync`; that automation does not replace the aligned pre-merge release diff required by `AGENTS.md`. The workflow then runs formatting, publishing, and release jobs. `publish` requires successful `setup`, `check`, `tests`, `coverage`, `clippy`, and `build`; `release` additionally requires successful `publish`.
- Coverage thresholds differ by gate: CI requires 100% full and incremental line/branch coverage; the pre-commit hook requires 99% full and 100% incremental line/branch coverage (its banner still says 100%). Apply `~/.agents/skills/rust-standards` and `~/.agents/skills/unit-testing-standards` gates: test new behavior first under real wire bytes and never weaken assertions to pass.
- `PACKAGES` in the release workflow is release-note input, not publish order. Downstream repository cascades are external policy and are not established by this source tree.
- Pass structural, dependency-ordering, and pure-English gates without bypassing hooks. Verify remote SHA/content after any push performed by the integrating agent.
