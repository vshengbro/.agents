# Workspace, verification, release, and Tier 1 cascade evidence

## Source baseline

- Repository: `crates-dev/ctares`.
- Audited HEAD: `458466092c93645bca80286437286b4ac0b7bbbc`.
- Workspace version: `11.4.1`; edition `2024`; resolver `2` (`Cargo.toml:1-6,22-24`).
- The root is virtual: `[workspace.package]` and `[workspace]` exist, but no root `[package]`.
- `cargo metadata --no-deps --format-version 1` reports **35 workspace members**, all at version `11.4.1`.
- CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; `dev`, `release`, `test`, and `bench` profiles set `incremental = false` (`Cargo.toml:90-112`).

## Workspace members, order, and package names

Preserve the exact root `[workspace.members]` order (`Cargo.toml:24-60`):

| # | Member path | Package name |
| ---: | --- | --- |
| 1 | `bin-encode-decode` | `bin-encode-decode` |
| 2 | `chinese-identification-card` | `chinese-identification-card` |
| 3 | `clonelicious` | `clonelicious` |
| 4 | `compare-version` | `compare_version` |
| 5 | `future-fn` | `future-fn` |
| 6 | `instrument-level` | `instrument-level` |
| 7 | `lombok-macros` | `lombok-macros` |
| 8 | `jwt-service` | `jwt-service` |
| 9 | `recoverable-spawn` | `recoverable-spawn` |
| 10 | `std-macro-extensions` | `std-macro-extensions` |
| 11 | `tcp-request` | `tcp-request` |
| 12 | `tcplane` | `tcplane` |
| 13 | `udp` | `udp` |
| 14 | `udp-request` | `udp-request` |
| 15 | `chunkify` | `chunkify` |
| 16 | `recoverable-thread-pool` | `recoverable-thread-pool` |
| 17 | `system-time` | `system-time` |
| 18 | `color-output` | `color-output` |
| 19 | `crate-cli` | `crate-cli` |
| 20 | `color-log` | `color-log` |
| 21 | `tokio-broadcast` | `tokio-broadcast` |
| 22 | `stripe-pay-core` | `stripe-pay-core` |
| 23 | `stripe-pay-server` | `stripe-pay-server` |
| 24 | `stripe-pay-client` | `stripe-pay-client` |
| 25 | `atomic-circuit-breaker` | `atomic-circuit-breaker` |
| 26 | `cidr-radix` | `cidr-radix` |
| 27 | `token-bucket` | `token-bucket` |
| 28 | `atomic-snowflake` | `atomic-snowflake` |
| 29 | `wildcard-glob` | `wildcard-glob` |
| 30 | `ketama-hash-ring` | `ketama-hash-ring` |
| 31 | `bloom-bitset` | `bloom-bitset` |
| 32 | `jitter-backoff` | `jitter-backoff` |
| 33 | `utc-cron-expr` | `utc-cron-expr` |
| 34 | `dotenv-typed` | `dotenv-typed` |
| 35 | `hmac-sha256-sign` | `hmac-sha256-sign` |

The path `compare-version` has package name `compare_version`; preserve the path spelling in `[workspace.members]`. Root `README.md` and `AGENTS.md:9` independently state 35 crates. A comment in `crate-cli/src/publish/fn.rs:334` mentions "24 crates"; runtime publishing uses the current 35-member workspace order.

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

`AGENTS.md:54-58` defines this mandatory pre-merge sequence:

1. Run `cargo run -p crate-cli -- fmt` twice.
2. Require `cargo run -p crate-cli -- fmt --check` and `cargo fmt --all -- --check` to pass.
3. Pass `cargo clippy --workspace --all-features --all-targets -- -D warnings`, `cargo test --workspace --all-features`, `cargo check --release --workspace --all-features`, `python3 ~/.agents/skills/rust-standards/scripts/rust_pre_commit.py .`, and the mandatory `~/.agents/skills/unit-testing-standards` gates. Add `<crate>/tests/` behavior tests first for new behavior and never weaken expectations to obtain green.
4. Pass `cargo run --release -p crate-cli -- coverage --line-threshold 100 --branch-threshold 100 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed`.
5. Bump `[workspace.package].version`, run `cargo run -p crate-cli -- sync`, verify docs, and merge via PR before cascading downstream upgrades.

The repository hook `.githooks/pre-commit`:

- builds release `crate-cli` (`.githooks/pre-commit:25-28`);
- runs double `crate fmt` and auto-stages newly modified tracked files, not untracked files (`:50-72`);
- invokes staged Rust/TOML gates unless the global pre-commit wrapper is active (`:75-104`);
- runs both formatting checks, Clippy with `-D warnings`, workspace tests, the same 100% full/incremental line/branch coverage gate, and the release workspace check (`:106-139`).

Never bypass it.

### Commit-message hook

`.githooks/commit-msg` requires a message file and prefers the global `verify_english_only.py` verifier. Its self-contained fallback:

