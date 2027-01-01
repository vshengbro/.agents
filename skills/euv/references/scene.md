# Scene graph, ambient context, events, and lifecycle

Source baseline: `core/src/scene/` (boxed `NodeKind::{Input,Image}`, slice-based `replace_children(&[NodeId])` / `replace_children_safe(&[NodeId])`, `with_mount_batch`, `bind_text_into`, and `NodeTransition` `set_*` setters synced to `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0`; initial scene guide captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).

Verification: names/signatures checked against this source tree. Code examples are illustrative and were not compiled as standalone crates. Focused regression commands are listed in [verification.md](verification.md). Runtime behavior requires target/device verification.

There is **no virtual DOM**. `view!` emits mount helpers around the ambient `Context` that create nodes in a flat, retained, generation-indexed scene graph. Clean-subtree caching avoids relayout and repaint of unchanged regions.

## `NodeKind` and node data

`NodeKind` variants are `View`, `Text(String)`, `Image(Box<ImageBuffer>)`, `Canvas(CanvasCaching)`, `Input(Box<InputNodeState>)`, `ScrollView`, `Portal`, and `Fragment`. `CanvasCaching::{DynamicPerFrame, RetainedStatic}` controls whether canvas commands are rebuilt every frame or retained.

Public node-related types include:

- `NodeId`: generation-checked `Copy` handle with `get_index`, `get_generation`, `as_usize`, and `is_valid`;
- `SceneNode`: `Data` getters for kind, style, layout box, dirty flags, interaction state, and lifecycle/a11y/canvas/scope accessors;
- `LayoutBox`, `InteractionState`, and `ThemeBaseline`;
- `NodeRefTarget` and `TextNodeContent`, used by `view!` for `node_ref:` and static/reactive text bodies.

## `Context` and ambient helpers

`view!` opens one `Context` implicitly via `current_context()`. `App::mount` binds it for the whole root closure. `Context::new(scene: SceneHandle, platform: PlatformKind)` is also public.

Builders each return `NodeId`: `view`, `text`, `reactive_text`, `input`, `image`, `canvas`, `canvas_with_caching`, `scroll_view`, `portal`, and `fragment`. Use `ctx.canvas(style, painter)` or `ctx.canvas_with_caching(...)` for custom drawing; `create_canvas` is a `SceneTree` method, not a `Context` method.

Structure/state methods:

- `append`, `append_many`, `bind_children`, `bind_children_keyed`, and `bind_style` (`()` return);
- `set_scroll_offset`, `set_virtual_scroll`, and `start_transition`;
- event handlers and `set_focusable`/`set_a11y`;
- responsive/runtime getters such as `get_breakpoint`, `get_viewport_size`, `get_theme_mode`, `get_platform`, `get_safe_area`, `get_app_state`, `get_network_status`, `get_keyboard_visible`, `get_keyboard_height`, `get_orientation`, `get_locale`, and `get_active_touches`;
- `safe_area_signal`, `safe_area`, `immersive_fullscreen_signal`, `is_immersive_fullscreen`, `set_immersive_fullscreen`, `enter_immersive_fullscreen`, and `exit_immersive_fullscreen`;
- `app_state_signal`, `emit_page_appear`, `emit_page_disappear`, `emit_subtree_appear`, and `emit_subtree_disappear`;
- `elapsed_ms`, `schedule_timeout`, `cancel_timeout`, `next_timeout_delay_ms`, and `drain_due_timeouts`;
- `request_exit` and `copy_to_clipboard`.

Ambient/runtime helpers:

- `with_context(ctx, op)` binds a context and restores the previous one on exit;
- `with_current_context(op)` borrows the active context, creating a temporary headless context when none is bound;
- `current_context()` returns a clone, also falling back to a new headless context;
- `has_context()` and `current_platform()`;
- `into_text(value)`, `mount_reactive_text`, `bind_style_current`, and `bind_children_current`;
- `register_frame_wakeup`, `clear_frame_wakeup`, `notify_frame_needed`, `take_frame_needed`, and `is_frame_needed`;
- `request_cancel_scroll_inertia` and `take_cancel_scroll_inertia_request`.

`NodeRefTarget` is implemented for `NodeId`, `Option<NodeId>`, `Cell<NodeId>`, `Rc<Cell<NodeId>>`, `Cell<Option<NodeId>>`, and `Rc<Cell<Option<NodeId>>>`. `TextNodeContent` is implemented for `String`, `&str`, `&String`, `Cow<str>`, and suitable zero-argument text-producer closures.

## Geometry and color helpers

