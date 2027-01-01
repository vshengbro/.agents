# euv-core public API

Source baseline: `euv` `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0`, Rust edition 2024 (workspace manifest, features, pins, web runtime, HTTP fetch, audio capture, slice-based `replace_children(&[NodeId])`, boxed `NodeKind::{Input,Image}`, `AppMode`, and `set_*` consolidations synced to `0.79.0`; detailed API inventory originally captured at `20c2fc9169a8c323ad95b8e59e37413ae94c8b3f` / `0.73.27`).

Scope: curated public API, not an exhaustive rustdoc dump. Names, signatures, module visibility, features, and target gates were checked against `Cargo.toml`, `core/src/lib.rs`, and the referenced source files. Examples are illustrative and are not compiled as standalone crates unless stated otherwise. Target/device behavior still requires verification on the intended target.

## Facade, workspace, and features

- `src/lib.rs` in the `euv` crate contains `pub use {euv_binding::*, euv_core::*, euv_macros::*, euv_reactive::*};`. Public `euv-core`, `euv-reactive`, and `euv-binding` items plus procedural macros therefore appear at the `euv` root; `euv-binding` is the strict one-directional reactive bridge connecting standalone `euv-reactive` and pure imperative `euv-core` for retained scene updates, lifecycle, routing, dynamic updates, error boundaries, fluid sensor binding, suspense, and declarative reactive UI bindings.
- On `wasm32`, the facade additionally re-exports `console_error_panic_hook`, `js_sys`, `wasm_bindgen`, `wasm_bindgen_futures`, and `web_sys`.
- `euv-ui` is a separate crate and is not re-exported by the `euv` facade.
- Both `euv` and `euv-core` define `default = []`, `devtools`, and `guest-wasm`; `euv/devtools` enables `euv-core/devtools`, and `euv/guest-wasm` enables `euv-core/guest-wasm`.
- `euv-core` depends on `serde`, `serde_json`, `tokio`, `raw-ptr-cast`, `lombok-macros`, and `compare_version`; non-`wasm32` targets add `wasmi` and `tokio` runtime features, while `wasm32` adds `js-sys`, `web-sys`, and `wasm-bindgen`.
- `core/src/lib.rs` privately declares and globally re-exports its pure imperative source groups (`app`, `concurrency`, `dynamic`, `font`, `game`, `layout`, `media`, `panic_forensics`, `parallel`, `platform`, `render`, `resource`, `runtime`, `scene`, `storage`, `style`, `sync_lock`, `system`, `time`, and `window`); reactivity lives in standalone `euv-reactive` and bridges to `euv-core` through `euv-binding`.
- Those group modules are not public namespace paths. Use root paths such as `euv::App`, `euv::SceneTree`, or `euv::Signal`, not `euv::core::...` or `euv::game::...`.

### Workspace dependency pins

The root `[workspace.dependencies]` pins internal `euv*` path crates to `0.79.0`. External pins at `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0` are `crate-cli = 17.119.0`, `lombok-macros = 17.119.0`, `raw-ptr-cast = 17.119.0`, `compare_version = 17.119.0`, `hyperlane = 24.137.0`, `hyperlane-plugin-sse = 24.137.0`, `clap = 4.6.10`, `syn = 3.0.13`, `quote = 1.0.47`, `proc-macro2 = 1.0.113`, `tokio = 1.55.1`, `serde = 1.0.230`, `serde_json = 1.0.158`, `serde_yaml = 0.9.34`, `chrono = 0.4.46`, `pulldown-cmark = 0.13.6`, `flate2 = 1.2.0`, `resvg = 0.51.0`, `wasmi = 2.0.6`, `wasm-bindgen = 0.2.131`, `wasm-bindgen-futures = 0.4.81`, `js-sys = 0.3.108`, `web-sys = 0.3.108`, and `console_error_panic_hook = 0.1.7`. Use these source pins; do not copy versions from a sibling checkout.

## Application and window

