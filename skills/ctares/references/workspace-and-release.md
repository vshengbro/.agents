# Workspace, verification, release, and Tier 1 cascade evidence

## Source baseline

- Repository: `crates-dev/ctares`.
- Audited HEAD: `c63dd24c527ff2394c6b982c4d5858312a6ca046`.
- Workspace version: `11.4.0`; edition `2024`; resolver `2` (`Cargo.toml`).
- The root is virtual: `[workspace.package]` and `[workspace]` exist, but no root `[package]`.
- `cargo metadata --no-deps --format-version 1` reports **35 workspace members**, all at version `11.4.0`.

## Workspace members and order

Preserve the exact root `[workspace.members]` order:

```text
bin-encode-decode
chinese-identification-card
clonelicious
compare-version
future-fn
instrument-level
lombok-macros
jwt-service
recoverable-spawn
std-macro-extensions
tcp-request
tcplane
udp
udp-request
chunkify
recoverable-thread-pool
system-time
color-output
crate-cli
color-log
tokio-broadcast
stripe-pay-core
stripe-pay-server
stripe-pay-client
atomic-circuit-breaker
cidr-radix
token-bucket
atomic-snowflake
wildcard-glob
ketama-hash-ring
bloom-bitset
jitter-backoff
utc-cron-expr
dotenv-typed
hmac-sha256-sign
```

The member path `compare-version` has package name `compare_version`; preserve the path spelling in `[workspace.members]`. Root `README.md` and `AGENTS.md` independently state 35 crates. A historical comment in `crate-cli/src/publish/fn.rs` mentions “24 crates”; it is not the current membership count and must not be copied into skills or docs.

Actual workspace-local dependency edges reported by `cargo metadata`:

```text
jwt-service -> lombok-macros
tcp-request -> lombok-macros
tcplane -> lombok-macros
udp -> lombok-macros
udp-request -> lombok-macros
chunkify -> lombok-macros
recoverable-thread-pool -> lombok-macros
recoverable-thread-pool -> recoverable-spawn
color-output -> lombok-macros
color-output -> system-time
crate-cli -> color-output
crate-cli -> lombok-macros
color-log -> lombok-macros
color-log -> system-time
stripe-pay-core -> lombok-macros
stripe-pay-server -> lombok-macros
stripe-pay-server -> stripe-pay-core
stripe-pay-client -> lombok-macros
stripe-pay-client -> stripe-pay-core
```

`resolve_publish_order` uses member declaration order, validates that each local dependency precedes its dependent, and positions a root package when member dependencies require it. The current virtual root has no root package.

## Verification gates

`AGENTS.md` defines this mandatory pre-merge sequence:

1. Run `cargo run -p crate-cli -- fmt` twice.
2. Require `cargo run -p crate-cli -- fmt --check` and `cargo fmt --all -- --check` to pass.
3. Pass `cargo clippy --workspace --all-features --all-targets -- -D warnings`, `cargo test --workspace --all-features`, `cargo check --release --workspace --all-features`, `python3 ~/.agents/skills/rust-standards/scripts/rust_pre_commit.py .`, and the mandatory `~/.agents/skills/unit-testing-standards` gates. Add `<crate>/tests/` behavior tests first for new behavior and never weaken expectations to obtain green.
4. Pass `cargo run --release -p crate-cli -- coverage --line-threshold 100 --branch-threshold 100 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed`.
5. Bump `[workspace.package].version`, run `cargo run -p crate-cli -- sync`, verify docs, and merge via PR before cascading downstream upgrades.

The repository hook `.githooks/pre-commit` runs double `crate fmt`, both formatting checks, Clippy with `-D warnings`, workspace tests, the same 100% full/incremental line/branch coverage gate, and the release workspace check. It builds release `crate-cli`, may auto-stage newly formatter-created changes, and invokes staged Rust/TOML gates unless the global pre-commit wrapper is already active. Never bypass it.

### Commit-message hook

`.githooks/commit-msg` requires a message file and prefers the global `verify_english_only.py` verifier. Its self-contained fallback:

