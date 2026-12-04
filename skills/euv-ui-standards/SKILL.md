---
name: euv-ui-standards
description: 'Write or review euv-ui pages and components with ThemeTokens, Style, view!, NodeId/SceneTree, routing, gestures, overlays, safe area, and responsive layout. Not for CSS registries or renderer internals. euv UI 页面/组件/主题/路由/手势/overlay/安全区。'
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

> Baseline: euv-ui **0.50.0** / `cac868b59e1e540ffd4ca1eb53dd58764ef3571c`.

Use this skill when adding or reviewing `euv-ui` pages, components, themes, navigation, overlays, or platform layout. Load `rust-standards` for Rust edits and `euv` for workspace-wide macro/state rules. For 1:1 restoration from images, screenshots, design mockups, videos, recordings, or natural-language descriptions into native Rust `euv` and `euv-ui` code, use `~/.agents/skills/euv-design-restoration`. Do not use this skill for renderer internals or pure reactive-state design.

## Index

§0 Source of truth · §1 Fast path · §2 Theme and Style · §3 Components · §4 Shell and safe area · §5 Overlays and input · §6 Routing and hero · §7 Failure handling · §8 Verification

API detail is loaded on demand from [design tokens](references/design-tokens.md), [component and route templates](references/component-templates.md), and [cross-platform runtime patterns](references/cross-platform-runtime.md).

## 0. Source of truth

- Version: root `Cargo.toml` `[workspace.package].version`; this entry is pinned to 0.50.0 at the hash above.
- Public surface: `ui/src/lib.rs` re-exports the public items from `brand`, `chrome_policy`, `component`, `hook`, `overlay_stack`, `router`, and `theme`; it declares zero CSS runtime overhead.
- Components: `ui/src/component/<module>/struct.rs` for props and `impl.rs` / `fn.rs` for behavior.
- Theme: `ui/src/theme/scheme/` and `ui/src/theme/token/`.
- Reference app: `example/src/pages/`; route registry: `example/src/pages/shell/const.rs`.
- Rendering pipeline: components resolve `ThemeTokens` into typed `Style`, then `view!` mounts `NodeId` handles into the ambient `SceneTree`.

Do not introduce a CSS class registry, global stylesheet injection, DOM tag templates, or CSS-only build gates. `cargo check` validates typed styles and props; runtime scene tests validate layout and behavior.

## 1. Fast path

1. Find the real component in `ui/src/component/mod.rs`; read its props before writing markup.
2. Resolve `ThemeTokens` from `UiThemeState`; install the state with `provide_theme` for live in-place theme updates.
3. Bind every `Style` before `view!`; use keyless typed `style!` rules, one per line, with no semicolons.
4. Compose mounted children as `NodeId` values. Prefer `EuvCard`, `EuvField`, `EuvPage`, and `EuvActionRow` over hand-built equivalents.
5. For a new showcase page, add a mount function and one `ShowcaseRouteSpec`; do not add a second route-dispatch table.
6. Run the checks in §8 and inspect the actual route at compact and desktop widths.

## 2. Theme and Style contract

- `DesignScheme` has 17 variants; Light/Dark produces 34 token combinations. Colors vary by scheme; radius, border, control heights, and type sizes share canonical geometry.
- `ThemeTokens` contains `scheme`, `mode`, `palette`, and `geometry`. Use generated getters such as `get_palette()` and `get_geometry()`.
- Use `ThemePalette::surface(SurfaceRole)` for paired `(bg, fg, border)` colors. Use `interaction_colors(InteractionRole, active, hovered, pressed)` for custom interactive paint; do not change border geometry on hover.
- `ThemeTokens::resolve(scheme, mode)` and `ThemeKey::resolve()` read the static token LUT. `ThemeTokens::default()` follows the active feature-selected scheme in Light mode.
- `style!` accepts typed values such as `Width(Length::Percent(100.0))`, `Padding(Edges::all(SPACE_MD))`, and `Background(palette.get_card())`.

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

Full fields, constants, motion, and z-index values: [design-tokens.md](references/design-tokens.md).

## 3. Components and composition

