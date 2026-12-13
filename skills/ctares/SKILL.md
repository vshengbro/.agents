---
name: ctares
description: "Use when maintaining the ctares Rust workspace, crate-cli formatter and public library, lombok-macros, or coordinating Tier 1 dependency-ordered releases. Excludes downstream framework implementation."
license: MIT
---

# ctares workspace standards and workflow

## Index

Section 1 Mandatory Rules / Section 2 Workspace Baseline / Section 3 crate-cli Contract / Section 4 Verification / Section 5 Release & Cascade / Section 6 References

## 1. Mandatory Rules

- Load `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file in `ctares`, and `~/.agents/skills/unit-testing-standards` for test-first behavior changes.
- Write new behavior tests under `<crate>/tests/` before implementation; cover boundaries and failure paths, and never weaken assertions or skip cases to make a failing suite pass.
- Treat root `Cargo.toml`, `cargo metadata --no-deps --format-version 1`, and the pinned source HEAD as fact; never infer membership or version from prose.
- Keep internal workspace dependencies acyclic and ordered so dependency-ordered publishing succeeds.
- Keep unified text formatting, derive sorting, and Rust formatting inside `crate-cli/src/fmt/`; preserve no-op behavior for unsupported and plain-text files.
- Preserve backward-compatible public signatures within the same major version, especially the formatting and coverage APIs exported by `crate-cli`.
- Keep code, comments, documentation, commits, PR text, and skills strictly English-only.
- Keep human-facing `README.md` files free of AI/agent governance; record architecture and mandatory gates in `AGENTS.md`.

## 2. Workspace Baseline

The audited source is version `11.4.1` at `458466092c93645bca80286437286b4ac0b7bbbc`: a virtual Rust 2024 workspace with resolver `2` and **35 members**. Preserve this exact `[workspace.members]` order:

```text
bin-encode-decode, chinese-identification-card, clonelicious, compare-version, future-fn,
instrument-level, lombok-macros, jwt-service, recoverable-spawn, std-macro-extensions,
tcp-request, tcplane, udp, udp-request, chunkify,
recoverable-thread-pool, system-time, color-output, crate-cli, color-log,
tokio-broadcast, stripe-pay-core, stripe-pay-server, stripe-pay-client, atomic-circuit-breaker,
cidr-radix, token-bucket, atomic-snowflake, wildcard-glob, ketama-hash-ring,
bloom-bitset, jitter-backoff, utc-cron-expr, dotenv-typed, hmac-sha256-sign
```

The root has no `[package]`; all 35 member packages report version `11.4.1`. The path `compare-version` has package name `compare_version`; every other member path equals its package name. Re-check root `Cargo.toml` and `cargo metadata --no-deps --format-version 1` after any membership change.

## 3. crate-cli Contract

- The binary is `crate`; subcommands are `fmt`, `bump`, `publish`, `sync`, and `coverage` (alias `cov`), plus help/version flags.
- `fmt` write mode runs active non-Rust text formatting, single-line derive sorting, `cargo fmt`, then `cargo clippy --fix --workspace --all-targets --allow-dirty`. `--check` performs text and `cargo fmt --check` only; it writes nothing and skips derive sorting and Clippy.
- Text scanning honors the scan-root `.prettierignore`, skips symlinks during recursion and build/dependency directories, and counts only actively formatted files. Plain text, Rust, and unsupported files are no-ops in the in-memory dispatcher; Rust is handled by later stages.
- Prettier-backed formats use `tidy` configured to match Prettier 3.7.4: two-space indentation, LF, width 80, single quotes for JavaScript/TypeScript strings, double quotes for TSX JSX attributes, JavaScript semicolons, bracket spacing, trailing commas, and preserved Markdown/YAML prose wrapping. TOML follows Taplo 0.7.0 with four-space indentation and no key/array reordering.
- Keep the full public surface stable, including `execute_unified_fmt`, `format_workspace_text_files`, `format_text_by_path`, `execute_cli`, lifecycle functions, and `coverage`/`cov` APIs. Exact exports, signatures, accessor rules, flags, and fallback behavior are in `references/crate-cli-api.md`.
- Use bump flags such as `crate bump --minor`; the parser does not accept a positional bump type and silently ignores unknown positional arguments.
- Omitted coverage thresholds are ungated. The mandatory repository gate explicitly requests 100% full and incremental line/branch coverage. Coverage accounting canonicalizes source paths when possible, falls back to the original paths on failure, then admits only `.rs` paths under the repository root and excludes root/nested `target/`, root/nested `tests/`, and `/tests.rs` paths.
- Coverage output selection is `--input-json` first (load directly without running coverage), then `--raw-json-out`, then a passthrough `--output-path`. Do not combine `--raw-json-out` with `--output-path`: Cargo still receives the explicit passthrough flag while crate-cli reads the `--raw-json-out` path.

## 4. Verification

Run from the workspace root before committing or pushing. CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; `dev`, `release`, `test`, and `bench` profiles disable incremental compilation. Run the formatter twice, then require both check gates and all remaining gates to pass:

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

For formatter changes, add regression tests under `crate-cli/tests/fmt/` covering idempotency, ignore/symlink behavior, and representative Markdown, YAML, JSON, and TOML output. Treat every nonzero exit as a blocker; do not bypass hooks or suppress diagnostics.

## 5. Release & Cascade

1. Bump the shared root version with `cargo run -p crate-cli -- bump --minor` (or the required bump flag), then run `cargo run -p crate-cli -- sync` to propagate versions and canonical dependency aliases.
2. Pass all local gates and ensure `.github/workflows/*.yml` are formatted before push.
3. Validate commit and PR text with `python3 ~/.agents/skills/git-standards/scripts/verify_english_only.py`; the repository-provided `.githooks/commit-msg` enforces the same policy when `core.hooksPath` is configured to `.githooks`. Its self-contained fallback requires a nonempty Conventional Commit subject (`feat|fix|refactor|perf|docs|test|build|ci|chore|style|revert`, optional scope/`!`), at most 72 characters, no trailing period, and ASCII-only non-comment lines. Never bypass a configured hook.
4. Pass the local gates, open a PR, and merge it via the repository PR workflow before cascading; then wait for `.github/workflows/rust.yml` jobs `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release` to finish green and verify the new version is live on `crates.io`.
5. Cascade only after registry publication is verified. Direct consumers are `hyperlane` (`crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast`) and `euv` (`crate-cli`, `lombok-macros`). The audited sources already pin ctares `11.4.1`; `euv` also pins `hyperlane`/`hyperlane-plugin-sse` `23.6.1`, so upgrade `hyperlane` before `euv`.
6. Resolve later-tier consumers and their order from current downstream manifests; do not hardcode unverified repository names or tier assignments.

## 6. References

- `references/crate-cli-api.md`: complete public free-item inventory, generated accessor contract, command flags, formatting matrix, coverage semantics, and error behavior.
- `references/workspace-and-release.md`: member path/package table, source evidence, verification gates, CI behavior, and downstream cascade facts.
