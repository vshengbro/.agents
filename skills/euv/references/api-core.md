# euv-core public API

Source: `core/src/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Curated public API, not an exhaustive rustdoc dump. Names/signatures were
checked in source; examples are illustrative and **not compiled** unless a
reference explicitly says otherwise. Target/cfg availability still requires
checking the intended target.

`src/lib.rs` re-exports `euv_core::*` and `euv_macros::*`; on `wasm32` it also
re-exports `console_error_panic_hook`, `js_sys`, `wasm_bindgen`,
`wasm_bindgen_futures`, and `web_sys`. `euv-core` depends on `serde`,
`serde_json`, `lombok-macros`, plus wasm dependencies on `wasm32`.
`euv-ui` is not part of this facade.

Public source groups are `app`, `dynamic`, `font`, `game`, `layout`, `media`,
`panic_forensics`, `parallel`, `platform`, `reactive`, `render`, `runtime`,
`scene`, `style`, `system`, and `window`. `build_mode` is private, but its five
`#[macro_export]` macros are available at the `euv` root.

## Application and window

- `AppConfig` / `App`: `App::{new,headless,with_platform}` return
  `Result<App, PlatformError>`; `with_platform` takes
  `Box<dyn PlatformBackend>`.
- Frame APIs: `mount`, `set_fps_limit`, `fps_limit`, `set_render_mode`,
  `queue_window_command`, `dispatch_window_event`, `step_frame`,
  `step_game_frame`, `run_frames`, `has_active_animations`, and
  `cancel_all_active_pointers`.
- Inspection: `platform_kind`, `platform_capabilities`, `raw_window_handle`,
  `a11y_tree`, `get_window_state`, `get_running`,
  `get_last_rendered_revision`, `get_scene`, `get_renderer`, `get_context`,
  and `get_input_state`.
- `App::new` and `App::headless` call `install_panic_forensics_hook()`.
- Core history: `Router::at(String)`, `path`, `push`, `back`, `forward`,
  `can_go_back`; `DEFAULT_ROUTE_PATH = "/"`. This is distinct from
  `euv_ui::EuvRouter`.
- `WindowConfig` uses Lombok-generated setters returning `&mut Self`, including
  `set_title`, `set_size`, `set_render`, and `set_fullscreen`.
  `WindowCommand` includes `SetTitle`, `SetSize`, `SetFullscreen`,
  `SetRenderMode`, `SetIme`, `RequestRedraw`, and `Close`; commands carry a
  `WindowId` and are drained by the frame loop.

See [Platforms](platform.md) and [Scene](scene.md).

## Scene, style and layout

- `SceneTree` constructors: `create_node`, `create_view`, `create_text`,
  `create_input`, `create_image`, `create_scroll_view`, `create_canvas`,
  `create_canvas_with_caching`, `create_portal`, `create_fragment`.
- Mutation: `append_child`, `replace_children`, `get_node`, `get_node_mut`,
  `set_style`, `set_text`, `set_scroll_offset`, `set_virtual_scroll`,
  `dispose_subtree`, `attach_scope`, `mark_dirty`, `collect_paint_damage`,
  `node_screen_bounds`, `start_transition`, `tick_transitions`, and
  `has_active_transitions`.
- `SceneHandle::{new_tree,with_read,with_write,bind_text,bind_style}` shares
  the tree with services; `Context` adds high-level builders, event handlers,
  `bind_children`, and `bind_children_keyed`.
- `NodeId`, `NodeKind`, `NodeTransition`, `Easing`, `PageRetention`,
  `Lifecycle`, `Component`, `ComponentProps`, `DirtyFlags`, `UiEvent`,
  `UiEventHandler`, `CanvasDrawCallback`, `DynamicSlotFallback`, and
  `InputNodeState` are public.
- `CanvasCaching::{DynamicPerFrame,RetainedStatic}` controls canvas command
  retention. `AxisAlignedBox3D` is the 3D bounds type.

See [Scene](scene.md), [Layout](layout.md), and [Macros](api-macros.md).

## Reactivity

- `Signal<T>::{new,new_detached,get,get_untracked,try_get,try_get_untracked,
  with,with_ref,try_with_ref,try_with_ref_untracked,set,set_if_changed,track,
  has_subscribers,subscriber_count,is_inline,id,dispose}`.
- `Memo<T>::{new,try_get,get,with_ref,try_with_ref,id,dispose}`;
  `Effect::{new,id,dependency_count,dependency_edge_snapshot,dispose}`.