- strips comment lines and trailing blank lines, then rejects an empty message;
- requires a Conventional Commit subject using `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, or `revert`, with optional lowercase scope and optional `!`;
- requires `: ` followed by a lowercase letter or digit, a maximum subject length of 72 characters, and no trailing period;
- rejects any non-ASCII character on every non-comment line, not only the subject.

CI `.github/workflows/rust.yml` has jobs `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release`:

- Formatting: `cargo fmt --all -- --check`, then `cargo run -p crate-cli -- fmt --check`.
- Tests: `cargo test --workspace --all-features -- --nocapture`.
- Coverage: release `crate-cli`, nightly `llvm-tools-preview`, `cargo-llvm-cov`, and 100% full/incremental line/branch thresholds; base ref is the PR base or `HEAD~1`/`HEAD` for pushes.
- Clippy: `cargo clippy --workspace --all-features --all-targets -- -D warnings`.
- Release build: `cargo check --release --workspace --all-features`.

Supporting global scripts are `~/.agents/skills/rust-standards/scripts/rust_pre_commit.py`, `~/.agents/skills/rust-standards/scripts/staged_file_gate.py`, `~/.agents/skills/rust-standards/scripts/verify_dep_order.py`, and `~/.agents/skills/git-standards/scripts/verify_english_only.py`.

## Release behavior

- `bump` updates `[workspace.package].version` for a shared-version workspace; run `sync` afterward to propagate it. It also supports single crates and heterogeneous virtual workspaces.
- `sync` updates existing `[workspace.dependencies]` entries whose `path` matches a member. It rewrites version literals to the shared root version (or the member version in a heterogeneous workspace) and renames aliases to the member's actual `[package].name`. It preserves unrelated TOML formatting and skips already-aligned entries.
- `publish` runs `sync`, resolves and validates member order, skips `publish = false`, retries per package, and returns `Vec<PublishResult>`. Already-published versions count as success for idempotent retries.
- On `master`, CI builds `crate`, runs `sync`, runs `fmt` twice, commits/pushes any resulting changes, rechecks formatting and a clean tree, publishes, and creates the release. Format workflows before push so CI does not need to commit workflow edits with `GITHUB_TOKEN`.
- A release is not fully delivered until `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release` are green and the expected version is live on `crates.io`.

## Tier 1 downstream cascade

The available authoritative downstream sources are:

| Consumer | Source HEAD | Version | Direct ctares dependencies |
| --- | --- | --- | --- |
| `hyperlane` | `2748202b1b32b42730b1be121cf45ae4b7aa44d3` | `23.6.0` | `crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast` |
| `euv` | `3a4ce8630a88648cb06bd5a8182d53f6bdc74554` | `0.62.0` | `crate-cli`, `lombok-macros` |

Evidence: `hyperlane/Cargo.toml`, its member manifests and `[workspace.dependencies]`, and the corresponding `euv` manifests in the synchronized source set. All four direct ctares pins and the euv `crate-cli` pin are `11.4.0`.

`euv` also depends on optional `hyperlane = 23.6.0` and `hyperlane-plugin-sse = 23.6.0` through `update-server = ["dep:hyperlane", "dep:hyperlane-plugin-sse"]` in `euv-cli`. Therefore the verified Tier 1 cascade order is:

1. Publish and verify ctares `11.4.0` (or the intended next shared version).
2. Upgrade and publish `hyperlane` against the new ctares crates.
3. Upgrade and publish `euv` against both the new ctares crates and the upgraded `hyperlane` crates.

The available authoritative sources do not contain manifests for `hyperlane-quick-start`, `commerce-suite`, or `web-frameworks`. Do not assert Tier 3/4 assignments from stale prose; resolve later-tier consumers and ordering from their current manifests before cascading.

## Known source-documentation mismatches

- `crate-cli/README.md` shows `crate bump minor`, but the parser accepts bump flags only and ignores unknown positional arguments. Use `crate bump --minor`.
- `crate-cli/src/publish/fn.rs` contains a historical “24 crates” comment. Runtime publishing uses the current 35-member workspace order.
- Older skill text described CI Clippy as lacking `-D warnings`; the pinned workflow now includes it and also has a mandatory `coverage` job.
