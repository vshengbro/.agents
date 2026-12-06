# Rendering: modes, backends and parity

Source: `core/src/render/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Verification: names/signatures checked against this source tree; code examples are illustrative and not compiled as standalone crates. Runtime behavior requires target/device verification.


`Renderer` owns one software, one hardware and one hybrid pipeline plus a
reusable `DisplayList`, and resolves `RenderMode::Auto` to a concrete
`GraphicsBackend` at startup.

## `RenderMode`

| mode | pipeline |
|---|---|
| `Auto` (default) | hardware GPU when available, falling back through `Hybrid` to `Software` |
| `Software` | analytical SDF tile rasterizer, dirty-rect damage tracking, deterministic pixel hashing, zero GPU |
| `Hardware` | instanced quad/SDF/glyph batching emitting WGSL, MSL, GLSL or HLSL |
| `Hybrid` | CPU vector rasterization composited by GPU textured quads |

Switch at runtime with `app.set_render_mode(mode)` or by queueing
`WindowCommand::SetRenderMode`.

`RenderConfig` has `software()`, `software_reference()`, `hardware()`,
`hardware_direct()`, `hybrid()`, `adaptive()`, `adaptive_auto_switch()`, and
`default()` constructors. It carries `hdr`, direct-GPU presentation, bounded
in-flight frames, adaptive switch policy, and the present / AA / color-space
policies (`PresentMode::{VSync, Immediate, Mailbox}`,
`AntialiasingMode::{None, AnalyticalSdf, Msaa4x, Ssaa2x}`,
`ColorSpace::{Srgb, DisplayP3, Linear}`). `DEFAULT_MAX_FPS` is `0`
(uncapped); use `with_max_fps` / `max_fps_limit` for an explicit cap.

## `GraphicsBackend`

`SoftwareCpu`, `Metal`, `Vulkan`, `Direct3D12`, `Direct3D11`, `OpenGlEs`,
`WebGpu`, `WebGl2`, `Canvas2d`, `Headless`.

## Frame loop

`App` drives the loop; there is no hidden scheduler:

- `step_frame() -> Result<FrameStats, PlatformError>` — one UI frame.
- `step_game_frame(dt_secs)` — fixed-timestep game frame (polls `InputState`,
  advances `FrameClock`, forwards OS input to attached `GameEngineHost`s).
- `run_frames(Some(n))` — n frames then stop; `run_frames(None)` runs until
  `get_running()` is false.
- `set_fps_limit(Option<u32>)` / `fps_limit()` — cap the loop; skip rendering
  entirely when the scene revision is unchanged (`last_rendered_revision`).

`FrameStats` reports `frame_index`, `active_mode`, `active_backend`,
`layout_nodes`, `layout_skipped`, `draw_commands`, `draw_batches`,
`pixels_shaded`, `frame_hash` (64-bit FNV-1a over the framebuffer when
software/readback is active), `composite_only`, `gpu_direct_draw`,
`cpu_rgba_upload_bytes`, `submit_outcome`, and `wait_in_flight`.

## Pixel parity

`frame_hash` is a deterministic 64-bit FNV-1a value intended for parity
comparisons when software/readback is active. For identical scene, viewport,
scale, backend, and configuration, compare hashes from
`cargo run -p euv-example -- --headless --software` across runs/platforms
instead of eyeballing screenshots. Hash equality supports parity; a differing
hash indicates output divergence to investigate. The showcase can also dump raw
RGBA frames plus a manifest (`--capture-dir <dir>`).


## GPU compute and render graph

`render::compute` exposes `GpuComputeLayoutEngine`, `GpuComputeSceneInput`,
`GpuComputeDispatchResult`, `GpuLayoutMode`, and the CPU reference path
`execute_cpu_reference_compute`. `render::graph` exposes `RenderGraph`,
`RenderGraphFramePlan`, `RenderGraphExecutionReceipt`, incremental glyph/
image atlases, and dirty-span coalescing. These are public low-level APIs;
hardware execution and parity require the intended GPU/target. See
[GPU API](api-render-gpu.md).

## GPU shader precompilation

`ShaderProgramId` contains exactly four built-in programs: `UiUber`,
`BackdropBlur`, `Engine3dPbr`, and `FluidOceanOptical`.

```rust
let report: ShaderPrecompileReport = precompile_shaders(GraphicsBackend::Metal);
precompile_shaders_async(GraphicsBackend::Metal);
```

The synchronous call returns a report; the asynchronous call schedules work.
`ShaderCompileState` records `Pending`, `Compiling`, `CompiledHardware`,
`LoadedFromBinaryArchive`, `ValidatedFallback`, and failure states.
`RoutePrewarmer` uses `PrewarmWorkKind::PipelineWarmup`; process-wide PSO caches
and Apple Metal `MTLBinaryArchive` provide reuse. Physical GPU execution
requires target/device verification.

## Zero-hitch deferred game scenes

Never allocate heavy meshes, BVHs, fluid grids, or textures synchronously inside a route mount function or on Frame 0 of entering a game page. Wrap every page-embedded `GameScene` in the standardized `DeferredGameScene<SceneType, BundleType>` (`core/src/game/deferred/`) and manage route suspension via `GameEngineHost`:

- `DeferredSceneConfig::new(title)` — defaults to `entry_defer_frames = DEFAULT_DEFERRED_ENTRY_FRAMES` (`1`) and native background hydration (`background_loading = cfg!(not(target_arch = "wasm32"))`).
- `DeferredGameScene::new(config, build_bundle, install_scene)` (or `from_scene_builder`) — performs zero boot allocation, paints the Frame-0 placeholder without blocking route transitions, optionally builds `BundleType: Send + 'static` via `BackgroundTask` off the UI thread, and commits `SceneType` in O(1) on the UI thread.
- Optional hooks: `.with_fast_ready_check(probe)` (skips worker spawn when a global template cache is warm while still honoring Frame-0 deferral), `.with_bg_enabled_flag(flag)`, `.with_on_state_change(cb)`, and `.with_loading_renderer(render_fn)`.
- `GameEngineHost::new(scene, fixed_dt).with_resume_defer_frames(DEFAULT_DEFERRED_RESUME_FRAMES)` paired with `host.freeze()` (in `on_freeze`/`on_destroy`/background) and `host.resume_clean()` (in `on_mount`/`on_activate`/`on_resume`/foreground) clears stale input edges, resets `FrameClock`, and defers 1 simulation tick on route re-entry so cached viewports blit hitch-free.

## Custom drawing

`canvas { painter: |bounds: Rect, dl: &mut DisplayList| { … } }` — or
`ctx.canvas(style, painter)` — hands the node a closure that appends
vector commands to a `DisplayList`; the node is rasterized by whichever
pipeline is active. The same painter can target Metal, D3D12, Vulkan, GLES,
WebGPU, WebGL2, and Canvas2D subject to backend/target availability.