- `AppConfig` is `Clone + Data + Debug + PartialEq`; Lombok generates public getters/setters such as `get_window`, `set_window`, and `get_clear_color`.
- `App::{new, with_platform}` all return `Result<App, PlatformError>`; select windowed vs headless execution through `AppConfig::set_mode(AppMode::{Windowed, Headless})` (`AppMode::Windowed` is default). `with_platform(config, Box<dyn PlatformBackend>)` is the common constructor and installs the panic-forensics hook.
- `App::mount<F, C>(builder: F) -> NodeId` accepts `F: FnOnce() -> C`, `C: Component`. It creates a fresh ownership `Scope`, binds the ambient `Context`, mounts the component, replaces the scene root's children, activates the subtree, and disposes the previous mount scope. `NodeId` implements `Component` as a pass-through, so `app.mount(|| view! { ... })` is valid.
- `App::drop` pauses the frame pump, sends `WindowCommand::Close`, disposes `mount_scope`, clears frame-arena callbacks and pending `Context` timers, and clears all live and detached scene nodes (including root extras, `deferred_writes`, pending interaction events, `error_boundaries`, active transitions, and any active WebView bridge) using `try_borrow_mut()` and isolated scope/lifecycle finalization outside the borrow.
- Frame-loop APIs include `step_frame`, `step_game_frame(dt_secs)`, `run_frames(max_frames)`, `wait_idle_events`, `wait_idle_events_timeout`, `wait_background_events`, `has_pending_work`, `transition_to_idle_if_settled`, `has_active_animations`, `has_active_scroll_motion`, `dispatch_coalesced_window_events`, and `reconcile_active_touch_ids`.
- Render control includes `set_render_mode`, `set_present_mode`, `present_mode`, `set_adaptive_switch_mode`, `adaptive_switch_mode`, `adaptive_router_snapshot`, `adaptive_frame_metrics`, `set_fps_limit`, and `fps_limit`.
- Inspection includes `platform_kind`, `platform_capabilities`, `raw_window_handle`, `a11y_tree`, `get_window_state`, `get_running`, `get_last_rendered_revision`, `get_scene`, `get_renderer`, `get_context`, `get_input_state`, `get_dynamic_hub`, `last_frame_telemetry`, and `last_frame_damage`.
- Platform integration includes `queue_window_command`, `dispatch_window_event`, `dispatch_system_event`, `set_exact_physical_viewport`, `report_host_refresh_rate`, `notify_surface_lost`, `notify_surface_recreated`, and `handle_live_resize_now`.
- Clipboard/editing helpers include `write_clipboard`, `copy_selection`, `take_cut_selection`, and `cut_selection`. `take_cut_selection` removes the focused input selection, updates the process-local clipboard cache, emits change, and does not write to the OS; `cut_selection` additionally calls `write_clipboard` but still returns the removed text when that OS write fails.
- Core history is `Router::{at(String), path, push, back, forward, can_go_back}` with `DEFAULT_ROUTE_PATH = "/"`. This is distinct from `euv_ui::EuvRouter`.
- `WindowConfig` uses Lombok-generated setters returning `&mut Self`, including `set_title`, `set_size`, `set_width`, `set_height`, `set_render`, and `set_fullscreen`.
- `WindowCommand` variants are `SetTitle`, `SetSize`, `SetPosition`, `SetResizable`, `SetDecorations`, `SetAlwaysOnTop`, `SetFullscreen`, `SetVisible`, `SetCursor`, `SetIme`, `SetStatusBarStyle`, `RequestRedraw`, `SetRenderMode`, and `Close`. Each carries a `WindowId`; `App` drains the queue during frame processing.

See [Platforms](platform.md) and [Scene](scene.md).

## Scene, style, and layout

