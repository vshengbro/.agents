---
name: hyperlane
description: "Use when developing, refactoring, or releasing the Hyperlane Rust HTTP framework: workspace architecture, server/hook contracts, wire safety, opt-in plugins, CLI formatting, and release gates. Excludes ltpp.vip uploads."
license: MIT
---

# Hyperlane Architecture and Engineering Standards

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance, and `~/.agents/skills/git-standards` plus `~/.agents/skills/gh-pr-creation-workflow` for commits and PRs. Use `~/.agents/skills/hyperlane-upload` for ltpp.vip uploads.
2. **Root-Cause Redesign Over Patchwork**: Fix protocol, wire, and transport defects at their source in wire and core layers rather than adding route-level or plugin-level workarounds.
3. **Human Documentation Isolation**: Keep root `README.md`, crate `README.md` files, and `plugin/README.md` strictly free of `AGENTS.md`, `.agents/`, or AI skill references; follow the fixed `README.md` templates in `~/.agents/skills/agents-standards`.
4. **Source-of-Truth Discipline**: Resolve authoritative workspace crate membership and versions directly from root `Cargo.toml` and `cargo metadata --no-deps --format-version 1`.

## 2. Project Architecture & Standards

### Workspace Layer Boundaries

| Layer         | Path           | Architectural Responsibility                                                               |
| :------------ | :------------- | :----------------------------------------------------------------------------------------- |
| Facade        | `src/`         | Re-exports server core and procedural macros; contains no protocol or middleware logic     |
| Constants     | `constant/`    | Zero-dependency canonical HTTP protocol constants shared across the workspace              |
| Compression   | `compress/`    | Leaf bounded compression codecs and content-encoding negotiation without runtime coupling  |
| Wire Types    | `type/`        | RFC-compliant HTTP wire types, parsers, builders, and transport primitives                 |
| HTTP Client   | `request/`     | Standalone sync and async HTTP client layered on wire types without server-core coupling   |
| Server Core   | `core/`        | Multi-protocol async server engine (`HTTP/1.x`, `HTTP/2`, `HTTP/3`), router, and hooks     |
| Proc Macros   | `macros/`      | Procedural attribute macros for routing, lifecycle hooks, and middleware registration      |
| Developer CLI | `cli/`         | Workspace formatting (`hyperlane fmt`), project scaffolding, templates, and watch tooling  |
| Benchmarks    | `performance/` | Reproducible native and container throughput, latency, and allocation benchmark harness    |
| Plugin Suite  | `plugin/*/`    | Opt-in, mutually decoupled framework plugins with zero inter-plugin dependencies           |

### Core Engineering Standards

- **Acyclic Layering & Encapsulation**: Preserve strict one-way workspace dependencies from leaf constants/codecs through wire types to core, client, facade, and independent plugins. Keep internal transport, listener, TLS, and protocol modules crate-private, and keep public struct fields crate-private behind generated accessors.
- **Server, Hook & Wire Contracts**: Keep route and middleware registrations synchronous; propagate server bind failures without masking; accept `stream` before `ctx` in hooks; send response wire bytes before rejecting downstream pipelines; maintain strict RFC wire conformance, smuggling/CRLF rejection, decompression bounds, and keep-alive `Context` resets.
- **Opt-In Plugin Transparency**: Keep every plugin inactive and transparent (`Status::Continue`) when unconfigured, free of hook-priority collisions, and registered in root `Cargo.toml` and release CI workflows when publishable.
- **Hygienic Macros & Layered Formatter**: Emit fully qualified paths with zero `use` statements in proc macros; keep `hyperlane fmt` layered on `crate-cli` with double-run idempotency; exercise real wire bytes in protocol tests and reclaim all listeners and child processes on exit.

## 3. Verification & Delivery

```sh
cargo run -p hyperlane-cli -- fmt && cargo run -p hyperlane-cli -- fmt && cargo run -p hyperlane-cli -- fmt --check
crate fmt --check && cargo fmt --all -- --check
cargo clippy --workspace --all-features --all-targets -- -D warnings
cargo test --workspace --all-features
cargo check --release --workspace --all-features
```

- **Tier 2 Release Cascade**: Confirm upstream `ctares` crates are live before bumping `[workspace.package].version` and internal `[workspace.dependencies]` pins in `Cargo.toml`, run `crate sync` and double-pass `hyperlane fmt`, verify CI publish/release finishes green, then cascade to downstream Tier 3/4 repositories.
- Pass all structural, dependency-ordering, and pure-English gates in `~/.agents/skills/rust-standards`, `~/.agents/skills/agents-standards`, and `~/.agents/skills/git-standards` without bypassing git hooks.
