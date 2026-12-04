---
name: euv-ui-standards
description: 'Use when authoring or reviewing euv-ui pages, components, ThemeTokens, keyless style!, view!, hover/contrast parity, overlays, soft-keyboard clearance, safe area, or shell layout. Excludes CSS registries and renderer internals.'
license: MIT
metadata:
  hermes:
    tags:
      - euv
      - euv-ui
      - design-system
      - cross-platform
    related_skills:
      - euv
      - euv-design-restoration
      - rust-standards
---

# euv UI standards

> Baseline: euv-ui **0.54.0** / `00dd4b3773221e2342de6fe4772c0dc86e00409d`.

Use this skill when adding or reviewing `euv-ui` pages, components, themes, navigation, overlays, or platform layout. Load `rust-standards` for Rust edits and `euv` for workspace-wide macro/state rules. For 1:1 restoration from images, screenshots, design mockups, videos, recordings, or natural-language descriptions into native Rust `euv` and `euv-ui` code, use `~/.agents/skills/euv-design-restoration`. Do not use this skill for renderer internals or pure reactive-state design.

## Index

§0 Source of truth · §1 Fast path · §2 Theme and Style · §3 Components · §4 Shell and safe area · §5 Overlays and input · §6 Routing and hero · §7 Failure handling · §8 Verification

API detail is loaded on demand from [design tokens](references/design-tokens.md), [component and route templates](references/component-templates.md), and [cross-platform runtime patterns](references/cross-platform-runtime.md).

## 0. Source of truth

- Version: root `Cargo.toml` `[workspace.package].version`; this entry is pinned to 0.54.0 at the hash above.
- Public surface: `ui/src/lib.rs` re-exports `brand`, `chrome_policy`, `component`, `hook`, `overlay_stack`, `router`, and `theme` with zero CSS runtime overhead.
- Components: `ui/src/component/<module>/struct.rs` for props and `impl.rs` / `fn.rs` for behavior.
- Theme: `ui/src/theme/scheme/` and `ui/src/theme/token/`.
- Reference app: `example/src/pages/`; route registry: `example/src/pages/shell/const.rs` (24 routes).
- Rendering pipeline: components resolve `ThemeTokens` into typed `Style`, then `view!` mounts `NodeId` handles into the ambient `SceneTree`.

Do not introduce a CSS class registry, global stylesheet injection, DOM tag templates, or CSS-only build gates. `cargo check` validates typed styles and props; runtime scene tests validate layout and behavior.

## 1. Fast path

1. Find the real component in `ui/src/component/mod.rs`; read its props before writing markup.
2. Resolve `ThemeTokens` from `UiThemeState`; install via `provide_theme` and read live tokens via `use_live_tokens` / `live_tokens_untracked` (never capture stale mount-time tokens inside `bind_children`).
3. Bind every `Style` before `view!` using keyless typed `style!` rules (one per line, no semicolons). Always specify `FlexDirection::Row` when styling a `row`, and `FlexDirection::Column` inside `bind_style` on `column` nodes.
4. Compose mounted children as `NodeId` values. Prefer `EuvCard`, `EuvField`, `EuvPage`, and `EuvActionRow` over hand-built equivalents.
5. For a new showcase page, add a mount function and one `ShowcaseRouteSpec`; never add a second route-dispatch table.
6. Run the checks in §8 and inspect the route at compact (`360px`/`390px`), medium (`768px`), and desktop (`1280px`) widths in Light and Dark modes.

## 2. Theme and Style contract

