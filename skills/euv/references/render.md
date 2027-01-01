# Rendering: modes, backends and parity

Source baseline: `euv` `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0` (`RenderConfig` `set_*` setters synced to `0.79.0`; rendering guide originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).

Public items from `core/src/render/` are root-re-exported by `euv-core` and then
by the `euv` facade. Names/signatures were checked against source. Examples are
illustrative and were not compiled as standalone crates. Runtime behavior, GPU
execution, and cross-device parity require target/device verification.

## `Renderer` and `RenderMode`

`Renderer` is a single-active-backend facade. It instantiates one resolved
backend for the selected mode, retains a reusable `DisplayList`, and allocates a
software fallback only when fallback/reference readback needs it. It does not
eagerly own one software, one hardware, and one hybrid pipeline simultaneously.

| `RenderMode` | Pipeline |
|---|---|
| `Auto` (default) | hardware GPU when available, falling back through `Hybrid` to `Software` |
| `Software` | analytical SDF tile rasterizer, dirty-rect damage tracking, deterministic frame hashing (headless pixels or display-list commands), zero GPU |
| `Hardware` | instanced quad/SDF/glyph batching emitting WGSL, MSL, GLSL or HLSL |
| `Hybrid` | CPU vector rasterization composited by GPU textured quads |

Switch at runtime with `App::set_render_mode(mode)` or by queueing
`WindowCommand::SetRenderMode(window_id, mode)`.

`Renderer::{new,with_display_hz,active_backend_ref,software,hardware,hybrid,has_fallback_software,allocated_cpu_framebuffer_bytes,get_mut_software,set_timing_telemetry_enabled,set_high_frequency_active,set_direct_gpu_present,set_display_refresh_rate_hz,adaptive_router_snapshot,adaptive_switch_mode,set_adaptive_switch_mode,adaptive_frame_metrics,apply_adaptive_candidate,semantics_contract,capture_reference_framebuffer,apply_fallback_trigger,resolve_mode_and_backend,switch_mode,render_frame,render_frame_composite_aware,with_direct_gpu_submission,build_direct_gpu_submission,recover_gpu_present_fault,render_with,record_skipped_frame,paint_fragment_cache_stats,framebuffer}`.

## `RenderConfig`

Constructors: `default`, `software`, `hardware`, `hardware_direct`, `hybrid`,
`adaptive`, and `adaptive_auto_switch`.

Accessors/setters: `max_fps_limit`, `preferred_backend_value`,
`present_outcome`, `record_present_outcome`, and generated `set_*` setters
(`set_present_mode`, `set_max_fps`, `set_max_frames_in_flight`, etc.; redundant
`with_*` builders were removed in `0.78.8`).

Configuration includes `hdr`, direct-GPU presentation, bounded in-flight frames,
adaptive switch policy, and present/AA/color-space policies. Fields are
crate-private; use generated accessors such as `get_present_mode()` /
`set_present_mode(...)`, `get_direct_gpu_present()` /
`set_direct_gpu_present(...)`, and `get_adaptive_switch_mode()` /
`set_adaptive_switch_mode(...)`:

- `PresentMode::{VSync, Immediate, Mailbox}`; default `Immediate`.
- `AntialiasingMode::{None, AnalyticalSdf, Msaa4x, Ssaa2x}`; default
  `AnalyticalSdf`.
- `ColorSpace::{Srgb, DisplayP3, Linear}`; default `Srgb`.
- `DEFAULT_TILE_SIZE = 64`, `DEFAULT_MAX_FPS = 0` (uncapped),
  `DEFAULT_MAX_FRAMES_IN_FLIGHT = 1`, `PIPELINED_MAX_FRAMES_IN_FLIGHT = 2`, and
  `MAX_ALLOWED_FRAMES_IN_FLIGHT = 3`.

`adaptive()` starts in `AdaptiveSwitchMode::RecommendOnly` shadow mode;
`adaptive_auto_switch()` enables frame-boundary auto-switching.
`RenderBackendCandidate::is_direct_gpu()` returns `true` only for `GpuDirect`.
Adaptive offscreen 3D/water resolution is floored at 75% for GPU direct and 60%
for software fallback. Metal scene passes prefer 4x MSAA when supported;
WebGL2 chooses 4x, 2x, or none from device capability and framebuffer
completeness.

## `GraphicsBackend`

`SoftwareCpu`, `Metal`, `Vulkan`, `Direct3D12`, `Direct3D11`, `OpenGlEs`,
`WebGpu`, `WebGl2`, `Canvas2d`, and `Headless`. A variant existing in the enum
does not imply that the current target/device implements that backend.