- `EuvButton`: variants `Primary`, `Secondary`, `Destructive`, `Outline`, `Ghost`, `Link`; sizes `Small`, `Default`, `Large`, `Icon`. Defaults are `Primary` / `Default`; heights are 30/36/44/36 logical px.
- Buttons use `on_click: FnMut(&UiEvent)`, not DOM event names. Bind multi-statement handlers before `view!`.
- `EuvCard` accepts `title`, `subtitle`, `tokens`, pre-mounted children, and optional `style`. `EuvHeader` is the independent page header.
- `EuvInput` binds `Signal<String>` and accepts `placeholder`, `password`, `disabled`, `borderless`, and `tokens`. `EuvField` wraps an already-mounted `control: NodeId` with `label`, `error`, and `tokens`.
- `EuvPage` composes `EuvHeader` plus sections; `EuvActionRow` wraps controls; `EuvStatGrid` responds to the ambient breakpoint.
- Current Rust names include `EuvNavbar`, `EuvSidebarNav`, `EuvBottomNav`, `EuvToc`, `EuvPagination`, `EuvDropdown`, and `EuvNativeSelect`.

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
        control: input
        tokens: theme_tokens
    }
};
let save_handler = move |_: &UiEvent| { /* validate and persist */ };
let button: NodeId = view! {
    EuvButton {
        label: "Save".to_string()
        tokens: theme_tokens
        on_click: save_handler
    }
};
```

More real props and composition recipes: [component-templates.md](references/component-templates.md).

## 4. Shell, responsive layout, and safe area

- `EuvAppShell` uses `EuvShellLayoutMode`: Mobile below 960 px, Desktop at or above 960 px. Desktop has a permanent sidebar and no bottom nav; Mobile uses the drawer and optional bottom nav.
- General `Breakpoint` values are separate: Compact below 768 px, Medium 768..1024 px, Expanded at or above 1024 px. Do not substitute these for the shell's 960 px threshold.
- Pass `route`, `theme`, `page_padding`, `drawer_open`, and `layout_mode` signals when the shell must synchronize with router or external chrome state.
- Safe area is typed runtime data: `use_window()` returns `(Signal<SafeAreaInsets>, Signal<ThemeMode>)`; `Context::get_safe_area()` is the same inset source. Convert insets to `Edges::new(top, right, bottom, left)` for custom layouts.
- `EuvAppShell`, `EuvModal`, and `EuvDrawer` already consume safe-area signals. Do not invent CSS environment-variable contracts.

## 5. Overlays, gestures, and accessibility

- Mount overlay content once and toggle its `Signal<bool>`. `EuvModal` and `EuvDrawer` keep the subtree mounted while internally switching `Display` and pointer events.
- Use `EuvOverlayStack::bind_signal(open, label, z_index)` for custom overlays; use the current constants in `theme/token/const.rs` instead of ad hoc layer numbers.
- Gestures use `use_gesture()` / `GestureRecognizer::{begin, update, end}` or the ambient `use_gesture_events()` stream. Tap classification checks both net displacement and cumulative path length.
- Prefer component-owned `A11yRole`, labels, checked/value state, and focus behavior. Custom controls must expose equivalent semantics; do not simulate accessibility with CSS state.

See [cross-platform-runtime.md](references/cross-platform-runtime.md) for gesture thresholds, overlay ordering, scene mutation, and safe-area examples.

## 6. Routing and the landing page

- Showcase routes are `ShowcaseRouteSpec { path, label, title, section, tag, summary, mount }` entries in `example/src/pages/shell/const.rs`.
- `ensure_showcase_routes_registered()` registers every spec with `EuvRouter::route_component`; `mount_route_by_name()` dispatches through the same table.
- Sidebar navigation, command-palette entries, and breadcrumbs derive from `SHOWCASE_ROUTES`; adding a spec is sufficient for those surfaces.
- New pages live under `example/src/pages/<name>/` and expose `mount_<name>_page(&ShowcaseState, ThemeTokens) -> NodeId`.
- `/` is the current landing/hero page. Follow `mount_overview_page`; it uses `EuvPage`, `EuvCard`, `EuvBadge`, and `EuvActionRow`.

## 7. Failure handling

- If a prop or component is absent from 0.50.0 source, do not invent it. Use the nearest verified component or a typed `view!` node, and mark any unverified platform behavior explicitly.
- If colors do not follow theme switches, provide `UiThemeState` and resolve live tokens through `use_live_tokens` / `live_tokens_untracked`; do not cache raw colors.
- Treat `NodeId` as a generation-checked handle, not a pointer. Re-read nodes after structural mutations and never retain a handle across destruction/recreation.
- If a route is unreachable, check the spec table and mount function before adding another dispatcher.
- Do not conditionally unmount overlay children on every open/close; preserve mounted state and let the component animate visibility.

## 8. Verification

Run from the euv source workspace:

```bash
cargo check -p euv-ui -p euv-example
cargo test -p euv-ui --lib theme::
cargo test -p euv-ui --lib components::
cargo test -p euv-ui --lib chrome_policy::
```

These are headless scene/layout/theme checks, not stylesheet scans. For documentation changes, also require `SKILL.md` at or below 160 lines, every relative link and anchor to resolve, no stale API names, and `git diff --check` to pass. The exact `view!` examples are compile-checked against this baseline; platform runtime behavior still requires device verification.