- `Rect::intersects_segment(&self, p0: Point, p1: Point, pad: f32) -> bool` uses Liang-Barsky slab clipping against the rectangle expanded outward by `pad`.
- `Color::relative_luminance(&self) -> f32` computes WCAG 2.1 relative luminance from the 8-bit sRGB RGB channels.
- `Color::wcag_contrast_ratio(&self, other: Self) -> f32` returns `(L_max + 0.05) / (L_min + 0.05)` in `1.0..=21.0`; alpha is not composited.

Evidence: `core/src/style/length/impl.rs`, `core/src/style/color/impl.rs`.

## `SceneTree`

Access the tree through `SceneHandle::with_read`/`with_write` or a bound `Context`.

### Creation and topology

- Constructors: `get_root`, `create_node`, `create_view`, `create_text`, `create_input`, `create_image`, `create_scroll_view`, `create_canvas`, `create_canvas_with_caching`, `create_portal`, and `create_fragment`.
- Topology mutation: `append_child`, `append_children`, `replace_children(&[NodeId])`, `replace_child`, and `set_children_detached`.
- Traversal/query: `get_node`, `get_node_mut`, `live_node_count`, `children_iter`, `for_each_child`, `for_each_child_rev`, `child_count`, `has_children`, `first_child`, `last_child`, `next_sibling`, `prev_sibling`, `children_vec`, and `is_in_subtree`.

### Content, style, and lifetime

- `set_style`, `mutate_style`, `set_text`, `set_text_str`, `mutate_text`, and `set_image`;
- `mark_dirty`, `dispose_subtree`, and `dispose_subtree_collect`;
- `attach_scope`, `attach_lifecycle`, `collect_subtree_scope_ids`, `collect_subtree_lifecycles`, and `collect_visible_lifecycles`.

`dispose_subtree_collect` returns `DisposedSubtreePayload` (owner tags, fallback scope cleanups, and `(NodeId, Rc<dyn Lifecycle>)` entries) so the caller can finalize scopes/lifecycles after releasing the tree borrow.

### Queries, damage, and effects

- `node_screen_bounds`, `node_effective_opacity`, `is_node_visible`, `is_node_structurally_visible`, and `is_node_interactive`;
- `portal_nodes`, `has_portal_nodes`, `scroll_nodes`, and `has_scroll_nodes`;
- `has_extras`, `has_lifecycle`, `has_scope`, `compact_paint`, `paint_effect`, and `effect_table`;
- `collect_paint_damage`, `propagate_effect_damage`, and `effect_dependency_damage`;
- `set_backdrop_blur`, `backdrop_blur_radius`, and `has_backdrop_blur_nodes`.

Public damage types include `DamageRegion` (from `render`), `DirtyRectSet`, `DirtyRectStrategy`, `PortalBackdropRegion`, and `EffectDamageReport`. `DirtyRectSet::default()` is the empty constructor; `DirtyRectSet::full()` requests full-viewport damage.

### Focus, scrolling, keyboard, and selection

- `update_focus`, `request_scroll_into_view`, and `flush_scroll_into_view_requests`;
- `set_keyboard_inset`, `request_keyboard_avoidance`, and `ensure_focused_input_visible_above_keyboard`;
- `active_webview_node` and `set_active_webview_node`;
- `effective_text_select_mode`, `is_node_selectable`, and `effective_selection_color`;
- `text_selection`, `set_text_selection`, `clear_text_selection`, `get_selected_text`, `get_selected_text_within`, and `select_all_text`. `get_selected_text` prefers the focused input selection before falling back to scene text selection.

`SelectionState::single(node_id, anchor_char, focus_char)` constructs a single-node character-range selection. Multi-node selection state is represented by the same public type and the tree's selection APIs.

## `SceneHandle`

A cloneable handle to the tree shared with the `App`:

- `new_tree`, `with_read(op, fallback)`, and `with_write(op, fallback)`;
- `mutate`, `mutate_style`, `with_mount_batch`, `replace_children_safe(&[NodeId])`, `remove_and_dispose_child`, and `dismiss_portal_immediate`;
- `bind_text`, `bind_text_into`, and `bind_style` → `Effect`;
- `node_screen_bounds`, `set_virtual_scroll`, `start_transition`, `mark_dirty`, and `has_active_transitions`;
- `freeze_subtree`, `freeze_subtree_animated`, `resume_subtree`, `activate_subtree`, `update_subtree`, `emit_subtree_appear`, and `emit_subtree_disappear`;
- `get_selected_text`, `get_selected_text_within`, and `clear_text_selection`;
- `has_deferred_writes` and `flush_deferred_writes`.