- `DesignScheme` has 17 variants; Light/Dark produces 34 token combinations sharing canonical geometry while varying palette colors (`muted_foreground` calibrated to `#52525B` Light / `#B4B4BD` Dark; Eva Light/Dark Bold WCAG syntax tokens).
- `ThemeTokens` exposes `scheme`, `mode`, `palette`, and `geometry` via generated getters (`get_palette()`, `get_geometry()`), resolved through `ThemeTokens::resolve(scheme, mode)` or `ThemeKey::resolve()`.
- **Strict Hover-Invariant Text & Geometry**: Use `ThemePalette::surface(SurfaceRole)` and `interaction_colors(InteractionRole, active, hovered, pressed)` (9 roles) for interactive paint. Hovering or pressing ANY button, nav item, tab, segmented pill, toggle, dropdown option, pager card, or doc link MUST NEVER mutate text content, foreground text color (`hover.fg == idle.fg`, `pressed.fg == idle.fg` bit-exact), font size/weight, or border width/color (`hover.border == idle.border`, `pressed.border == idle.border`). Apply ONLY a WCAG `>= 4.5:1`-preserving background tint (including static HTML Docs CSS `.nav-link:hover`, `.pager-card:hover`, `.toc a:hover`).
- `style!` accepts typed rules such as `Width(Length::Percent(100.0))`, `Padding(Edges::all(SPACE_MD))`, and `Background(palette.get_card())`.

```rust
let theme: UiThemeState = use_theme(DesignScheme::Shadcn, ThemeMode::Light);
provide_theme(theme.clone());
let theme_tokens: ThemeTokens = theme.current_tokens();
let palette: ThemePalette = theme_tokens.get_palette();
let geometry: ThemeGeometry = theme_tokens.get_geometry();
let panel_style: Style = style! {
    Width(Length::Percent(100.0))
    Padding(Edges::all(SPACE_MD))
    Gap(SPACE_MD)
    Background(palette.get_card())
    Border::new(geometry.get_border_width(), palette.get_border())
    Radius(geometry.get_radius_lg())
};
```

Full fields, constants, motion, brand icons (`1024px` master / `256px` UI cache), and z-index values: [design-tokens.md](references/design-tokens.md).

## 3. Components and composition

- `EuvButton`: 6 variants (`Primary`, `Secondary`, `Destructive`, `Outline`, `Ghost`, `Link`), 4 sizes (`Small` 30, `Default` 36, `Large` 44, `Icon` 36 px), `on_click: FnMut(&UiEvent)`. `fill(true)` enforces `min_height` for column safety; wrap multi-action buttons in `EuvActionRow` with at most one `Primary` button per action group.
- `EuvCard` (`Overflow::Hidden`), `EuvHeader`, `EuvPage`, `EuvActionRow`, and `EuvStatGrid` standardize page composition. Left accent bars beside wrapping titles (`EuvHeader`, Markdown `H1`, `EuvDocToc`, Docs TOC) MUST use `AlignItems::Stretch` on the row and `AlignSelf::Stretch` + `MinHeight(...)` on the bar. `EuvTimeline` uses explicit `FlexDirection::Row` (`timeline_row_style`) so dots align to the first title line.
- `EuvInput` binds `Signal<String>`. `EuvField` wraps a pre-mounted `control: NodeId` with `label`, static `error`, and reactive `error_signal: Option<Signal<Option<String>>>`.
- `EuvWebViewSheet` uses a compact single-row header (address pill + vertically centered icon buttons, NO redundant `HTTPS`/`HTTP`/`WEB` protocol badge) and frame-locked native WebView syncing; pair with `EuvExternalLink`.
- `EuvViewport3D` supports `Game` (unobstructed + single fullscreen toggle) and `Studio` (collapsible inspector rail) hardware GPU PBR modes with global monotonic mesh revisions across presets and tabs.

```rust
let input: NodeId = view! {
    EuvInput {
        value: name_signal
        placeholder: "Name".to_string()
        tokens: theme_tokens
    }
};
let field: NodeId = view! {
    EuvField {
        label: "Name".to_string()
        error_signal: name_error_signal
        control: input
        tokens: theme_tokens
    }
};
```

More real props and composition recipes: [component-templates.md](references/component-templates.md).

## 4. Shell, responsive layout, and safe area

