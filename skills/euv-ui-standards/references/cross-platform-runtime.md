# euv-ui 0.50.0 cross-platform runtime patterns

> Baseline: euv-ui **0.50.0** / `cac868b59e1e540ffd4ca1eb53dd58764ef3571c`.

This reference replaces browser/tag styling recipes with the current native scene, layout, gesture, overlay, and safe-area contracts.

## 1. Rendering model

`euv-ui` renders through a retained native scene graph, not a DOM:

- `view!` mounts nodes into the ambient `Context` and returns a `NodeId`.
- `NodeId` contains an arena index and generation counter; stale handles are rejected after node reuse.
- `SceneTree` is a flat generation-indexed arena with dense style, topology, metadata, dirty flags, and portal/scroll registries.
- `SceneHandle` provides `with_read`, `with_write`, and `mutate` for reactive scene updates.
- `SceneTree::create_view(style)`, `create_text(content, style)`, `create_input(...)`, `create_scroll_view(...)`, and `create_portal(...)` are the low-level constructors.

Prefer `view!` and components. Drop to `SceneTree` only for targeted reactive patches, anchoring, or custom node kinds.

Evidence: `core/src/scene/id/struct.rs:3-12`, `core/src/scene/tree/struct.rs:3-152`, `core/src/scene/tree/impl.rs:1396-1525`, `ui/src/lib.rs:1-22`.

## 2. Typed styles and node composition

`style!` is keyless, strongly typed, and pre-bound:

```rust
let palette: ThemePalette = tokens.get_palette();
let geometry: ThemeGeometry = tokens.get_geometry();
let row_style: Style = style! {
    Width(Length::Percent(100.0))
    FlexDirection::Row
    AlignItems::Center
    Gap(SPACE_SM)
    Padding(Edges::all(SPACE_MD))
    Background(palette.get_card())
    Border::new(geometry.get_border_width(), palette.get_border())
    Radius(geometry.get_radius_md())
};
let row: NodeId = view! {
    row {
        style: row_style
        text { "Ready" }
    }
};
```

Hard rules:

- One rule per line; no semicolons.
- No inline `style: style! { ... }`, inline style blocks, or chained `Style::default()` inside `view!`.
- Bind handlers and painters before the macro when they contain multiple statements.
- Use semantic variable names and generated accessors.
- Use `.set(...)` / `.set_if_changed(...)` for reactive mutation.

Evidence: `AGENTS.md:27-41`, `example/src/pages/overview/fn.rs:506-523`, `ui/src/component/form/impl.rs:232-260`.

## 3. Theme lifecycle

Create and provide reactive theme state once at the application root:

```rust
let theme: UiThemeState = use_theme(DesignScheme::Shadcn, ThemeMode::Light);
provide_theme(theme.clone());
let tokens: ThemeTokens = theme.current_tokens();
```

- `theme.toggle_mode()` and `theme.select_scheme(...)` update the memoized token bundle.
- `use_live_tokens(fallback)` subscribes the current reactive observer to the ambient theme.
- `live_tokens_untracked(fallback)` reads the same theme inside handlers and painters without subscribing.
- `EuvRouterOutlet::with_theme(...)` remaps retained page subtrees in place, preserving scroll and component state.
- Custom themed components should mark theme-owned nodes and attach their reactive scope, following built-in component implementations.

Evidence: `ui/src/hook/runtime/fn.rs:3-16`, `ui/src/hook/context/struct.rs:3-15`, `ui/src/hook/context/impl.rs:3-64`, `ui/src/hook/context/fn.rs:301-385,704-760`, `ui/src/router/impl.rs:711-727`.

## 4. Responsive layout

Two related but distinct classification systems exist:

| API | Thresholds | Use |
|---|---|---|
| `Breakpoint` | Compact `<768`, Medium `768..1024`, Expanded `>=1024` | General responsive components such as `EuvStatGrid` |
| `EuvShellLayoutMode` | Mobile `<960`, Desktop `>=960` | `EuvAppShell` sidebar/drawer/bottom-nav posture |

Use `use_breakpoint()` or `use_viewport_size()` for custom layouts. Use `EuvShellLayoutMode::from_viewport_width(width)` when matching shell behavior. Do not replace the shell threshold with the general breakpoint values.

