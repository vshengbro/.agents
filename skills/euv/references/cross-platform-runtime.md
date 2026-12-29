# euv-ui 0.73.13 cross-platform runtime patterns

> Baseline: euv-ui **0.73.13** / `f8131536bac6eff5b69c0d9d7957711681d58506`.

Examples are illustrative and were not compiled as standalone crates. Focused regression commands are listed in [verification.md](verification.md).

This reference covers the current native scene, layout, soft-keyboard, gesture, overlay, transition, blur-isolation, and idle-power contracts. Import core types/macros from `euv` and UI APIs from `euv-ui`; see [public-api.md](public-api.md).

## 1. Rendering model

`euv-ui` renders through a retained native scene graph, not a DOM:

- `view!` mounts nodes into the ambient `Context` and returns a `NodeId`.
- `NodeId` contains an arena index and generation counter; stale handles are rejected after node reuse.
- `SceneTree` is a flat generation-indexed arena with dense style, topology, metadata, dirty flags, and portal/scroll registries.
- `SceneHandle` provides `with_read`, `with_write`, and `mutate` for reactive scene updates.
- `SceneTree::create_view(style)`, `create_text(content, style)`, `create_input(...)`, `create_scroll_view(...)`, and `create_portal(...)` are the low-level constructors.

Prefer `view!` and components. Drop to `SceneTree` only for targeted reactive patches, anchoring, or custom node kinds.

Evidence: `core/src/scene/id/struct.rs`, `core/src/scene/tree/struct.rs`, `core/src/scene/tree/impl.rs`, `ui/src/lib.rs`.

## 2. Typed styles and node composition

`style!` is keyless, strongly typed, and pre-bound:

