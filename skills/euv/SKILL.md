---
name: euv
description: 'Use when implementing, refactoring, or verifying an euv cross-platform native Rust UI: view!/keyless style! macros, Signal::set, semantic naming, 13 production targets, dual-track OTA, or CLI/PR release gates.'
license: MIT
metadata:
  hermes:
    related_skills: [rust-standards, euv-ui-standards, git-standards]
---

# euv Workspace Standards and Workflow

Source baseline: `0.50.0` / `cac868b59e1e540ffd4ca1eb53dd58764ef3571c`. Source and compiler output are authoritative; these references are verified lookup aids, not guarantees for later commits.

## Mandatory Standards

1. Load `rust-standards` before editing `.rs` or `Cargo.toml`; load `euv-ui-standards` for `euv-ui` work. Resolve membership/version from `Cargo.toml` and `cargo metadata --no-deps --format-version 1`.
2. `euv` is a **13-production-target direct-OS-API native Rust UI framework**: `Web`, `Android`, `Ios`, `IpadOs`, `MacOs`, `Windows`, `Linux`, `HarmonyOs`, `Wearable`, `MiniApp`, `QuickApp`, `Terminal`, `TerminalCli`. `Headless` is a test backend. Root `euv` re-exports core + macros, **not** `euv-ui`.
3. Enforce zero-cost declarative macro and state discipline (`AGENTS.md` §2):
   - **Pre-bound styles only**: define `let panel: Style = style! { Width(...) Padding(...) };` before `view!`, then pass `style: panel`. Inline `style: style! { ... }`, inline blocks/chains, and loose style attributes in `view!` are compile errors.
   - **Keyless typed `style!`**: one `StyleApply` expression per line, no `key: value`, no `col` alias, no semicolons; multiple rules on one line are rejected.
   - **Minimal expansions**: use `NodeInitPatch`, `finish_node_basic`/`finish_node_full`, and `StyleApply::into_base_style`/`apply_in_place`; emit no `use` statements or synthetic doc bloat; guard inline hints for non-wasm.
   - **Named props**: custom components derive `Props` and mount as `Component { prop: value }`; optional overrides use `style: Option<Style>`. Bind multi-statement handlers/painters/closures outside macros.
   - **Unified mutation**: use `.set(...)` / `.set_if_changed(...)` on `Signal`, `LocalState`, `GlobalState`, and `#[store]`; never `.update(...)`. Use Lombok accessors (`.get_*()`, `.set_*()`, `.get_mut_*()`, `.try_get_*()`).
   - **Semantic naming**: clear English names for every identifier; no single letters or opaque abbreviations; keep doc comments current.
4. Enforce UI/rendering/OTA invariants (`AGENTS.md` §3):
   - Resolve interaction colors through `ThemePalette::interaction_colors(InteractionRole, ...)` across **17 schemes × 2 modes = 34 themes**; do not add hover borders.
   - Thread physical `scale_factor` through glyphs, canvas text, chart tooltips and cache keys; precompile `UiUber`, `BackdropBlur`, `Engine3dPbr`, `FluidOceanOptical` via `precompile_shaders`/`precompile_shaders_async` and `PrewarmWorkKind::PipelineWarmup`, using PSO caches and Metal binary archives.
   - Use `EuvChromeLayoutPolicy` and `resolve_fullscreen_safe_layout`; keep auto-hiding chrome outside document flow, re-anchor drag baselines at scroll limits, and request active sidebar items into view.
   - Hyperlane v1 shares manifest/pin/rollback contracts across `WasmComponent` and `DeclarativeData` (default tracks `abi-v1-wasm` / `abi-v1-data`); use `euv update` or `euv dev --hot-ota` / `--watch-ota`.

## CLI Targets and Minimal Path

`TargetArg` exposes **48 selectors: 38 concrete targets plus 10 groups**. `euv targets --json` lists the **38 concrete targets**; `euv build --all --plan` (or `--target all`) plans **36 production targets**, excluding `ios-sim`/`ipad-sim`. These are not the 13 `PlatformKind` values. Use `--target` repeatably/comma-separated; `--plan` prints without executing. See [CLI API](references/api-cli.md).

## Formatting and Verification

`euv fmt` runs base unified formatting, then root `cargo fmt`, then macro formatting; only when macros changed and not in `--check` mode does it run root `cargo fmt` again. Run the required local gates before committing (`AGENTS.md` §4):

```sh
cargo run --profile cli-fast -p euv-cli -- fmt && cargo run --profile cli-fast -p euv-cli -- fmt && cargo run --profile cli-fast -p euv-cli -- fmt --check
cargo fmt --all -- --check
cargo clippy -p euv-cli --no-default-features --all-targets -- -D warnings
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
./scripts/test/e2e-all.sh
python3 ~/.agents/skills/rust-standards/scripts/staged_file_gate.py .
python3 ~/.agents/skills/rust-standards/scripts/verify_dep_order.py .
python3 ~/.agents/skills/git-standards/scripts/verify_english_only.py text AGENTS.md .agents/skills/*/SKILL.md
```

`e2e-all.sh` also covers no-default-features workspace tests, release automation stripping, observability self-test, and release benchmarks. For UI changes, run cross-target checks (including wasm), headless smokes (`euv-example --headless --software`, `euv-docs --headless`, `euv-cli doctor`), and visual checks on relevant platforms. A green command is evidence only for the targets/features it actually exercised.

## Release and Auto-Merge

1. Bump root `[workspace.package].version` and internal pins only. `scripts/build/build-*.sh` are thin shims delegating to `euv build`; do not hand-edit mobile/web script versions.
2. Pass gates, validate English-only commit/PR text, commit on a feature branch without `--no-verify`, push, create the PR with `gh pr create`, enable `gh pr merge --auto --squash --delete-branch`, and watch `gh pr checks --watch` until green.
3. `rust.yml` jobs: `setup`, `check`, `tests`, `clippy`, `build`, `package-android`, `package-native`, `package-web-wasm`, `package-ios-sim`, `publish`, `release`. Update docs and affected skills in the same PR.

## Reference Index

[Macros](references/api-macros.md) · [Reactivity](references/reactive.md) · [Scene](references/scene.md) · [Layout](references/layout.md) · [Rendering](references/render.md) · [Platform](references/platform.md) · [UI/Theme](references/theme.md) · [Core API](references/api-core.md) · [UI API](references/api-ui.md) · [CLI API](references/api-cli.md) · [Docs API](references/api-docs.md) · [Automation](references/api-automation.md) · [Performance](references/api-performance.md) · [Pitfalls](references/pitfalls.md) · Companion skill: [euv-ui-standards](../euv-ui-standards/SKILL.md)