## Frame loop

`App` drives the loop; there is no hidden scheduler:

- `step_frame() -> Result<FrameStats, PlatformError>` — one UI frame.
- `step_game_frame(dt_secs: f32) -> Result<FrameStats, PlatformError>` — game
  frame with input polling, `FrameClock` advancement, and attached
  `GameEngineHost` updates.
- `run_frames(max_frames: Option<u64>) -> Result<FrameStats, PlatformError>` —
  bounded frames or until `get_running()` is false.
- `set_fps_limit(Option<u32>)` stores positive caps without an upper bound; `None` and `Some(0)` both normalize to uncapped (`None`), and `fps_limit()` reads it back. `target_hz()` clamps an explicit cap to the display refresh rate only in `PresentMode::VSync`; `Immediate`/`Mailbox` retain the explicit cap. An uncapped `None` reports the native display cadence.
- Clean scenes can skip rendering based on the last rendered revision; inspect
  `FrameStats::get_submit_outcome()` and `present_outcome()` rather than assuming
  a frame was presented.

`FrameStats` exposes generated getters `get_frame_index()`, `get_active_mode()`,
`get_active_backend()`, `get_layout_nodes()`, `get_layout_skipped()`,
`get_draw_commands()`, `get_draw_batches()`, `get_pixels_shaded()`,
`get_frame_hash()`, `get_composite_only()`, `get_gpu_direct_draw()`,
`get_cpu_rgba_upload_bytes()`, `get_submit_outcome()`, and
`get_wait_in_flight()`. `present_outcome()` / `record_present_outcome()` project
the unified `PresentOutcome` state.

## Pixel parity

`FrameStats::get_frame_hash()` is a deterministic 64-bit value whose input
depends on the active path. A headless platform or backend enables
`do_pixel_hash`, but does not make every path hash framebuffer pixels.
Software rendering and CPU fallback/readback use the FNV-1a framebuffer hash
only when `do_pixel_hash` is active; otherwise they use
`DisplayList::fast_hash()` (an FNV-1a command-stream digest). Hybrid uses its
software framebuffer hash only when `do_pixel_hash && sparse_active` (CPU
effect tiles are present); otherwise it uses `DisplayList::fast_hash()`,
including headless hybrid frames without CPU tiles. Hardware direct draw
(readback disabled) uses `HardwareRenderer::batch_hash()` even when headless
enables pixel hashing. Reused/no-damage paths can carry forward the previous
hash. For identical scene, viewport, scale, backend, and configuration,
compare hashes from:

```sh
cargo run -p euv-showcase -- --headless --software
```

The showcase also accepts `--capture-dir <dir>` for raw RGBA frames and a
manifest. Hash equality supports parity; a differing hash indicates divergence
to investigate. Do not compare a hardware direct-draw hash against a software
hash as if the paths were identical.

## Backend and low-level rendering APIs

- Software: `SoftwareRenderer`, `Framebuffer`, `PixelBand`, `DamageRegion`, SDF
  helpers, and band-worker helpers. `BAND_WORKER_SPIN_LIMIT_ACTIVE` is public
  only on non-`wasm32`.
- Hardware: `HardwareRenderer`, `GpuDriver`, `RecordingGpuDriver`, `GpuBatch`,
  `GpuQuadInstance`, `GpuPrimitiveInstance`, `GpuLayerUniform`,
  `GpuBackdropBlurPass`, and primitive packing helpers.
- Hybrid: `HybridRenderer`, `HybridCommandPartition`,
  `HybridNetGainEstimate`, and `estimate_hybrid_net_gain`.
- Display list: `DisplayList`, `DrawCommand`, `PaintPass`, and
  `PaintFragmentCache`.
- GPU resource ring: `GpuResourceRing`, `GpuStagingSlot`, `GpuScrollTileKey`,
  `GpuScrollTileEntry`, `GpuTextureUploadRect`, and `DeferredGpuReclaim`.
- Terminal rendering: `TerminalRenderer`, `TerminalCellGrid`,
  `TerminalFrameFingerprint`, `TerminalDiffStats`, and `TerminalSessionGuard`.

See [GPU API](api-render-gpu.md) for compute, render-graph, staging, adaptive,
and shader-precompilation details.

## Native text metrics and glyph parity