The read/write entry points use `try_borrow`/`try_borrow_mut` and return the caller-provided fallback on re-entrant borrow failure. `mutate` queues re-entrant writes; the outermost borrow exit drains them in FIFO order.

The `PageRetention::Freeze` router drives subtrees through `freeze_subtree`, `freeze_subtree_animated`, `resume_subtree`, and `activate_subtree`. `freeze_subtree` hides the root with `Display::None`, cancels transitions, freezes attached scopes, and dispatches lifecycle callbacks. Coalesced reactive updates flush when the scope resumes.

## Events and accessibility

Handlers are attached per node, not delegated from a root. `Context` exposes `on_click`, `on_context_menu`, `on_change`, `on_scroll`, `on_pointer_down`, `on_pointer_move`, `on_pointer_up`, `on_pointer_cancel`, `on_pointer_enter`, `on_pointer_leave`, `on_focus`, `on_blur`, `on_hover`, `on_key`, and `set_a11y`.

- `EventHandler = Rc<RefCell<dyn FnMut(&Event)>>`.
- `Event` carries a target `NodeId` and `EventKind`.
- `EventKind` variants are `Click(Point)`, `ContextMenu(Point)`, `PointerDown(Point)`, `PointerMove(Point)`, `PointerUp(Point)`, `PointerCancel`, `PointerEnter`, `PointerLeave`, `Scroll(Point)`, `KeyDown(KeyCode, Modifiers)`, `KeyUp(KeyCode, Modifiers)`, `TextInput(String)`, `Change(String)`, `Focus`, and `Blur`. Secondary pointer-down dispatches the nearest context-menu handler without synthesizing `Click`; bubbling stops at portals, fixed-position barriers, or explicit event-propagation barriers.
- `view!`'s `on_hover` installs the same handler for pointer enter and leave; `on_key` maps to key-down. `on_pointer_cancel` is available on `Context` but is not a `view!` property keyword.
- `InputState` is the polled keyboard/pointer/scroll path for game loops, driven by `App::step_game_frame`.

`view!` props such as `on_click: move |_: &Event| { … }` are implemented by the corresponding `Context` methods. Accessibility uses `A11yRole`, `A11yProps`, and `A11yTree`; individual `view!` accessibility props and a complete `a11y:` value are mutually exclusive.

## Transitions

`NodeTransition` + `Easing` drive animated opacity, translation, and scale changes without rerunning layout. The full curve set is `Linear`, `EaseOutCubic` (default), `EaseInOutCubic`, `EaseOutBack`, `EaseOutQuint`, `EaseInCubic`, `SpringGentle`, and `SpringSnappy`.

Constructors include `NodeTransition::for_node`, `route_enter`, `route_slide_enter`, `route_slide_exit`, `fade`, `slide_fade`, `modal_enter`, and `modal_exit`; configure fields through generated `set_*` setters (`set_delay`, `set_duration`, `set_easing`, `set_from_opacity`, `set_to_opacity`, `set_from_tx`, `set_to_tx`, `set_from_ty`, `set_to_ty`, `set_from_scale`, `set_to_scale`, `set_hide_on_complete`; redundant `with_*` builders were removed in `0.78.8`). `sample` and `is_complete` inspect a transition.

`start_transition`, `tick_transitions(dt_secs)`, and `has_active_transitions()` advance/query transitions. Transform changes invalidate subtree bounds so revealed controls remain hit-testable. `App::has_active_animations()` reports whether the frame loop must keep rendering. For strictly monotonic overlay motion, choose non-overshooting curves such as `EaseOutQuint` or `EaseOutCubic`.

## One-shot timeouts

`Context` schedules portable one-shot callbacks without busy-spinning:

```rust
let timer: u64 = ctx.schedule_timeout(120, move || {
    // Runs once after at least 120 ms of wall-clock or logical frame time.
});
ctx.cancel_timeout(timer); // No-op if already fired or if timer == 0.
let remaining: Option<u64> = ctx.next_timeout_delay_ms();
let fired: usize = ctx.drain_due_timeouts();
```

Delays are clamped to at least 1 ms. Deadlines use both a monotonic wall clock and the context's deterministic logical clock, so stepped/headless frames can fire timers without real sleeping. `drain_due_timeouts` invokes callbacks outside the timer borrow and returns the number fired. The source test `context_schedule_timeout_fires_deterministically_and_honors_cancel` covers deterministic firing and cancellation.

## Network image cache

Public helpers are `cache_network_image`, `cached_network_image`, `clear_network_image_cache`, `complete_network_image_load`, and `request_network_image`, with `NetworkImageCallback = Rc<dyn Fn(Option<ImageBuffer>)>`.