- `LocalState<T>` and `GlobalState` expose `get`, `get_untracked`, `set`,
  `set_if_changed`, `watch`; `LocalState` also exposes `signal` and
  `try_get_untracked`. `GlobalState` also has `provide`, `use_state`,
  `use_or_init`, `provide_named`, `use_named`, and `watch_named`; their
  lifetime follows the underlying signal/scope.
- `Scope::{run,enter,id,freeze,resume,is_frozen,dispose}` and
  `Selector<K>::{new,is_selected,dispose}`.
- Runtime functions: `batch`, `untracked`, `on_cleanup`, `flush_effects`,
  `reactive_stats`, `reactive_graph_metrics`, and `reset_reactive_runtime`.
- Typed events: `CustomEvent`, `EventBus`, `emit!`, `on!`, and `#[event]`.

See [Reactivity](reactive.md).

## Dynamic OTA / Hyperlane v1

`DeliveryChannelMode::{WasmComponent,DeclarativeData}` shares signed
manifests, route pins, cache, activation and rollback. Manifest/event/protocol/
host-ABI schema constants are all `1`; default tracks are
`DEFAULT_TRACK_WASM_V1 = "abi-v1-wasm"` and
`DEFAULT_TRACK_DATA_V1 = "abi-v1-data"`.

- Manifest/crypto: `ReleaseManifest`, `BlobArtifact`, `RouteManifest`,
  `ClientNegotiation`, `ReleaseActivatedEvent`,
  `ArtifactKind::{WasmComponent,DeclarativeSpec,AssetBundle}`,
  `DynamicReleaseError`, `sha256_bytes`, `sha256_hex`,
  `is_valid_sha256_hex`, `hmac_sha256_hex`, `constant_time_eq`,
  `sign_release_payload`, `verify_release_signature`, `default_track_for`.
- Contracts: `DynamicComponentContract`, `ComponentInterfaceId`,
  `SlotKey`, `ProductCardContract`, `ProductCardProps`, `ProductCardEvent`,
  `DynamicBindingSource`, `ResolvedContractBinding`.
- Engine: `UpdateClientConfig`, `DynamicReleaseRuntime`,
  `HttpReleaseTransport`, `ReleaseTransport`, `CandidateMailbox`,
  `PreparedReleaseCandidate`, `UpdateWorkerHandle`, `ActivationReport`,
  `HotUpdateProxyConfig`, `HotUpdateLiveStatus`, `start_updates`.
- State: `BusinessStateStore`, `BusinessCommand`, `BusinessStateDelta`,
  `StateMigrator`, `DefaultStateMigrator`, `InteractionSafePoint`.
- Declarative hub: `DynamicUpdateHub`, `DynamicNodeSpec`,
  `DynamicComponentUpdate`, `DynamicPageUpdate`, `DynamicUpdateBundle`,
  `DynamicActionEvent`, `DynamicTelemetry`, `mount_dynamic_spec`.
- WASM track: `WasmSandboxConfig`, `WasmDownloadRequest`, `WasmFetcher`,
  `RegistryWasmFetcher`, `HttpWasmFetcher`, `WasmDynamicManager`,
  `WasmParsedModule`, `WasmExecutionOutput`, `parse_wasm_binary`,
  `execute_wasm_export`. Despite the module name, this parser/interpreter is
  portable, not wholesale `#[cfg(target_arch = "wasm32")]`.

The CLI exposes 14 `euv update` subcommands; see [CLI](api-cli.md).

## Runtime services

- `UiDispatcher`, `DispatchPriority`, `DispatchBackpressurePolicy`,
  `DispatchError`, `UiDispatchMetrics`, `UiDrainSummary`.
- `ErrorBoundary`, `FaultRecord`, `FaultOrigin`, `ErrorBoundaryTelemetry`,
  `ErrorBoundaryState`, `run_isolated`, `extract_panic_message`.
- `AssetManager`, `AssetHandle`, `AssetBudgetConfig`, `AssetManagerStats`,
  `AssetStorageKind`, `AssetLoadState`, `AssetError`.
- Asset streaming: `AssetStreamCoordinator`, `AssetStreamBudget`,
  `PriorityStreamQueue`, `StreamWorkItem`, `CancelToken`,
  `StreamRequestHandle`, `ProgressiveResidencyPool`, `TextureMipSpec`,
  `TextureResidencyTier`, `SpatialPrefetchGrid`, `StreamingTelemetrySnapshot`.
- VFS: `EuvPakWriter`, `EuvPakArchive`, `EuvPakMapping`, `EuvPakEntryMeta`,
  `EuvPakEntryKind`, `Lz4StreamDecoder`, `lz4_compress_block`,
  `lz4_decompress_block`, `euvpak_crc32`, `hash_euvpak_path`.
  `EUVPAK_MAGIC`, `EUVPAK_FORMAT_VERSION`, and
  `EUVPAK_ALIGNMENT_BYTES = 64` describe the format.