- strips comment lines and trailing blank lines, then rejects an empty message;
- requires a Conventional Commit subject using `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, or `revert`, with optional lowercase scope and optional `!`;
- requires `: ` followed by a lowercase letter or digit, a maximum subject length of 72 characters, and no trailing period;
- rejects any non-ASCII character on every non-comment line, not only the subject.

## CI and release workflow

`.github/workflows/rust.yml` has jobs `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release`:

- Formatting: `cargo fmt --all -- --check`, then `cargo run -p crate-cli -- fmt --check` (`rust.yml:72-75`).
- Tests: `cargo test --workspace --all-features -- --nocapture` (`:90-91`).
- Coverage: release `crate-cli`, nightly `llvm-tools-preview`, `cargo-llvm-cov`, and 100% full/incremental line/branch thresholds; base ref is the PR base or `HEAD~1`/`HEAD` for pushes (`:93-143`).
- Clippy: `cargo clippy --workspace --all-features --all-targets -- -D warnings` (`:145-160`).
- Release build: `cargo check --release --workspace --all-features` (`:162-176`).
- Publish runs only on `master` pushes after all gates pass. It runs `crate sync`, `crate fmt` twice, commits/pushes any resulting tracked changes, rechecks formatting and a clean tree, then runs `crate publish` (`:178-253`).
- Release waits for publish, creates or updates tag `v<version>`, builds a source archive, and creates or updates the GitHub release (`:255-379`).
- The workflow cache uses SHA-pinned `actions/cache` v4 (`rust.yml:30`).

Supporting global scripts are `~/.agents/skills/rust-standards/scripts/rust_pre_commit.py`, `~/.agents/skills/rust-standards/scripts/staged_file_gate.py`, `~/.agents/skills/rust-standards/scripts/verify_dep_order.py`, and `~/.agents/skills/git-standards/scripts/verify_english_only.py`.

## Release behavior

- `bump` updates `[workspace.package].version` for a shared-version workspace; run `sync` afterward to propagate it. It also supports single crates and heterogeneous virtual workspaces.
- `sync` updates existing `[workspace.dependencies]` entries whose `path` matches a member. It rewrites version literals to the shared root version, or the member version in a heterogeneous workspace, and renames aliases to the member's actual `[package].name`. It preserves unrelated TOML formatting and skips already-aligned entries.
- `publish` runs `sync`, resolves and validates member order, skips `publish = false`, retries per package, and returns `Vec<PublishResult>`. Already-published versions count as success for idempotent retries. Package publication uses `cargo publish --allow-dirty --no-verify`, so the preceding gates are the verification barrier.
- A release is not fully delivered until `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release` are green and the expected version is live on `crates.io`.

## Tier 1 downstream cascade

The available authoritative downstream sources are:

| Consumer | Source HEAD | Version | Direct ctares dependencies |
| --- | --- | --- | --- |
| `hyperlane` | `cd1bf39bdcc26d67fd0c365da8a17930274f7548` | `23.6.1` | `crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast` at `11.4.1` |
| `euv` | `1ce61a7f3acca0758ce71e1adb3f21530db097a8` | `0.73.1` | `crate-cli`, `lombok-macros` at `11.4.1`; `hyperlane`, `hyperlane-plugin-sse` at `23.6.1` |

Evidence:

- `hyperlane/Cargo.toml:14-15` gives version `23.6.1`; `:112`, `:118`, `:121`, and `:123` pin the four direct ctares crates to `11.4.1`.
- `euv/Cargo.toml:14-15` gives version `0.73.1`; `:66` and `:70` pin `crate-cli` and `lombok-macros` to `11.4.1`.
- `euv/cli/Cargo.toml:22-24` enables `hyperlane` and `hyperlane-plugin-sse` through the default `update-server` feature; `:36-37` marks both dependencies optional. `euv/Cargo.toml:67,73` pins both to `23.6.1`.

All six direct ctares pins are already `11.4.1` in the audited sources. The verified Tier 1 cascade order remains:

1. Publish and verify the intended ctares shared version.
2. Upgrade and publish `hyperlane` against the new ctares crates.
3. Upgrade and publish `euv` against both the new ctares crates and the upgraded `hyperlane` crates.

The available authoritative sources do not contain manifests for `hyperlane-quick-start`, `commerce-suite`, or `web-frameworks`. Resolve later-tier consumers and ordering from their current manifests before cascading.

## Current source-documentation mismatches

- `crate-cli/README.md` shows `crate bump minor`, but the parser accepts bump flags only and ignores unknown positional arguments. Use `crate bump --minor`.
- `crate-cli/src/publish/fn.rs:334` mentions "24 crates"; the current workspace has 35 members.
- Coverage help describes `--target-dir` as forwarded; implementation sets `CARGO_TARGET_DIR` and `CARGO_LLVM_COV_TARGET_DIR` instead.

## Source evidence index

- Workspace shape and order: `Cargo.toml:1-6,22-60`; `AGENTS.md:9,28-38`.
- Public CLI surface: `crate-cli/Cargo.toml:14-16`; `crate-cli/src/lib.rs:7-28`.
- Mandatory local gates: `AGENTS.md:54-58`; `.githooks/pre-commit:25-139`.
- CI gates and publication: `.github/workflows/rust.yml:58-253`.
- GitHub release creation: `.github/workflows/rust.yml:255-379`.
- Downstream pins: `hyperlane/Cargo.toml:112,118,121,123`; `euv/Cargo.toml:66-73`; `euv/cli/Cargo.toml:22-24,34-38`.