```rust
let palette: ThemePalette = tokens.get_palette();
let geometry: ThemeGeometry = tokens.get_geometry();
let row_style: Style = style! {
    Width::Size(Length::Percent(100.0))
    Flex::Direction(FlexDirection::Row)
    Flex::AlignItems(AlignItems::Center)
    Space::Gap(Length::Number(SPACE_SM))
    Space::Padding(Edges::all(SPACE_MD))
    Paint::Background(palette.get_card())
    Paint::Border(Border::new(geometry.get_border_width(), palette.get_border()))
    Paint::Radius(Length::Number(geometry.get_radius_md()))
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
- `mount_row` / `mount_column` enforce direction for the initial style. Because `bind_style` replaces the whole style, always declare `Flex::Direction(FlexDirection::Row)` / `Flex::Direction(FlexDirection::Column)` in reactive row/column styles and in reusable pre-bound styles.
- No inline `style: style! { ...}`, inline style blocks, or chained `Style::default()` inside `view!`.
- Bind handlers and painters before the macro when they contain multiple statements.
- Use semantic variable names, generated accessors, and `.set(...)` / `.set_if_changed(...)` for reactive mutation.

Evidence: `AGENTS.md`, `showcase/src/pages/overview/fn.rs`, `ui/src/component/form/impl.rs`.

## 3. Theme lifecycle and live/frozen route state sync

Create and provide reactive theme state once at the application root:

```rust
let theme: UiThemeState = use_theme(DesignScheme::Shadcn, ThemeMode::Light);
provide_theme(theme.clone());
let tokens: ThemeTokens = theme.current_tokens();
```

- `theme.toggle_mode()` and `theme.select_scheme(...)` update the memoized token bundle.
- `use_live_tokens(fallback)` subscribes the current reactive observer to the ambient theme.
- `live_tokens_untracked(fallback)` reads the same theme inside handlers, painters, and `bind_children` closures without subscribing — never capture stale mount-time `ThemeTokens` inside `bind_children`.
- `EuvRouterOutlet::with_theme(...)` remaps retained page subtrees in place, preserving scroll and component state.
- **Bi-directional live & `PageRetention::Freeze` sync**: Topbar theme, mode, and settings controls MUST stay bi-directionally synchronized with `/settings` and `/themes` both while active and when resuming frozen routes. Avoid one-way local copies of shared `ShowcaseState` signals.
- **Native docs navigation**: `DocsViewerState::home_route()` selects the canonical home route. `/directory` is a real sidebar-free full-directory page; the sidebar is hidden on home and `/directory` and project-scoped inside project routes. The current viewer omits the redundant mobile bottom nav: the header directory button opens the scoped drawer directly, and desktop/article breadcrumbs use `breadcrumb_trail_for_route` plus `EuvAppShell::breadcrumb_trail` / `on_breadcrumb_click`. `DOCS_BNAV_CATALOG_ROUTE` and `bottom_nav_items` remain public for legacy consumers but are not mounted by the current viewer. Static HTML and native catalog copy feedback reset after 1800 ms.
- **Live OS appearance**: Keep `ThemeModePreference::System` responsive after startup. macOS observes `AppleInterfaceThemeChangedNotification` and wakes idle AppKit loops; Linux polls desktop appearance on a 500 ms throttle; Android queues changes until the native handle is ready; Web tracks `prefers-color-scheme`. Backends emit `ThemeChanged` only on actual mode changes.
- Custom themed components should mark theme-owned nodes and attach their reactive scope, following built-in component implementations.

Evidence: `ui/src/hook/runtime/fn.rs`, `ui/src/hook/context/{struct,impl,fn}.rs`, `ui/src/router/impl.rs`, `showcase/src/pages/settings/fn.rs`, `docs/src/viewer/{const,fn,impl}.rs`, `core/src/platform/macos/{fn,impl}.rs`, `core/src/platform/linux/impl.rs`, `cli/src/builder/android/euv_activity.java.tmpl`, and `core/src/platform/web/{fn,impl}.rs`.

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
- `EuvResponsiveGrid`: defaults to 1/2/3 columns at Compact/Medium/Expanded; `cols_compact`, `cols_medium`, and `cols_expanded` override the caps. `resolve_balanced_columns` selects a balanced cap for the current item count, and `partition_balanced_rows` exposes the corresponding ordered row indices. Do not promise a fixed column count for a partial item set.
- `EuvAppShell`: desktop permanent sidebar, mobile drawer, optional mobile bottom nav, safe-area-aware chrome, and scroll auto-hide (compact/mobile viewports only; desktop topbar stays permanently visible).
- `EuvChromeLayoutPolicy::resolve(&ShellViewportMetrics)` returns `ResolvedChromeLayout` for desktop, watch, side-safe-rail, top-safe-header, and bottom-floating-dock postures; use `resolve_for_platform(metrics, platform)` when host-specific Web top-inset behavior is required. Reuse this policy instead of duplicating safe-area logic. `WatchCompact` requires both `width < 300` and `height < 340`, so a phone shortened by a soft keyboard or narrow split-screen pane is not misclassified. Bottom-only safe-area insets still contribute to footer/body bottom clearance.

Evidence: `core/src/style/layout_prop/enum.rs`, `ui/src/hook/runtime/fn.rs`, `ui/src/component/layout/enum.rs`, `ui/src/component/layout/impl.rs`, `ui/src/chrome_policy/`.

## 5. Safe area and soft-keyboard viewport clearance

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

Safe-area and IME rules:

- Read hardware insets from `use_window()` or `Context::get_safe_area()`. Convert to `Edges` for custom portals and edge-hugging controls; clamp floating panels to the safe rectangle and available viewport height.
- **Keep `SafeAreaInsets.bottom` free of `ime.bottom`**: Soft-keyboard height is tracked separately (`Context::get_keyboard_visible()` / keyboard rect), NEVER folded into `SafeAreaInsets.bottom`.
- **Hide mobile bottom dock when keyboard opens**: While `keyboard_visible == true`, `EuvAppShell` hides the floating mobile bottom navigation dock so it never hovers mid-screen above the soft keyboard.
- **16dp focused-input clearance & zero trailing void**: While the keyboard is open, the active scroll container adds temporary bottom scroll allowance to lift the focused input at least `KEYBOARD_INPUT_BOTTOM_CLEARANCE_DP` (`16.0` dp) above the keyboard top and `KEYBOARD_INPUT_TOP_CLEARANCE_DP` (`12.0` dp) below top chrome. When the keyboard hides, scroll bounds re-clamp immediately so zero empty trailing void remains.
- Let `EuvAppShell`, `EuvModal`, and `EuvDrawer` apply their built-in safe-area policy; do not introduce CSS custom properties, meta-tag detection, or browser environment variables as a parallel contract. Web safe-area values pass through `sanitize_web_safe_area_insets`; normal browser tabs must not add synthetic top padding, while standalone/fullscreen and physical cutouts retain their insets.

Evidence: `core/src/window/config/struct.rs`, `core/src/scene/event/const.rs`, `core/src/scene/tree/impl.rs`, `ui/src/hook/runtime/fn.rs`, `ui/src/component/layout/impl.rs`.

## 6. Gestures and scroll containment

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

Tap requires both bounded net displacement and bounded cumulative path length. `GestureKind` variants are `Tap`, `SwipeLeft`, `SwipeRight`, `SwipeUp`, `SwipeDown`, and `Drag`.

### Ambient event stream and scroll chaining

`use_gesture_events()` returns `Signal<Option<GestureEvent>>`. Its ambient `GestureEventKind` has nine variants (`Tap`, `DoubleTap`, `LongPress`, four swipe directions, `Pan`, `Pinch`), distinct from the six-variant manual `GestureKind`. Deduplicate by `sequence` when an effect must react once per gesture:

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

Never set `Interact::StopScroll(Toggle::from(true))` on inline scrollables (`EuvCommand`, right sticky TOC, `EuvScrollArea`, `EuvCodeBlock`, `EuvMarkdownTable`, `EuvMermaid`). Reserve explicit scroll locks strictly for Tier 0 overlay barriers and interactive chart zoom regions. Do not install browser touch handlers or invent a window-event wrapper.

Evidence: `ui/src/hook/runtime/fn.rs`, `ui/src/hook/gesture/`, `core/src/window/input/`.

## 7. Overlays, transitions, and `BackdropBlur` isolation

- Mount the overlay subtree once; toggle its open signal. `EuvModal`, `EuvDrawer`, `EuvSheet`, and `EuvWebViewSheet` keep children mounted while switching `Display` and `PointerEvents`.
- Use `EuvOverlayStack::bind_signal(open, label, z_index)` for interactive overlays that own an open signal (`EuvModal`, `EuvDrawer`, `EuvSheet`, `EuvWebViewSheet`, `EuvPopover`, `EuvHoverCard`, `EuvSelect`, `EuvCombobox`, `EuvDatePicker`, `EuvDropdown`, context/navigation menus, fullscreen portals) so Back/Escape and shell gestures see them in priority order: highest `z_index`, then newest registration. `EuvTooltip` uses a non-blocking `Z_INDEX_TOOLTIP` portal without an overlay-stack entry.
- Call `tree.clear_subtree_hover(root)` when dismissing overlays so stale hover paint never lingers on re-open.
- **Node-scoped transition cancellation**: Use `SceneTree::cancel_node_transitions(node)` on chrome/ancestor nodes whose descendant transitions must survive. Do not blanket-cancel a shared ancestor during route switches or `AppState != Active` pauses; router code intentionally uses subtree cancellation when tearing down or hiding specific route wrappers.
- **Clipped and z-ordered `BackdropBlur`**: Isolate and clip `DrawCommand::BackdropBlur` regions strictly within their owning layer behind `Z_INDEX_CHROME` (`100`) and `Z_INDEX_DRAWER` (`201`) so page blur surfaces never bleed over the top navbar or sidebar.
- Use framework z-index constants: content 1, chrome 100, tooltip 140, floating 150, overlay 200, drawer 201, modal 1000, toast 1100, fullscreen 1200.
- For anchored custom popovers, use `SceneTree::node_screen_bounds(trigger)` after layout and clamp the popover to safe-area edges and available height.
- Fullscreen state is thread-local application-wide: `use_fullscreen_active()`, `enter_fullscreen_for_portal(ctx, portal)`, `exit_fullscreen()`, and `sync_external_fullscreen_exit()` coordinate shell chrome, OS immersive state, and fullscreen overlay dismissal. `EuvFullscreenButton::toggle(sig, tokens)` provides the canonical controlled button.

Evidence: `core/src/scene/tree/impl.rs`, `core/src/render/gpu/fn.rs`, `ui/src/component/layout/impl.rs`, `ui/src/router/impl.rs`, `ui/src/overlay_stack/impl.rs`, `ui/src/hook/context/fn.rs`, `ui/src/component/fullscreen_btn/impl.rs`.

## 8. Pointer interaction and accessibility

Built-in controls own their interaction paint:

- Buttons set hover paint and register `Context::on_hover`, `on_pointer_down`, `on_pointer_up`, and `on_pointer_cancel`. Secondary pointer-down dispatches `EventKind::ContextMenu(Point)` through `Context::on_context_menu` without triggering `Click`; built-in text inputs attach the native Cut/Copy/Paste/Select All menu. `EuvInput::password(true)` adds the built-in Show/Hide control, and `.trailing(node)` mounts a non-shrinking inline action slot that stops event propagation.
- Interactive colors come from `ThemePalette::interaction_colors(...)`: hover and press change ONLY background tint (never text content, foreground color, font weight, or border width/color). Clipboard reads use `request_system_clipboard`; native callbacks are immediate, while Web reads `navigator.clipboard.readText()` and falls back to the process-local cache.
- Every interactive control (`EuvSwitch`, `EuvCheckbox`, `EuvRadioGroup`, dropdown/select/combobox/datepicker triggers, `EuvCommand` items, `EuvCollapsible`, `EuvTagInput`, clickable `EuvItem`) MUST expose bg-only hover feedback plus `A11yProps` roles, labels, values, checked/disabled state, and focusability. Audit existing controls: the current `EuvSelect` and `EuvCombobox` trigger rows do not yet set explicit a11y props.
- Interactive keypads and custom pressable tiles MUST set `focusable: true` and clear pressed state on both `on_pointer_leave` and `on_pointer_cancel`.

```rust
let control: NodeId = view! {
    row {
        style: control_style
        role: A11yRole::Button
        a11y_label: "Refresh".to_string()
        focusable: true
        on_click: on_refresh
        text { "Refresh" }
    }
};
```

Use `PaintStyle::set_focus_ring(...)` for a typed focus ring when a custom control needs one. Do not rely on a global CSS focus reset or simulate disabled/focus states with class names.

Evidence: `ui/src/component/button/impl.rs`, `ui/src/component/form/impl.rs`, `ui/src/hook/context/fn.rs`, `core/src/style/sheet/impl.rs`.

## 9. Router outlet, Frame-1 completeness, and static `Idle` settling

`EuvRouter::route_component(path, title, factory)` registers a typed component page; `route_with_retention(path, title, retention, builder)` is the direct `NodeId` alternative (`PageRetention::{Freeze, Destroy, Alive}`).

`router.outlet(fallback)` creates the reactive outlet with modifiers `with_theme(theme)`, `with_page_padding(signal)`, `with_route_order(paths)`, and `with_double_back_exit(true)`. Do not build a second route match table in the showcase app; use `SHOWCASE_ROUTES` (26 routes) as the single registry.

- **Complete Frame-1 rendering**: When the glyph atlas grows during Frame 1, rescale pending glyph UV coordinates incrementally so all text renders cleanly on the very first presented frame with zero missing glyphs.
- **Static `Idle` pill & zero-CPU sleep**: When a static route stops animating, the showcase shell schedules one low-power settle paint after the crate-private `IDLE_SETTLE_SECS` (`0.35` s / 350 ms), updating the topbar FPS pill through the crate-private `SHELL_FPS_IDLE_LABEL` (`"Idle"`) before parking without a continuous frame loop (`0.0` FPS; measure near-zero CPU). Non-game pages MUST NOT run idle `rAF` loops; animated routes (`/game`, `/game3d`, `/water`, `/blender`, `/stress`) MUST suspend cleanly on `SystemEvent::Background`.

Evidence: `ui/src/router/impl.rs`, `core/src/app/runner/const.rs`, `core/src/app/runner/impl.rs`, `ui/src/component/layout/const.rs`, `showcase/src/pages/shell/fn.rs`.

## 10. Verification and failure handling

Run from the euv source workspace:

```bash
cargo check -p euv-ui -p euv-docs -p euv-showcase
cargo test -p euv-ui --lib
cargo test -p euv-docs
cargo test -p euv-showcase
cargo test -p euv-ui --lib round4_tooltip_portal_zero_reflow_hovercard_escape_and_live_theme_hover_styles
cargo test -p euv-ui --lib input_trailing_slot_renders_inline_without_text_overlap_or_wrap
cargo test -p euv-ui --lib password_input_clears_placeholder_initial_value_and_toggles_plaintext_without_overlap
cargo test -p euv-core --lib tests::resource::
cargo run -p euv-cli --bin euv -- verify --suite all \
  --baseline benchmarks/observability/baselines/v1.json \
  --json-out /tmp/euv-verify-ui.json
python3 benchmarks/observability/scripts/validate_verify_protocol.py \
  --baseline benchmarks/observability/baselines/v1.json /tmp/euv-verify-ui.json
```

Expected evidence:

- Theme tests resolve all 34 combinations and enforce WCAG contrast, bit-exact hover invariance, and canonical geometry.
- Component, chrome-policy, docs, and showcase tests exercise controls, overlays, keyboard clearance, blur isolation, router retention, and all-route multi-viewport `UiAnomalyAuditor` cleanliness.
- The protocol suite uses synthetic verify scenes; showcase tests separately traverse `SHOWCASE_ROUTES`. See [verification.md](verification.md) for exact metrics, baseline gates, and coverage boundaries.

If a platform-specific behavior cannot be exercised in the current environment, mark it unverified rather than inferring success from source inspection. Preserve failed JSON reports and diagnose the cited rule; never replace an unobservable metric with zero.