- `EuvAppShell` uses `EuvShellLayoutMode` (Mobile `< 960px`, Desktop `>= 960px`), distinct from `Breakpoint` (Compact `< 768px`, Medium `768..1024px`, Expanded `>= 1024px`). Sync topbar theme/mode/settings controls bi-directionally with `/settings` and `/themes` both live and across `PageRetention::Freeze` resume.
- Safe area is typed runtime data via `use_window()` / `Context::get_safe_area()`. Keep `SafeAreaInsets.bottom` strictly free of `ime.bottom`. When `keyboard_visible == true`, hide the floating mobile bottom dock and apply temporary scroll clearance lifting focused inputs `>= 16dp` above the keyboard top (`KEYBOARD_INPUT_BOTTOM_CLEARANCE_DP = 16.0`, `TOP = 12.0`), re-clamping cleanly on hide with zero trailing void.
- Isolate/clip `BackdropBlur` behind `Z_INDEX_CHROME` / `Z_INDEX_DRAWER` (zero bleed over navbar/sidebar), rescale glyph-atlas UVs on Frame-1 growth for complete first-frame rendering, and settle the topbar FPS pill to `Idle` (`IDLE_SETTLE_SECS = 0.35`) before parking at `0.00 FPS / ~0% CPU`.

## 5. Overlays, gestures, and accessibility

- Mount overlay content once and toggle `Signal<bool>`. Register modals, drawers, sheets, `EuvWebViewSheet`, `EuvHoverCard`, `EuvSelect`, `EuvCombobox`, `EuvDatePicker`, `EuvDropdown`, and fullscreen portals on `EuvOverlayStack` using canonical z-index constants; call `tree.clear_subtree_hover(...)` on close.
- Use `SceneTree::cancel_node_transitions` (NEVER `cancel_subtree_transitions`) on `EuvRouter` and `EuvAppShell` so descendant overlay and nav-pill transitions survive route switches and `AppState != Active`. Never set `StopScrollPropagation(true)` on inline scrollables (`EuvCommand`, right sticky TOC).
- Gestures use `use_gesture()` or `use_gesture_events()`. Every interactive control (`EuvSwitch`, `EuvCheckbox`, `EuvRadioGroup`, pickers, `EuvCommand` items, `EuvCollapsible`, `EuvTagInput`, clickable `EuvItem`) MUST expose bg-only hover + `A11yRole`/`a11y_label`; interactive keypads MUST set `focusable: true` + `on_pointer_leave` + `on_pointer_cancel`.

See [cross-platform-runtime.md](references/cross-platform-runtime.md) for safe-area, soft-keyboard, transition, gesture, and scene contracts.

## 6. Routing and the landing page

- Showcase routes live in `SHOWCASE_ROUTES` (`example/src/pages/shell/const.rs`, 24 routes). `ensure_showcase_routes_registered()` and `mount_route_by_name()` dispatch from that single table, which also drives sidebar nav, command palette, and breadcrumbs.
- New pages live under `example/src/pages/<name>/` and expose `mount_<name>_page(&ShowcaseState, ThemeTokens) -> NodeId`. `/` (`mount_overview_page`) is the canonical landing/hero page.

## 7. Failure handling

- Never invent props or components absent from 0.54.0 source; use the nearest verified component or typed `view!` node and mark unverified platform behavior explicitly.
- If hover alters button/link text color or borders, route through `ThemePalette::interaction_colors(...)` and remove manual text/border hover overrides.
- If colors stall on theme switches or frozen routes, provide `UiThemeState` and read `use_live_tokens` / `live_tokens_untracked` instead of mount-time captures.
- Treat `NodeId` as generation-checked; never conditionally unmount overlay children on open/close, and never call `cancel_subtree_transitions` on router/shell ancestors.

## 8. Verification

Run from the euv source workspace:

```bash
cargo check -p euv-ui -p euv-docs -p euv-example
cargo test -p euv-ui --lib theme::
cargo test -p euv-ui --lib components::
cargo test -p euv-ui --lib chrome_policy::
cargo test -p euv-docs && cargo test -p euv-example
```

These checks enforce 34-theme WCAG contrast and hover-invariance, component/chrome behavior, and 24-page multi-viewport `UiAnomalyAuditor` cleanliness. For skill updates, keep `SKILL.md <= 160` lines, verify all relative links/anchors, run `audit_skills.py` and `update_skill_lock.py --check`, and verify `git diff --check`.