`request_network_image` invokes the callback immediately for an empty URL or cache hit. Automatic fetch/decode is implemented only on `wasm32`; on native targets a cache miss invokes the callback with `None`, so native callers must populate the cache or complete the load themselves.

## Dynamic (OTA) slots

`core/src/dynamic/` provides component-level and page-level live updates. Hyperlane v1 shares `ReleaseManifest`, pinning, verification, and rollback across `DeliveryChannelMode::{WasmComponent, DeclarativeData}`; default tracks are `abi-v1-wasm` / `abi-v1-data`.

`DynamicUpdateHub` applies/rolls back component and page updates, exposes revision/telemetry signals, and mounts active content or fallback. The `slot { id: "…" }` / `page_slot { route: "/…" }` elements mount the active bundle with optional inline children or a `fallback:` closure. The public fallback alias is `DynamicSlotFallback = Rc<dyn Fn() -> NodeId>`.

The CLI dev server publishes `/__euv_ota/manifest.json`; production release endpoints are managed by `euv update`. See [Core API](api-core.md).

## Lifecycle and components

`Lifecycle` provides no-op defaults for `retention_policy`, `on_create`, `on_mount`, `on_update`, `on_activate`, `on_freeze`, `on_resume`, `on_unmount`, `on_destroy`, `on_error`, `on_appear`, `on_disappear`, `on_foreground`, `on_background`, `on_inactive`, `on_terminate`, and `on_system_event`. Its default retention policy is `PageRetention::Freeze`.

`Component: Lifecycle + Sized + 'static` adds `NEEDS_LIFECYCLE`, `render`, and `mount`. `ComponentProps` provides `init_props` for `#[derive(Props)]` components. See [Macros](api-macros.md) for `#[component]`, `Props`, and lifecycle fast-path behavior.

## Touch selection

`SelectionState` stores character offsets, including selections across text nodes. Use `extract_from` for a single node only. Touch-selection paint uses the themed accent only when it has sufficient chroma; neutral accents fall back to the default selection color. `hit_test_handle` returns `Start` or `End`; `hit_test_toolbar` returns `Copy` or `SelectAll`. Both return `None` on a miss. `SceneTree::compute_touch_selection_overlay(viewport)` returns `None` for inactive selection. During a drag the toolbar is hidden. `provide_theme` automatically synchronizes touch-selection toolbar tokens through the provider memo; `clear_provided_theme` detaches the watcher. Call `ThemeTokens::sync_touch_selection_theme(&scene)` manually only for tokens that do not flow through the provider. Avoid retaining scene borrows across callbacks.

```text
impl SceneHandle {
    pub fn dismiss_touch_selection(&self);
    pub fn is_touch_selection_active(&self) -> bool;
    pub fn touch_selection_overlay(&self, viewport: Size) -> Option<TouchSelectionOverlayGeometry>;
}

impl SceneTree {
    pub fn compute_touch_selection_overlay(&self, viewport: Size) -> Option<TouchSelectionOverlayGeometry>;
    pub fn dismiss_touch_selection(&mut self);
    pub fn get_mut_touch_selection_active(&mut self) -> &mut bool;
    pub fn get_mut_touch_selection_dragging(&mut self) -> &mut bool;
    pub fn get_mut_touch_selection_theme(&mut self) -> &mut TouchSelectionToolbarTheme;
    pub fn get_touch_selection_active(&self) -> bool;
    pub fn get_touch_selection_dragging(&self) -> bool;
    pub fn get_touch_selection_theme(&self) -> TouchSelectionToolbarTheme;
    pub fn is_touch_selection_active(&self) -> bool;
    pub fn set_touch_selection_active(&mut self, val: bool) -> &mut Self;
    pub fn set_touch_selection_dragging(&mut self, val: bool) -> &mut Self;
    pub fn set_touch_selection_input_node(&mut self, node_id: Option<NodeId>);
    pub fn set_touch_selection_pressed(&mut self, action: Option<TouchSelectionToolbarAction>);
    pub fn set_touch_selection_theme(&mut self, val: TouchSelectionToolbarTheme) -> &mut Self;
    pub fn touch_selection_input_node(&self) -> Option<NodeId>;
    pub fn touch_selection_pressed(&self) -> Option<TouchSelectionToolbarAction>;
}

impl TouchSelectionOverlayGeometry {
    pub fn hit_test_handle(&self, pos: Point) -> Option<TouchSelectionHandleKind>;
    pub fn hit_test_toolbar(&self, pos: Point, padding: f32) -> Option<TouchSelectionToolbarAction>;
}
```