See [Runtime and Layout](api-runtime-layout.md).

## Panic forensics and build-mode macros

- `install_panic_forensics_hook` is idempotent and chains the previous panic
  hook. It captures forced backtraces, payload, `file:line:col`, thread name,
  runtime context and breadcrumbs, then calls the previous hook.
- Records/context: `PanicForensicsRecord`, `PanicRuntimeContext`,
  `RuntimeEventBreadcrumb`; query with `latest_panic_forensics`,
  `all_panic_forensics`, `drain_panic_forensics`, `panic_forensics_count`, and
  `is_panic_forensics_installed`.
- `update_runtime_context(active_route, viewport_scale, theme,
  active_overlays_csv, frame_seq, is_idle)` and
  `record_runtime_breadcrumb(kind, detail)` are no-ops without `devtools`.
- Exported macros: `euv_devtools_only!`, `euv_devtools_only_items!`,
  `euv_prod_only!`, `euv_prod_only_items!`, and `euv_devtools_or_prod!`.
  They test the `devtools` Cargo feature, not `debug_assertions`.

## Rendering

- `Renderer`, `FrameRenderParams`, `FrameStats`, `DisplayList`,
  `DrawCommand`, `PaintPass`, `Framebuffer`, `DamageRegion`.
- `RenderMode::{Auto,Software,Hardware,Hybrid}` and `RenderConfig`
  constructors `software`, `software_reference`, `hardware`,
  `hardware_direct`, `hybrid`, `adaptive`, `adaptive_auto_switch`.
- `GraphicsBackend` includes CPU, Metal, Vulkan, D3D, GLES, WebGPU, WebGL2,
  Canvas2D and headless variants; availability is target-dependent.
- `GpuDriver`, `HardwareRenderer`, `HybridRenderer`, `SoftwareRenderer`,
  `GpuBatch`, `GpuPrimitiveKind`, and public shader constants.
- `GpuUploadBelt`, `GpuUploadTicket`, `GpuStagedMipSlice`,
  `GpuTextureMipUpload`, `GpuUploadBeltTelemetry`, `GpuUploadKind`.
- Shader precompile: `ShaderProgramId::{UiUber,BackdropBlur,Engine3dPbr,
  FluidOceanOptical}`, `precompile_shaders`, `precompile_shaders_async`,
  `ShaderCompileState`, `ShaderPrecompileReport`, `RoutePrewarmer`.

See [Rendering](render.md) and [GPU](api-render-gpu.md).

## Font, media and system

- Font: `GlyphAtlas`, `GlyphKey::new(codepoint, size_tenths, bold)`,
  `RasterizedGlyph`, `SdfGlyphField`, `PackedGlyphAtlas`,
  `NativeSystemFont`, `SystemFontProvider`, `TextMeasurer`,
  `TextLayoutResult`, `measure_char_advance`, `rasterize_glyph`.
- Media: `DecodedRgbaImage`, `DecodedHdrImage`, PNG/JPEG/HDR/OpenEXR helpers,
  `GifDecoder`, `GifStreamPlayer`, `GifEncoder`, `VideoPlaybackPipeline`,
  `Mp4Demuxer`, `SoftwareVideoDecoder`, `HardwareZeroCopyDecoder`,
  `MediaSource`, `MediaMetadata`, `ImageAsset`, `GifAnimation`,
  `LivePhotoAsset`, `VideoTrack`, `AudioTrack`, `PdfDocument`,
  `HtmlDocument`, `SvgDocument`, `MediaCodecRegistry`.
- System: `A11yTree`, `A11yProps`, `PlatformServiceHub`, `SystemPermission`,
  `PermissionManager`, `ProtocolRegistry`, `DeepLinkEvent`,
  `SystemEvent`, `SystemEventSubscription`, `TextEditHistory`,
  `TextSelection`, `ImePreeditState`.

See [Media and System](api-media-system.md) and [Platforms](platform.md).

## Game and 3D

The game surface now includes `algorithms`, `fluid_kit`, and the expanded
`engine3d` modules `city_eco`, `jianlai`, `light_rig`, `modeling`, `raytrace`,
and `vehicles`. These are root-exported through `game::*`. `World3D` exposes
nine explicit copy-on-write accessors for its shared mesh library and static
and dynamic BVHs; use them instead of field access.

See [Game and 3D](api-game3d.md) for the current module map, accessor
signatures, and representative constructors. Rendering, physics, assets and
UI viewports remain distinct: use `game`/`engine3d` for simulation and
`euv_ui` for components.
