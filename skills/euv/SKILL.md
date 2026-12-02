---
name: euv
description: 'Use when implementing, refactoring, or verifying an euv cross-platform native Rust UI: view!/keyless style! macros, Signal::set, semantic naming, 13 targets, proxy OTA, or CLI/PR release gates.'
license: MIT
metadata:
  hermes:
    related_skills: [rust-standards, euv-ui-standards, git-standards]
---

# Euv Workspace Standards and Workflow

## Mandatory Standards

1. Load `rust-standards` before editing any `.rs` or `Cargo.toml` file; load `euv-ui-standards` for `euv-ui` work. Prefer clean root-cause architectural redesign over incremental patchwork whenever UI logic, rendering invariants, or API ergonomics diverge.
2. `euv` is a **13-target direct-OS-API native Rust UI framework** (`Web`, `Android`, `iOS`, `iPadOS`, `macOS`, `Windows`, `Linux`, `HarmonyOs`, `Wearable`, `MiniApp`, `QuickApp`, `Terminal`, `TerminalCli`) with zero WebView, zero DOM, and zero virtual DOM. `euv-ui` is a separate crate not re-exported by root `euv`.
3. Enforce zero-cost declarative macro, state, accessor, and semantic naming discipline (`AGENTS.md` §2):
  - Pre-bind styles via named `style!` functions or sibling `let card_style: Style = style! { ... };` bindings before `view!`; inline `style` inside `view!` is a compile error.
  - Author `style! { ... }` keylessly using typed structs/enums (`Width(Length::Px(120.0))`, `Padding(Edges::all(SPACE_MD))`, `AlignItems::Center`), one rule per line with **zero semicolons**.
  - Never embed multi-line business logic, event handlers, painters, or reactive closures inline inside `view!`; pass custom `#[derive(Props)]` component attributes by name (`Component { prop: value }`).
  - Mutate reactive state strictly via `.set(...)` / `.set_if_changed(...)` across `Signal`, `LocalState`, `GlobalState`, and `#[store]` (never `.update(...)`), and use Lombok `.get_*()` / `.set_*()` / `.try_get_*()` accessors.
  - Enforce 100% semantic English naming across every `.rs` file (`0` `aabb`/`obb`, `0` single-letter identifiers, `0` opaque abbreviations) and keep all `///` / `//!` docstrings current.

4. Enforce UI consistency, HiDPI rendering, scroll, and OTA invariants (`AGENTS.md` §3):
  - Resolve hover/press/active colors via `ThemePalette::interaction_colors(InteractionRole, ...)` across all 34 Light/Dark theme pairs with zero dynamic border changes on hover.
  - Preserve physical `scale_factor` across text, ECharts hover tooltips, SVG rasterization, and chart cache keys (`scale_bits`), re-stroking outer rounded borders after `PopClip`.
  - Keep floating top/bottom navigation chrome out of document flow (`0.00px` layout shift), support continuous boundary-reversal touch scrolling without lifting fingers, auto-scroll active sidebar items into viewport (`SIDEBAR_BOTTOM_SPACER_PX = 8.0`), keep `EuvActionRow`/`EuvTabs`/`EuvSegmented`/`EuvButton` equal-width on a single line with adaptive ellipsis, and verify multi-platform proxy OTA (`euv update`) + all-14-platform AI UI parity.

5. Keep `euv fmt` layered on `crate-cli`: `euv fmt` invokes `crate_cli::execute_unified_fmt` first, then `format_workspace_macros` and `cargo fmt --all`.

## Verification & Release Workflow

Run every gate locally before committing, bumping versions, opening a PR, and enabling CI auto-merge:

```sh
cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt --check
crate fmt && cargo fmt --all -- --check
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo test -p euv-ui --no-default-features
cargo test --all-features --workspace
./scripts/test/e2e-all.sh
python3 ~/.agents/skills/rust-standards/scripts/staged_file_gate.py .
python3 ~/.agents/skills/rust-standards/scripts/verify_dep_order.py .
```

Bump `[workspace.package].version`, internal `[workspace.dependencies]` pins, and `scripts/build/build-*.sh`, verify `verify_english_only.py`, push a feature branch, run `gh pr create` + `gh pr merge --auto --squash --delete-branch`, and watch `gh pr checks --watch` until green and merged.

## Reference Index

Consult cached reference docs only as secondary lookup (source and compiler remain authoritative): [Macros](references/api-macros.md) · [Reactivity](references/reactive.md) · [Scene](references/scene.md) · [Layout](references/layout.md) · [Rendering](references/render.md) · [Platform](references/platform.md) · [UI](references/theme.md) · [Core API](references/api-core.md) · [UI API](references/api-ui.md) · [CLI API](references/api-cli.md) · [Docs API](references/api-docs.md) · [Automation](references/api-automation.md) · [Performance](references/api-performance.md) · [Pitfalls](references/pitfalls.md) · [UI Standards](../euv-ui-standards/SKILL.md).