```rust
let breakpoint: Signal<Breakpoint> = use_breakpoint();
let viewport: Signal<Size> = use_viewport_size();
let shell_mode: EuvShellLayoutMode =
    EuvShellLayoutMode::from_viewport_width(viewport.get_untracked().get_width());
```

Built-in composition helpers:

- `EuvActionRow`: wrapping row with equal-flex controls and ellipsis-friendly sizing.
- `EuvStatGrid`: 1/2/3 columns by `Breakpoint`.
- `EuvAppShell`: desktop permanent sidebar, mobile drawer, optional mobile bottom nav, safe-area-aware chrome, and scroll auto-hide.

Evidence: `core/src/style/layout_prop/enum.rs:111-121`, `ui/src/hook/runtime/fn.rs:32-50`, `ui/src/component/layout/enum.rs:1-9`, `ui/src/component/layout/impl.rs:3-50,3998-4074,4109-4265`.

## 5. Safe area

`SafeAreaInsets` is a typed runtime value in logical pixels with fields ordered `top`, `right`, `bottom`, `left`.

```rust
let (safe_area, _os_mode): (Signal<SafeAreaInsets>, Signal<ThemeMode>) = use_window();
let safe: SafeAreaInsets = safe_area.get_untracked();
let padding: Edges = Edges::new(
    safe.get_top().max(0.0),
    safe.get_right().max(0.0),
    safe.get_bottom().max(0.0),
    safe.get_left().max(0.0),
);
```

Rules:

- Read insets from `use_window()` or `Context::get_safe_area()`.
- Convert to `Edges` for custom portals and edge-hugging controls.
- Clamp floating panels to the safe rectangle and available viewport height.
- Let `EuvAppShell`, `EuvModal`, and `EuvDrawer` apply their built-in safe-area policy.
- Do not introduce CSS custom properties, meta-tag detection, or browser environment variables as a parallel contract.

`EuvModal` applies all four insets as portal padding and updates them reactively. `EuvDrawer` adds safe-area insets to its scroll content. `EuvAppShell` resolves chrome posture through `EuvChromeLayoutPolicy`.

Evidence: `core/src/window/config/struct.rs:11-26`, `ui/src/hook/runtime/fn.rs:86-95`, `ui/src/component/overlay/impl.rs:28-35,105-128`, `ui/src/component/overlay_extra/impl.rs:23-28,82-97`, `ui/src/component/layout/impl.rs:1104-1112,1198-1209`.

## 6. Gestures

### Recognizer

`use_gesture()` creates a `GestureRecognizer`. Feed it framework `Point` samples:

```rust
let mut recognizer: GestureRecognizer = use_gesture();
recognizer.begin(start_point);
recognizer.update(move_point);
let kind: Option<GestureKind> = recognizer.end(release_point);
```

Current thresholds:

| Constant | Value |
|---|---:|
| `TAP_MAX_DISPLACEMENT_PX` | 12 |
| `TAP_MAX_PATH_LENGTH_PX` | 18 |
| `SWIPE_MIN_DISTANCE_PX` | 36 |

Tap requires both bounded net displacement and bounded cumulative path length. A gesture that travels away and returns to its origin is therefore a drag, not a tap. `GestureKind` variants are `Tap`, `SwipeLeft`, `SwipeRight`, `SwipeUp`, `SwipeDown`, and `Drag`.

### Ambient event stream

`use_gesture_events()` returns `Signal<Option<GestureEvent>>`. `GestureEvent` includes `sequence`, `kind`, `origin`, `position`, `delta`, `scale`, `pointer_count`, and `device`. `GestureEventKind` additionally covers `DoubleTap`, `LongPress`, `Pan`, and `Pinch`.

Deduplicate by `sequence` when an effect must react once per gesture:

```rust
let events: Signal<Option<GestureEvent>> = use_gesture_events();
let last_sequence: Rc<Cell<u64>> = Rc::new(Cell::new(0));
let _: Effect = Effect::new(move || {
    let maybe_event: Option<GestureEvent> = events.get();
    let Some(event) = maybe_event else { return; };
    if event.get_sequence() == last_sequence.replace(event.get_sequence()) {
        return;
    }
    match event.get_kind() {
        GestureEventKind::SwipeLeft => navigate_next(),
        GestureEventKind::SwipeRight => navigate_previous(),
        _ => {}
    }
});
```

Do not install browser touch handlers or invent a window-event wrapper.