`PaintPass` selects native metrics for non-headless platforms and deterministic
metrics for headless rendering (`core/src/render/pipeline/impl.rs`). Use
`with_native_text_metrics(enabled, scale, body)` to scope an explicit override.
`RasterizedGlyph::advance_px()` supplies fractional physical advances, while
`get_bearing_x()` positions italic/overhanging glyphs. Hardware and software
renderers share these values for mixed CJK/Latin/symbol runs, spaces, and tabs;
`TextOverflow::Clip` emits a clip instead of shrinking glyph advances. The
focused render tests are in `core/tests/render/fn.rs`. See
[Fonts](api-fonts.md).

## GPU compute and render graph

The private `compute` and `graph` source groups under `core/src/render/`
glob-export `GpuComputeLayoutEngine`, `GpuComputeSceneInput`,
`GpuComputeDispatchResult`, `GpuLayoutMode`, and the CPU reference path
`execute_cpu_reference_compute`, plus `RenderGraph`, `RenderGraphFramePlan`,
`RenderGraphExecutionReceipt`, incremental glyph/image atlases, and dirty-span
coalescing at the crate root. These are public low-level APIs; hardware
execution and parity require the intended GPU/target.

## GPU shader precompilation

`ShaderProgramId` contains exactly four built-in programs: `UiUber`,
`BackdropBlur`, `Engine3dPbr`, and `FluidOceanOptical`.

```rust
use euv::{GraphicsBackend, precompile_shaders, precompile_shaders_async};

fn example() {
    let report = precompile_shaders(GraphicsBackend::Metal);
    precompile_shaders_async(GraphicsBackend::Metal);
    let _ = report;
}
```

`precompile_shaders` returns `ShaderPrecompileReport`;
`precompile_shaders_async` schedules work on native worker-capable targets and
uses the synchronous fallback elsewhere. Inspect `shader_precompile_status()`
and `is_shader_precompile_in_flight()` instead of assuming completion.

`ShaderCompileState` records `Pending`, `Compiling`, `CompiledHardware`,
`LoadedFromBinaryArchive`, `ValidatedFallback`, and `Failed`.
`RoutePrewarmer` uses `PrewarmWorkKind::PipelineWarmup`; process-wide PSO caches
and Apple Metal `MTLBinaryArchive` provide reuse where supported.

## Zero-hitch deferred game scenes

Wrap heavy embedded `GameScene` hosts in `DeferredGameScene<SceneType,
BundleType>` (`core/src/game/deferred/`) and manage route suspension through
`GameEngineHost`:

- `DeferredSceneConfig::new(title)` defaults to
  `entry_defer_frames = DEFAULT_DEFERRED_ENTRY_FRAMES = 1` and native background
  hydration (`background_loading = cfg!(not(target_arch = "wasm32"))`).
- `DeferredGameScene::new(config, build_bundle, install_scene)` (or
  `from_scene_builder`) defers heavy construction, optionally builds
  `BundleType: Send + 'static` through `BackgroundTask`, and commits `SceneType`
  on the UI thread.
- Hooks: `with_fast_ready_check`, `with_bg_enabled_flag`,
  `with_on_state_change`, and `with_loading_renderer`.
- `GameEngineHost::new(scene, fixed_dt).with_resume_defer_frames(1)` paired with
  `freeze()` and `resume_clean()` clears stale input edges, resets the clock,
  and defers simulation on route re-entry.

See [Game and 3D API](api-game3d.md) for the full deferred-scene and game API.

## Custom drawing

`Context::canvas(style, painter)` — or the `canvas { ... }` view element —
hands the node a closure `FnMut(Rect, &mut DisplayList) + 'static` that appends
vector commands. `SceneTree::create_canvas` and `create_canvas_with_caching` expose the
lower-level entry points. The active pipeline rasterizes the resulting display
list; backend/target availability still applies.

Relevant source tests: `core/tests/render/`, `gpu_compute_render/`,
`backdrop_blur_zorder/`, `building_aa/`, and `idle_settle/`.

## Image commands and cache telemetry

Both `DrawCommand::Image` and `DrawCommand::SharedImage` require `opacity: f32` in `0.0..=1.0`. Include opacity in cache identity. Read `IncrementalGpuGlyphAtlas::get_shelf_reset_epoch()` and `IncrementalGpuImageAtlas::{get_revision,get_shelf_reset_epoch}` before reusing cached placements; retained hardware batches now key all three values. `SoftwareRenderer::base_cache_capacity()` reports bytes; `clip_scratch_capacity()` reports retained clip stack capacity, not the live stack length.