- `SceneTree` constructors: `create_node`, `create_view`, `create_text`, `create_input`, `create_image`, `create_scroll_view`, `create_canvas`, `create_canvas_with_caching`, `create_portal`, and `create_fragment`.
- Mutation and query APIs include `append_child`, `append_children`, `replace_children(&[NodeId])`, `replace_child`, `get_node`, `get_node_mut`, `set_style`, `mutate_style`, `set_text`, `set_text_str`, `mutate_text`, `set_image`, `set_scroll_offset`, `set_virtual_scroll`, `dispose_subtree`, `attach_scope`, `attach_lifecycle`, `mark_dirty`, `collect_paint_damage`, `node_screen_bounds`, `start_transition`, `tick_transitions`, and `has_active_transitions`.
- `SceneHandle::{new_tree, downgrade, strong_count, with_read, with_write, with_mount_batch, mutate, bind_text, bind_text_into, bind_style}` shares the tree with services. `with_read` and `with_write` require an explicit fallback value for re-entrant borrow failures. `WeakSceneHandle` (`Clone + CustomDebug + Default`) exposes `upgrade() -> Option<SceneHandle>` plus no-op/fallback forwarders `with_read`, `with_write`, `mutate`, `mark_dirty`, `node_screen_bounds`, and `remove_and_dispose_child`; store `WeakSceneHandle` inside retained node callbacks and cleanup closures to avoid `Rc` reference cycles.
- `Context` provides high-level builders, event handlers (including `on_context_menu`), `bind_children`, `bind_children_keyed`, responsive signals, clipboard/exit helpers, and one-shot timeouts. `Context::bind_style` returns `()`; `SceneHandle::bind_style` returns `Effect`.
- Public scene types include `NodeId`, `NodeKind`, `NodeTransition`, `Easing`, `PageRetention`, `Lifecycle`, `LifecyclePhase`, `Component`, `ComponentProps`, `DirtyFlags`, `Event`, `EventKind`, `EventHandler`, `CanvasDrawCallback`, `DynamicSlotFallback`, `InputNodeState`, `SelectionState`, and `ContextTimeoutCallback`. Safety helpers exported from `core/src/sync_lock/` are `safe_rwlock_read`, `safe_rwlock_write`, `try_safe_rwlock_read`, `try_safe_rwlock_write`, `safe_clamp_f32`, `safe_clamp_f64`, and `safe_utf8_prefix`.
- `CanvasCaching::{DynamicPerFrame, RetainedStatic}` controls canvas command retention. `AxisAlignedBox3D` is the 3D bounds type.
- `Length` variants are `Auto`, `FitContent`, `Number`, `Percent`, `Fraction`, `ViewportWidth`, and `ViewportHeight`. `Length::resolve` returns `None` for `Auto`, `FitContent`, and `Fraction`.

See [Scene](scene.md), [Layout](layout.md), and [Macros](api-macros.md).

## Reactivity

- `Signal<T>` is a `Copy` generation-checked handle. Constructors are `new` and `new_detached`; reads are `get`, `get_untracked`, `try_get`, `try_get_untracked`, `with`, `with_ref`, `with_ref_untracked`, `try_with_ref`, and `try_with_ref_untracked`; writes are `set`, `set_if_changed`, `try_update`, and `update`; inspection/lifetime methods are `track`, `has_subscribers`, `subscriber_count`, `is_inline`, `id`, and `dispose`. `try_update` returns `None` after disposal or re-entrant borrow failure; `update` maps that to `false`. Displaced values from `set`/`set_if_changed` are dropped after the runtime borrow is released.
- `Memo<T>` is a lazy `Copy` handle. `new`, `get`, `try_get`, `with_ref`, `try_with_ref`, and `dispose` require `T: Clone + PartialEq + 'static`; `get` additionally requires `T: Default`. Equality short-circuits downstream notification.
- `Effect::{new, id, dependency_count, dependency_edge_snapshot, dispose}`; `Effect::new` runs the callback immediately and then re-runs it when tracked dependencies change.
- `LocalState<T>` exposes `new`, `signal`, `get`, `get_untracked`, `try_get_untracked`, `set`, `set_if_changed`, and `watch`. `GlobalState` exposes `provide`, `use_state`, `use_or_init`, `get`, `get_untracked`, `set`, `set_if_changed`, `watch`, `provide_named`, `use_named`, and `watch_named`.
- `Scope::{run, enter, id, freeze, resume, is_frozen, dispose}` and `Selector<K>::{new, is_selected, dispose}` manage ownership and keyed selection.
- Runtime functions: `batch`, `untracked`, `on_cleanup`, `flush_effects`, `reactive_stats`, `reactive_graph_metrics`, and `reset_reactive_runtime`.
- Typed events: `CustomEvent`, `EventBus::emit`, `EventBus::on`, `emit!`, `on!`, and `#[event]`.

