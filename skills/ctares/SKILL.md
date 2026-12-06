---
name: ctares
description: "Use when maintaining the ctares Rust workspace, crate-cli formatter and library API, lombok-macros, or coordinating Tier 1 dependency-ordered releases. Excludes downstream framework implementation."
license: MIT
---

# ctares workspace standards and workflow

## Index

§1 Mandatory Rules · §2 Workspace Baseline · §3 crate-cli Contract · §4 Verification · §5 Release & Cascade · §6 References

## 1. Mandatory Rules

- Load `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file in `ctares`.
- Treat root `Cargo.toml` as the source of truth for workspace membership, order, edition, and version; never infer the crate count from prose.
- Keep internal workspace dependencies acyclic and ordered so dependency-ordered publishing succeeds.
- Keep unified text formatting, derive sorting, and Rust formatting inside `crate-cli/src/fmt/`; preserve no-op behavior for unsupported and plain-text files.
- Preserve backward-compatible public signatures within the same major version, especially the formatting entry points consumed by downstream CLIs.
- Keep code, comments, documentation, commits, PR text, and skills strictly English-only.
- When workspace membership, public APIs, CLI behavior, or CI gates change, update root `README.md`, affected crate `README.md` files, and `AGENTS.md` in the same change.

## 2. Workspace Baseline

The audited source is version `11.2.0`: a virtual Rust 2024 workspace with **35 members**. Preserve this exact `[workspace.members]` order:

```text
bin-encode-decode, chinese-identification-card, clonelicious, compare-version, future-fn,
instrument-level, lombok-macros, jwt-service, recoverable-spawn, std-macro-extensions,
tcp-request, tcplane, udp, udp-request, chunkify,
recoverable-thread-pool, system-time, color-output, crate-cli, color-log,
tokio-broadcast, stripe-pay-core, stripe-pay-server, stripe-pay-client, atomic-circuit-breaker,
cidr-radix, token-bucket, atomic-snowflake, wildcard-glob, ketama-hash-ring,
bloom-bitset, jitter-backoff, utc-cron-expr, dotenv-typed, hmac-sha256-sign
```

The root has no `[package]`; member crates inherit the shared workspace version. Re-check `Cargo.toml` and `cargo metadata --no-deps --format-version 1` after any membership change.

## 3. crate-cli Contract

- The binary is `crate`; subcommands are `fmt`, `bump`, `publish`, and `sync`, plus help/version flags.
- `fmt` formats active non-Rust text formats, honors `.prettierignore`, sorts Rust derive attributes in write mode, and runs `cargo fmt`. Write mode also runs `cargo clippy --fix`; `--check` writes nothing and fails when changes are required.
- Prettier-backed formats target Prettier 3.7.4 with two-space indentation, LF, width 80, single quotes, semicolons, bracket spacing, and preserved prose wrapping. TOML follows Taplo 0.7.0 with four-space indentation.
- Plain text, Rust, and unsupported files are not rewritten by the in-memory text dispatcher. Rust is handled by the later derive/`cargo fmt` stages.
- Keep `execute_unified_fmt`, `format_workspace_text_files`, and `format_text_by_path` stable for `euv` and `hyperlane`; exact signatures and error behavior are in `references/crate-cli-api.md`.
- Use bump flags such as `crate bump --minor`; the parser does not accept a positional bump type.

## 4. Verification

Run from the workspace root before committing or pushing. Run the formatter twice, then require both check gates to pass:

```sh
cargo run -p crate-cli -- fmt
cargo run -p crate-cli -- fmt
cargo run -p crate-cli -- fmt --check
cargo fmt --all -- --check
cargo clippy --workspace --all-features --all-targets -- -D warnings
cargo test --workspace --all-features
cargo check --release --workspace --all-features
python3 ~/.agents/skills/rust-standards/scripts/staged_file_gate.py .
python3 ~/.agents/skills/rust-standards/scripts/verify_dep_order.py .
```

For formatter changes, add regression coverage under `crate-cli/tests/fmt/` and verify representative Markdown and YAML output against the installed VS Code Prettier bundle. Treat every nonzero exit as a blocker; do not bypass hooks or suppress diagnostics.

## 5. Release & Cascade

1. Bump the shared root version with `cargo run -p crate-cli -- bump --minor` (or the required bump flag), then run `cargo run -p crate-cli -- sync` to propagate versions and canonical dependency aliases.
2. Pass all local gates and ensure `.github/workflows/*.yml` are formatted before push.
3. Validate commit and PR text with `python3 ~/.agents/skills/git-standards/scripts/verify_english_only.py`.
4. Deliver to `master` per `~/.agents/skills/git-standards`; wait for `.github/workflows/rust.yml` jobs `setup`, `check`, `tests`, `clippy`, `build`, `publish`, and `release` to finish green and verify the new version is live on `crates.io`.
5. Cascade only after registry publication is verified. Direct consumers are `hyperlane` (`crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast`) and `euv` (`crate-cli`, `lombok-macros`). Because `euv` also pins `hyperlane`, upgrade `hyperlane` before `euv`.
6. Resolve later-tier consumers and their order from current downstream manifests; do not hardcode unverified repository names or tier assignments.

## 6. References

- `references/crate-cli-api.md`: public exports, command flags, formatting matrix, and error semantics.
- `references/workspace-and-release.md`: source-line evidence for workspace order, verification gates, CI behavior, and downstream cascade facts.