Evidence: `ui/src/hook/runtime/fn.rs:66-84`, `ui/src/hook/gesture/struct.rs:3-18`, `ui/src/hook/gesture/impl.rs:4-72`, `ui/src/hook/gesture/const.rs:1-8`, `ui/src/hook/gesture/enum.rs:1-16`, `core/src/window/input/struct.rs:57-84`, `core/src/window/input/enum.rs:134-156`.

## 7. Overlays and stacking

- Mount the overlay subtree once; toggle its open signal.
- `EuvModal` and `EuvDrawer` keep children mounted while switching `Display` and `PointerEvents`.
- Use `EuvOverlayStack::bind_signal(open, label, z_index)` for custom overlays so Back/Escape and shell gestures see them.
- Use `EuvOverlayStack::{dismiss_top, dismiss_all, active_count}` for stack behavior.
- Use framework z-index constants: content 1, chrome 100, tooltip 140, floating 150, overlay 200, drawer 201, modal 1000, toast 1100, fullscreen 1200.

For anchored custom popovers, use `SceneTree::node_screen_bounds(trigger)` after layout. It returns screen-space logical bounds and preserves zero-area semantics when the node or an ancestor is hidden. Clamp the popover to safe-area edges and available height, as the example scheme dropdown does.

Evidence: `ui/src/component/overlay/impl.rs:38-51,70-110`, `ui/src/component/overlay_extra/impl.rs:44-56,104-130`, `ui/src/overlay_stack/impl.rs:24,113-165,233-282`, `core/src/scene/tree/impl.rs:2406-2433`, `example/src/pages/shell/fn.rs:882-1175`.

## 8. Pointer interaction and accessibility

Built-in controls own their interaction paint:

- Buttons set hover paint and register `Context::on_hover`, `on_pointer_down`, `on_pointer_up`, and `on_pointer_cancel`.
- Interactive colors come from `ThemePalette::interaction_colors(...)`; hover does not mutate border geometry.
- Components set `A11yProps` roles, labels, values, checked/disabled state, and focusability.

For a custom control, use the typed node attributes and handlers:

```rust
let control: NodeId = view! {
    row {
        style: control_style
        role: A11yRole::Button
        a11y_label: "Refresh".to_string()
        on_click: on_refresh
        text { "Refresh" }
    }
};
```

Use `PaintStyle::set_focus_ring(...)` for a typed focus ring when a custom control needs one. Do not rely on a global CSS focus reset or simulate disabled/focus states with class names.

Evidence: `ui/src/component/button/impl.rs:405-476,488-530`, `ui/src/component/form/impl.rs:109-129,393-420`, `ui/src/hook/context/fn.rs:629-716`, `core/src/style/sheet/impl.rs:833-835`.

## 9. Router outlet and retained pages

`EuvRouter::route_component(path, title, factory)` registers a typed component page. `route_with_retention(path, title, retention, builder)` is the direct `NodeId` alternative. `PageRetention` supports `Freeze`, `Destroy`, and `Alive`.

`router.outlet(fallback)` creates the reactive outlet. Useful modifiers:

- `with_theme(theme)` for in-place page restyling.
- `with_page_padding(signal)` to synchronize shell and outlet padding.
- `with_route_order(paths)` for horizontal route transitions.
- `with_double_back_exit(true)` for root double-back behavior.

Do not build a second route match table in the example app; use `SHOWCASE_ROUTES` as the single registry.

Evidence: `ui/src/router/impl.rs:213-260,684-707,711-767`, `example/src/pages/shell/fn.rs:3-22,408-417,469-506`.

## 10. Verification and failure handling

Run from the euv source workspace:

```bash
cargo check -p euv-ui -p euv-example
cargo test -p euv-ui --lib theme::
cargo test -p euv-ui --lib components::
cargo test -p euv-ui --lib chrome_policy::
```

Expected evidence:

- Theme tests resolve all 34 combinations and enforce contrast/canonical geometry.
- Component tests mount headless scenes and exercise controls, overlays, and router retention.
- Chrome-policy tests exercise safe-area and shell posture behavior.
- Route review confirms one registry entry, a valid mount function, and reachable navigation.

If a platform-specific behavior cannot be exercised in the current environment, mark it unverified rather than inferring success from source inspection. The exact `view!` examples are compile-checked against this baseline; other snippets remain source-backed recipes.