See [Reactivity](reactive.md).

## Dynamic OTA / Hyperlane v1

`DeliveryChannelMode::{WasmComponent, DeclarativeData}` shares signed manifests, route pins, cache, activation, and rollback. Manifest/event/protocol/host-ABI schema constants are all `1`; default tracks are `DEFAULT_TRACK_WASM_V1 = "abi-v1-wasm"` and `DEFAULT_TRACK_DATA_V1 = "abi-v1-data"`.

- Manifest/crypto: `ReleaseManifest`, `BlobArtifact`, `RouteManifest`, `ClientNegotiation`, `ReleaseActivatedEvent`, `ArtifactKind::{WasmComponent, DeclarativeSpec, AssetBundle}`, `DynamicReleaseError`, `sha256_bytes`, `sha256_hex`, `is_valid_sha256_hex`, `hmac_sha256_hex`, `constant_time_eq`, `sign_release_payload`, `verify_release_signature`, and `default_track_for`.
- Contracts: `DynamicComponentContract`, `ComponentInterfaceId`, `SlotKey`, `ProductCardContract`, `ProductCardProps`, `ProductCardEvent`, `DynamicBindingSource`, and `ResolvedContractBinding`.
- Engine: `UpdateClientConfig`, `DynamicReleaseRuntime`, `HttpReleaseTransport`, `ReleaseTransport`, `CandidateMailbox`, `PreparedReleaseCandidate`, `UpdateWorkerHandle`, `ReleaseGeneration`, `RoutePinHandle`, `CrossRouteAction`, `ActivationReport`, `HotUpdateProxyConfig`, `HotUpdateLiveStatus`, and `start_updates`.
- State: `BusinessStateStore`, `BusinessCommand`, `BusinessStateDelta`, `StateMigrator`, `DefaultStateMigrator`, `InteractionSafePoint`, `ComponentUiStateSnapshot`, and `NestedStateSnapshot`.
- Declarative hub: `DynamicUpdateHub`, `DynamicNodeSpec`, `DynamicComponentUpdate`, `DynamicPageUpdate`, `DynamicUpdateBundle`, `DynamicActionEvent`, `DynamicTelemetry`, and `mount_dynamic_spec`.
- WASM track: `WasmSandboxConfig`, `WasmDownloadRequest`, `WasmFetcher`, `RegistryWasmFetcher`, `HttpWasmFetcher`, `WasmDynamicManager`, `WasmParsedModule`, `WasmExecutionOutput`, `parse_wasm_binary`, and `execute_wasm_export`. The parser/interpreter is portable and is not wholesale `#[cfg(target_arch = "wasm32")]`.
- GitHub release updater: `ReleaseUpdateController::{new, set_api_base_url, set_download_dir, set_target, set_auto_install, register_http_handler, snapshot, is_busy, start_check, start_download, cancel, clear_wasm_update, install_ready_package, poll}`, `ReleaseUpdateKind::{Installer, WasmDynamic}`, `ReleaseUpdatePhase::{Idle, Checking, UpToDate, Available, Downloading, Verifying, ReadyToInstall, AppliedWasm, Installing, Failed}`, `ReleaseUpdateSnapshot`, `ReleaseInfo`, `ReleaseAsset`, `ReleaseAssetSelection`, and `ReleaseTarget`.

## Runtime services

