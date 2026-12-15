---
name: ctares
description: "Use when maintaining the ctares Rust workspace, crate-cli formatter and public library, lombok-macros, raw-ptr-cast, or coordinating Tier 1 dependency-ordered releases. Excludes downstream framework implementation."
license: MIT
---

# ctares workspace standards and workflow

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

- Load `~/.agents/skills/rust-standards` before editing Rust or `Cargo.toml`; load `~/.agents/skills/unit-testing-standards` for behavior changes.
- Add behavior tests under `<crate>/tests/` before implementation; cover boundaries and failures, and never weaken assertions or skip cases to obtain green.
- Treat root `Cargo.toml`, `cargo metadata --no-deps --format-version 1`, and the pinned source HEAD as fact over prose.
- Keep workspace dependencies acyclic and member order dependency-safe for publishing.
- Keep unified formatting, derive sorting, and coverage behavior in `crate-cli`; preserve its public library contracts for downstream CLIs.
- Keep code, comments, documentation, commits, PR text, and skills strictly English-only.
- Keep human-facing `README.md` files free of agent governance; never bypass configured hooks or suppress diagnostics.

## 2. Project Architecture & Standards

- Baseline: version `11.7.0` at `126b0ad74910479d4e4ba2dd3a8f30784aed115f`; virtual Rust 2024 workspace, resolver `2`, no root package, and **36 members**.
- Preserve the exact member order and path/package mapping in `references/workspace-and-release.md`. The path `compare-version` maps to package `compare_version`; the final member is the zero-dependency `raw-ptr-cast` crate.
- `crate-cli` publishes binary `crate` with `fmt`, `bump`, `publish`, `sync`, and `coverage`/`cov`; exact flags, public exports, accessors, and error behavior are in `references/crate-cli-api.md`.
- `fmt` write mode performs active text formatting, single-line derive sorting, `cargo fmt`, then Clippy fix. Check mode performs the text check first and runs `cargo fmt --check` only when that passes; it writes nothing and skips derive sorting and Clippy.
- Preserve no-op behavior for plain-text and unsupported files, scan-root `.prettierignore` semantics, symlink safety, and formatter idempotency.
- Coverage thresholds are ungated when omitted. Repository policy requests 100% full and incremental line/branch coverage; the current pre-commit hook and CI enforce 98% full line/branch plus 100% incremental line/branch.
- `publish` runs `sync` first, so it currently requires literal member paths: `sync` treats globs literally and normally fails with `MemberManifestMissing`. Order resolution has only limited parent-directory scanning for `*`; validation covers top-level local dependencies/build-dependencies and versioned dev-dependencies only, ignoring `target.*` sections and path-only dev-dependencies. It skips `publish = false` and treats already-published versions as success.
- `raw-ptr-cast` exposes unsafe pointer/address conversions, inline storage, stack buffers, and spare-capacity writers. **Unsafe guard hazard:** safe `InlineDropGuard::new` accepts any `RawPtr<T>` without enforcing valid, initialized, exclusively owned, drop-once preconditions; arbitrary safe construction can cause UB when `Drop` calls `drop_in_place`. Do not use it until the source is corrected.

## 3. Verification & Delivery

Run from the workspace root before committing or pushing. CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; `dev`, `release`, `coverage`, `test`, and `bench` disable incremental compilation.

```sh
cargo run -p crate-cli -- fmt
cargo run -p crate-cli -- fmt
cargo run -p crate-cli -- fmt --check
cargo fmt --all -- --check
cargo clippy --workspace --all-features --all-targets -- -D warnings
cargo test --workspace --all-features
cargo check --release --workspace --all-features
python3 ~/.agents/skills/rust-standards/scripts/rust_pre_commit.py .
cargo run --release -p crate-cli -- coverage --line-threshold 100 --branch-threshold 100 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed
```

- The command above applies the stricter documented policy. The automated hook/CI equivalent uses `--line-threshold 98 --branch-threshold 98` with both incremental thresholds at `100`.
- For formatter changes, add regressions under `crate-cli/tests/fmt/` for idempotency, ignore/negation pruning, symlinks, and representative Markdown, YAML, JSON, and TOML output.
- For `raw-ptr-cast`, run `cargo test -p raw-ptr-cast --all-features` and preserve tests for null/alignment rejection, unaligned access, drop behavior, and writer bounds.
- Release with `cargo run -p crate-cli -- bump --minor` (or the required flag), then `cargo run -p crate-cli -- sync`; pass all gates, merge via PR, and verify every `rust.yml` job plus crates.io publication before cascading.
- Current Tier 1 sources already pin this baseline: `hyperlane` `23.9.0` uses `crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast`, and `raw-ptr-cast` at `11.7.0`; `euv` `0.73.13` uses `crate-cli`, `lombok-macros`, and `raw-ptr-cast` at `11.7.0` plus `hyperlane`/`hyperlane-plugin-sse` at `23.9.0`. For the next shared release, upgrade and publish `hyperlane` before `euv`.
- Resolve later-tier consumers from current manifests; do not hardcode unverified names or order.
- `references/crate-cli-api.md`: public API inventory, generated accessors, CLI flags, formatting matrix, coverage semantics, and source evidence.
- `references/workspace-and-release.md`: exact member table, dependency edges, verification/CI differences, release behavior, downstream pins, and `raw-ptr-cast` API notes.
