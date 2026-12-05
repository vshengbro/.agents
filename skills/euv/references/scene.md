# Scene graph, ambient context and events

Source: `core/src/scene/` at `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` / `0.57.0`.
Verification: names/signatures checked against this source tree; code examples are illustrative and not compiled as standalone crates. Runtime behavior requires target/device verification.


There is **no virtual DOM**. `view!` emits mount helpers around the ambient
`Context` that create nodes in a flat, retained scene graph; clean-subtree
caching avoids relayout and repaint of unchanged regions.

## `NodeKind`

`View`, `Text(String)`, `Image(ImageBuffer)`, `Canvas(CanvasCaching)`,
`Input(InputNodeState)`, `ScrollView`, `Portal`, `Fragment`.
`CanvasCaching::{DynamicPerFrame, RetainedStatic}` controls whether canvas
commands are rebuilt every frame or retained.

## `Context` and scene ownership

`view!` opens one `Context` implicitly via `current_context()`; `App::mount`
binds it for the whole root closure. `Context` provides high-level builders
(each returns `NodeId`): `view`, `text`, `reactive_text`, `input`, `image`,
`canvas`, `canvas_with_caching`, `scroll_view`, `portal`, and `fragment`.

Structure and state are split by ownership:

- `Context`: `append`, `set_scroll_offset`, `set_virtual_scroll`,
  `bind_children`, `bind_children_keyed`, and event handlers. Its `bind_style`
  returns `()`.
- `SceneHandle`: `with_read`/`with_write` access the shared `SceneTree`;
  `bind_text` and `bind_style` return `Effect`. It also exposes
  `node_screen_bounds`, `set_virtual_scroll`, `start_transition`, `mark_dirty`,
  and `has_active_transitions`.
- `SceneTree` (through `SceneHandle::with_write`): `create_node`, `create_view`,
  `create_text`, `create_input`, `create_image`, `create_canvas`,
  `create_canvas_with_caching`, `create_scroll_view`, `create_portal`,
  `create_fragment`, `append_child`, `get_node`, `get_node_mut`, `live_node_count`,
  `replace_children`, `dispose_subtree`, `set_style`, `set_text`,
  `node_screen_bounds`, `mark_dirty`, `is_node_visible`, `update_focus`,
  `attach_scope`, and `collect_paint_damage`.

Use `ctx.canvas(style, painter)` or `ctx.canvas_with_caching(...)` for custom
drawing; `create_canvas` is a `SceneTree` method, not a `Context` method.

Threading helpers: `with_context(ctx, op)`, `has_context()`,
`current_platform()`, `into_text(value)`.

## `SceneHandle`

A cloneable handle to the tree shared with the `App`:
`SceneHandle::new_tree()`, `with_read(op, fallback)`, `with_write(op, fallback)`,
`bind_text`, `bind_style`, `node_screen_bounds`, `set_virtual_scroll`,
`start_transition`, `mark_dirty`, `has_active_transitions`. The read/write
entry points exist so non-UI threads (services, OTA fetchers) can touch the
tree without holding a borrow across a callback.

The `PageRetention::Freeze` router drives the subtree through
`freeze_subtree(root)`, `freeze_subtree_animated(root, exit_transition)`,
`resume_subtree(root)` and `activate_subtree(root)`. The router freezes the
page's attached `Scope`; `freeze_subtree` itself hides the root
(`Display::None`), cancels transitions, and dispatches lifecycle callbacks.
Coalesced reactive updates flush when the scope resumes.

## Events

Handlers are attached per node, not delegated from a root:
`on_click`, `on_change`, `on_scroll`, `on_pointer_down`, `on_pointer_move`,
`on_pointer_up`, `on_pointer_enter`, `on_pointer_leave`, `on_focus`, `on_blur`,
`on_hover`, `on_key`, plus `set_a11y(node, A11yProps)`.

`view!` props (`on_click: move |_: &UiEvent| { … }`) are implemented by the
corresponding `Context` handler methods. `UiEventHandler` and `UiEvent` are the
concrete event types; `InputState` (polled keyboard/pointer/scroll) is the
game-loop path, driven by `App::step_game_frame`.

## Transitions

`NodeTransition` + `Easing` drive animated property changes. The full curve set
is `Linear`, `EaseOutCubic` (default), `EaseInOutCubic`, `EaseOutBack`,
`EaseOutQuint`, `EaseInCubic`, `SpringGentle` and `SpringSnappy`; `start_transition`,
`tick_transitions(dt)` and `has_active_transitions()` advance them, and
`App::has_active_animations()` reports whether the frame loop must keep
rendering. Overlays, drawers and sheets must stay strictly monotonic — reach
for `EaseOutQuint` / `EaseOutCubic` and never an overshooting spring.

## Dynamic (OTA) slots

`core/src/dynamic/` provides component-level and page-level live updates.
Hyperlane v1 shares `ReleaseManifest`, pinning, verification and rollback across
`DeliveryChannelMode::{WasmComponent, DeclarativeData}`; default tracks are
`abi-v1-wasm` / `abi-v1-data`. `DynamicReleaseRuntime` consumes
`UpdateClientConfig` and a `ReleaseTransport` (for example
`HttpReleaseTransport`), stages `CandidateMailbox` entries, and persists
`BusinessStateStore`. `WasmDynamicManager` / `RegistryWasmFetcher` /
`WasmSandboxConfig` implement the executable track. The `slot { id: "…" }` /
`page_slot { route: "/…" }` elements mount the active bundle with an optional
`fallback`; the public root-exported fallback closure alias is `DynamicSlotFallback`
(defined in `core/src/scene/dsl/view_runtime/`). The CLI dev server publishes
`/__euv_ota/manifest.json`; production release endpoints are managed by
`euv update`. See [Core API](api-core.md).