- `UiDispatcher`, `DispatchPriority`, `DispatchBackpressurePolicy`, `DispatchError`, `UiDispatchMetrics`, and `UiDrainSummary`.
- `ErrorBoundary`, `SceneErrorBoundaryConfig`, `ErrorBoundaryRetryHandle`, `FaultRecord`, `FaultOrigin`, `ErrorBoundaryTelemetry`, `ErrorBoundaryState`, `Context::mount_error_boundary`, `run_isolated`, and `extract_panic_message`.
- `AssetManager`, `AssetHandle`, `AssetBudgetConfig`, `AssetManagerStats`, `AssetStorageKind`, `AssetLoadState`, and `AssetError`.
- Asset streaming: `AssetStreamCoordinator`, `AssetStreamBudget`, `PriorityStreamQueue`, `StreamPriority`, `StreamWorkItem`, `CancelToken`, `StreamRequestHandle`, `ProgressiveResidencyPool`, `TextureMipSpec`, `TextureResidencyTier`, `SpatialPrefetchGrid`, and `StreamingTelemetrySnapshot`.
- VFS: `EuvPakWriter`, `EuvPakArchive`, `EuvPakMapping`, `EuvPakEntryMeta`, `EuvPakEntryKind`, `Lz4StreamDecoder`, `lz4_compress_block`, `lz4_decompress_block`, `euvpak_crc32`, and `hash_euvpak_path`. `EUVPAK_MAGIC`, `EUVPAK_FORMAT_VERSION`, and `EUVPAK_ALIGNMENT_BYTES = 64` describe the format.
- Resource isolation: `ResourcePriority`, `ResourceIsolationPool`, `recommended_background_worker_count`, `apply_background_thread_qos`, `ResourceActivityFlag`, `FramePollPacer`, `BudgetedEventChannel<T>`, `ResourceDrainReceipt`, `CachedResourceSnapshot<T>`, and `ResourceJob`. These APIs are root-exported from `core/src/resource/`; see [Runtime and Layout](api-runtime-layout.md#resource-isolation) for budgets, target behavior, and a source-checked usage example.

See [Runtime and Layout](api-runtime-layout.md).

## Panic forensics

- `install_panic_forensics_hook` is idempotent, chains the previous panic hook, captures a forced backtrace and payload/site/thread data, emits the structured record, and then calls the previous hook.
- Records/context: `PanicForensicsRecord`, `PanicRuntimeContext`, and `RuntimeEventBreadcrumb`.
- Query/control: `latest_panic_forensics`, `all_panic_forensics`, `drain_panic_forensics`, `panic_forensics_count`, `is_panic_forensics_installed`, `snapshot_runtime_context`, `snapshot_runtime_breadcrumbs`, `reset_runtime_breadcrumbs`, `set_terminal_panic_restore_enabled`, and `is_terminal_panic_restore_enabled`.
- `update_runtime_context(active_route, viewport_scale, theme, active_overlays_csv, frame_seq, is_idle)` and `record_runtime_breadcrumb(kind, detail)` remain callable but are no-ops when neither `debug_assertions` nor the `devtools` feature is enabled. The hook itself remains installed in release builds; this is a feature/cfg behavior, not a measured zero-overhead guarantee.

## Rendering

- Core types: `Renderer`, `FrameRenderParams`, `FrameStats`, `DisplayList`, `DrawCommand`, `PaintPass`, `Framebuffer`, and `DamageRegion`.
- `RenderMode::{Auto, Software, Hardware, Hybrid}` and `RenderConfig` constructors `default`, `software`, `hardware`, `hardware_direct`, `hybrid`, `adaptive`, and `adaptive_auto_switch`; configure fields through generated `set_*` accessors (`set_present_mode`, `set_max_fps`, `set_max_frames_in_flight`, etc.; redundant `with_*` builders were removed in `0.78.8`). `PresentMode` defaults to `Immediate`.
- `GraphicsBackend` variants are `SoftwareCpu`, `Metal`, `Vulkan`, `Direct3D12`, `Direct3D11`, `OpenGlEs`, `WebGpu`, `WebGl2`, `Canvas2d`, and `Headless`; availability is target-dependent.
- GPU types include `GpuDriver`, `NativeGpuDriver`, `RecordingGpuDriver`, `HardwareRenderer`, `HybridRenderer`, `SoftwareRenderer`, `GpuBatch`, and `GpuPrimitiveKind`.
- Staging/upload types: `GpuUploadBelt`, `GpuUploadTicket`, `GpuStagedMipSlice`, `GpuTextureMipUpload`, `GpuUploadBeltTelemetry`, and `GpuUploadKind`.
- Shader precompile: `ShaderProgramId::{UiUber, BackdropBlur, Engine3dPbr, FluidOceanOptical}`, `precompile_shaders`, `precompile_shaders_async`, `ShaderCompileState`, `ShaderPrecompileReport`, and `RoutePrewarmer`.
- Adaptive rendering public API includes `RenderBackendCandidate` (`is_direct_gpu()` is `true` only for `GpuDirect`), `AdaptiveSwitchMode`, `AdaptiveRenderRouter`, `AdaptiveExecutionRouter`, `FrameBudgetStabilizer`, telemetry, handoff, and equivalence-contract types.

See [Rendering](render.md) and [GPU](api-render-gpu.md).

## Font, media, and system

- Font: `GlyphAtlas`, `GlyphKey::new(codepoint, size_tenths, bold)`, `RasterizedGlyph`, `SdfGlyphField`, `PackedGlyphAtlas`, `NativeSystemFont`, `SystemFontProvider`, `TextMeasurer`, `TextLayoutResult`, `measure_char_advance`, and `rasterize_glyph`.
- Color emoji and host bridges: `ExternalClusterRasterizerFn`, `register_external_cluster_rasterizer`, `register_external_glyph_rasterizer`, `scale_rgba_bitmap_bilinear`, and `decode_and_scale_freetype_color_strike`. The cluster hook accepts `Option<ExternalClusterRasterizerFn>` so `None` clears it; the glyph hook accepts a plain function pointer. See [Fonts](api-fonts.md#color-emoji-and-external-rasterizers).
- Native/deterministic metric control: `set_native_text_metrics_enabled`, `set_native_text_metrics_scale`, `native_text_metrics_enabled`, `native_text_metrics_scale`, `with_native_text_metrics`, `measure_effective_char_advance`, `measure_effective_grapheme_advance`, and `measure_effective_glyph_advance_phys`.
- Glyph metrics: `RasterizedGlyph::advance_px`, `set_subpixel_metrics(&mut self, advance_px: f32, bearing_x: i16) -> &mut Self`, and generated `get_bearing_x` / `set_bearing_x` / `get_advance_q4` / `set_advance_q4` / `set_baseline_y`. These APIs are available on all targets; OS font engines are target-gated internally and deterministic fallback remains available.
- Media: `DecodedRgbaImage`, `DecodedHdrImage`, PNG/JPEG/HDR/OpenEXR helpers, `GifDecoder`, `GifStreamPlayer`, `GifEncoder`, `VideoPlaybackPipeline`, `Mp4Demuxer`, `SoftwareVideoDecoder`, `HardwareZeroCopyDecoder`, `MediaSource`, `MediaMetadata`, `ImageAsset`, `GifAnimation`, `LivePhotoAsset`, `VideoTrack`, `AudioTrack`, `PdfDocument`, `HtmlDocument`, `SvgDocument`, and `MediaCodecRegistry`.
- System & bridges: `A11yTree`, `A11yProps`, `PlatformServiceHub`, `SystemPermission`, `PermissionManager`, `ProtocolRegistry`, `DeepLinkEvent`, `SystemEvent`, `SystemEventSubscription`, `TextEditHistory`, `TextSelection`, `ImePreeditState`, `HttpFetchClient` / `HttpFetchRequest` / `HttpFetchResponse` (`core/src/system/http_fetch/`), `WebDeferredEventQueue` / `WebDeferredEvent` / `WebFrameErrorTracker` / `WebSpeechBridge` (`core/src/platform/web_runtime/`), and `PlatformAudioBridge` / `AudioCaptureError` (`core/src/platform/audio/`).
- Portable text-input helper: `decode_utf16_wm_char(&mut Option<u16>, u16) -> Option<char>` in `core/src/platform/backend/fn.rs` combines Win32 `WM_CHAR` surrogate pairs and filters control codes; Windows uses it for supplementary-plane emoji.
- Clipboard services: `write_system_clipboard`, `read_system_clipboard`, `cache_clipboard_text`, `request_system_clipboard`, and `ClipboardReadCallback = Rc<dyn Fn(Option<String>)>`. Native reads invoke the callback immediately; Web uses `navigator.clipboard.readText()` with the process-local cache as fallback.

See [Media and System](api-media-system.md), [Fonts](api-fonts.md), and [Platforms](platform.md).

## Game and 3D

The private `game` source group globally re-exports public items from `algorithms`, `audio`, `audio_output`, `camera`, `clock`, `deferred`, `ecs`, `engine3d`, `fluid`, `fluid_kit`, `input`, `pacing`, `particles`, `physics`, `snapshot`, `surface`, `tilemap`, and `viewport`.

`engine3d` globally re-exports public items from `animation`, `asset`, `blend`, `bvh`, `city_eco`, `environment`, `gltf`, `jianlai`, `light_rig`, `lighting`, `lumen`, `material`, `math`, `mesh`, `modeling`, `niagara`, `occlusion`, `physics`, `quality`, `raytrace`, `renderer`, `rhi`, `scene_graph`, `texture`, `tsr`, `vehicles`, and `world`.

`World3D` exposes nine explicit copy-on-write accessors for its shared mesh library and static/dynamic BVHs: `get_mesh_library`, `get_mut_mesh_library`, `set_mesh_library`, `get_bvh`, `get_mut_bvh`, `set_bvh`, `get_dynamic_bvh`, `get_mut_dynamic_bvh`, and `set_dynamic_bvh`.

See [Game and 3D](api-game3d.md) for constructors and representative workflows. Simulation, rendering, assets, and UI viewports remain distinct: use root-exported `game`/`engine3d` items for simulation and `euv_ui` for components.

## Parallel runtime

`parallel` globally re-exports `AlignedAtomicUsize`, `EngineWorkerPool`, `EnginePoolState`, `global_engine_worker_pool`, `try_get_ready_engine_worker_pool`, `engine_worker_pool_state`, `is_engine_worker_pool_ready`, `engine_worker_active_spin_limit`, `set_engine_worker_spin_active`, and `warm_engine_worker_pool_async`. Worker execution and spin/wakeup behavior are platform- and target-dependent.

## Retention and synchronous boundaries

`AppConfig::default().retain_data_on_uninstall(false)` opts out of the default retention request. Web persistent storage and iOS Keychain recovery depend on platform policies. Neither restoration nor erasure is guaranteed. `PlatformStorageHandle::from_shared_map` accepts `Arc<tokio::sync::RwLock<HashMap<String, String>>>`.

```text
pub fn safe_rwlock_read<T>(lock: &RwLock<T>) -> Option<RwLockReadGuard<'_, T>>
pub fn safe_rwlock_write<T>(lock: &RwLock<T>) -> Option<RwLockWriteGuard<'_, T>>
pub fn try_safe_rwlock_read<T>(lock: &RwLock<T>) -> Option<RwLockReadGuard<'_, T>>
pub fn try_safe_rwlock_write<T>(lock: &RwLock<T>) -> Option<RwLockWriteGuard<'_, T>>
pub fn safe_clamp_f32(value: f32, bound_a: f32, bound_b: f32) -> f32
pub fn safe_clamp_f64(value: f64, bound_a: f64, bound_b: f64) -> f64
pub fn safe_utf8_prefix(text: &str, max_bytes: usize) -> &str
```

These helpers are re-exported by `euv`. Use `try_safe_rwlock_read` and `try_safe_rwlock_write` for one nonblocking attempt on a Tokio `RwLock`. The `safe_rwlock_read` and `safe_rwlock_write` variants can block on native threads, retry a bounded number of times on current-thread runtimes and try once on WASM. Handle `None`; drop guards before callbacks. The clamp functions sort bounds, use the valid bound when only one is NaN, and fall back to zero if both are NaN. A NaN input yields the lower bound. `safe_utf8_prefix` stops at a character boundary within the byte budget.

```rust
use euv::{safe_clamp_f32, safe_utf8_prefix};

fn main() {
    assert_eq!(safe_clamp_f32(12.0, 10.0, 0.0), 10.0);
    assert_eq!(safe_utf8_prefix("Aé", 2), "A");
}
```

`core`, `automation`, and `showcase` inherit the workspace `tokio` dependency with `sync` and no default features. Non-WASM builds of those crates also enable `rt` and `rt-multi-thread`. The CLI requests these runtime features directly.
