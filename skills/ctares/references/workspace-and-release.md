# Workspace, verification, and release evidence

## Workspace baseline

- Root version `11.2.0`, edition `2024`, resolver `2`: `Cargo.toml:1-3`, `Cargo.toml:22-23`.
- The root is virtual: it declares `[workspace.package]` and `[workspace]`, but no root `[package]` (`Cargo.toml:1-106`).
- There are **35 members**, in this exact order (`Cargo.toml:24-60`):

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

The member path `compare-version` has package name `compare_version`; preserve the path spelling in `[workspace.members]`. Root `README.md:23` and `AGENTS.md:9` independently state 35 crates.

## Verification gates

The repository's mandatory local sequence is defined in `AGENTS.md:56-60`:

1. Run `cargo run -p crate-cli -- fmt` twice.
2. Run `cargo run -p crate-cli -- fmt --check` and `cargo fmt --all -- --check`.
3. Run `cargo clippy --workspace --all-features --all-targets -- -D warnings`, `cargo test --workspace --all-features`, and `cargo check --release --workspace --all-features`.
4. Apply the Rust, agent-documentation, and Git standards before delivery.

CI uses the same workspace scope but is not byte-for-byte identical to the local gate list:

- Formatting: `cargo fmt --all -- --check`, then `cargo run -p crate-cli -- fmt --check` (`.github/workflows/rust.yml:57-74`).
- Tests: `cargo test --workspace --all-features -- --nocapture` (`.github/workflows/rust.yml:76-90`).
- Clippy: `cargo clippy --workspace --all-features --all-targets` without `-D warnings` (`.github/workflows/rust.yml:92-107`). The local `-D warnings` gate is stricter and remains mandatory.
- Release build: `cargo check --release --workspace --all-features` (`.github/workflows/rust.yml:109-123`).

The supporting scripts exist at `~/.agents/skills/rust-standards/scripts/staged_file_gate.py`, `~/.agents/skills/rust-standards/scripts/verify_dep_order.py`, and `~/.agents/skills/git-standards/scripts/verify_english_only.py`.

## Release behavior

- `bump` updates `[workspace.package].version` for a shared-version workspace; `sync` propagates that version and canonical aliases to existing `[workspace.dependencies]` entries (`crate-cli/src/bump/fn.rs:430-499`; `crate-cli/src/sync/fn.rs:190-213`).
- `publish` runs `sync`, resolves `[workspace.members]` order, validates local dependency constraints, skips `publish = false`, and returns per-package results (`crate-cli/src/publish/fn.rs:309-329`, `crate-cli/src/publish/fn.rs:560-628`).
- Already-published versions are treated as success for idempotent retries (`crate-cli/src/publish/fn.rs:331-354`).
- On `master`, CI builds `crate`, runs `sync`, runs `fmt` twice, commits/pushes any resulting changes, checks formatting and a clean tree, publishes, and creates the release (`.github/workflows/rust.yml:125-207`, `.github/workflows/rust.yml:246-326`).

## Downstream cascade facts

Verified direct consumers in the available downstream checkouts:

| Consumer | Direct ctares dependencies | Evidence |
| --- | --- | --- |
| `hyperlane` | `crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast` | `hyperlane/Cargo.toml:113-124` |
| `euv` | `crate-cli`, `lombok-macros` | `euv/Cargo.toml:66-70` |

`euv` also depends on `hyperlane` (`euv/Cargo.toml:67`), so a combined cascade must publish/upgrade `hyperlane` before `euv`.

The available authoritative sources do not contain manifests for `hyperlane-quick-start`, `commerce-suite`, or `web-frameworks`. Their Tier 3/4 assignments are therefore not asserted here; resolve later-tier consumers from current manifests before cascading.

## Known source-documentation mismatches

- `crate-cli/README.md:42` shows `crate bump minor`, but the parser accepts bump flags only and ignores unknown positional arguments (`crate-cli/src/config/fn.rs:18-75`).
- `crate-cli/src/publish/fn.rs:338-340` still mentions “24 crates” in a historical comment. Runtime publishing uses the current 35-member workspace order.
