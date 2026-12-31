# Rendering, adaptive GPU, compute and render graph

Source baseline: `euv` `313a8420fd492b6f8ded6ea708192f53ad5b3fd9` / `0.78.8` (`RenderConfig` / `RasterizedGlyph` `set_*` consolidations synced to `0.78.8`; GPU catalog originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).

Public items from `core/src/render/` are root-re-exported by `euv-core` and the
`euv` facade. Names/signatures were checked against source; examples are
illustrative and were not compiled as standalone crates. Physical GPU execution
and cross-device parity were not verified.

## Render configuration

`RenderConfig::{default,software,hardware,hardware_direct,hybrid,adaptive,adaptive_auto_switch,max_fps_limit,preferred_backend_value,present_outcome,record_present_outcome}` plus generated `set_*` setters (`set_present_mode`, `set_max_fps`, `set_max_frames_in_flight`, etc.; redundant `with_*` builders were removed in `0.78.8`).

`PresentMode` defaults to `Immediate`. Use generated accessors such as
`get_present_mode()` / `set_present_mode(...)`, `get_direct_gpu_present()` /
`set_direct_gpu_present(...)`, and `get_adaptive_switch_mode()` /
`set_adaptive_switch_mode(...)`.

`DEFAULT_MAX_FPS = 0` means uncapped. `DEFAULT_MAX_FRAMES_IN_FLIGHT = 1`,
`PIPELINED_MAX_FRAMES_IN_FLIGHT = 2`, and `MAX_ALLOWED_FRAMES_IN_FLIGHT = 3`.

`FrameStats` additionally exposes `get_composite_only()`,
`get_gpu_direct_draw()`, `get_cpu_rgba_upload_bytes()`, `get_submit_outcome()`,
and `get_wait_in_flight()`; use `present_outcome()` / `record_present_outcome()`
to project submission state. Related outcome types are `FrameSubmitOutcome`
and `PresentOutcome`.

## Adaptive rendering

Public types include:

- Routing/configuration: `AdaptiveRenderRouter`, `AdaptiveRouterConfig`,
  `AdaptiveRouterSnapshot`, `AdaptiveDecision`, `AdaptiveDecisionKind`,
  `RenderBackendCandidate`, `AdaptiveSwitchMode`, `HostCapabilityProfile`,
  `CandidateCapabilities`, `VisualEquivalenceContract`,
  `VisualEquivalenceFailure`, and `SceneProfile`.
- Handoff: `HandoffCoordinator`, `HandoffFrameDescriptor`, `HandoffBudgetConfig`,
  `HandoffStage`, and `HandoffAbortReason`.
- Evidence/cache: `WinnerCache`, `WinnerCacheKey`, `WinnerCacheEntry`,
  `TelemetrySample`, `BoundedTelemetryQueue`, `AggregatedTelemetryWindow`,
  `CandidateScore`, and `RuntimeStateSnapshot`.
- Execution/frame budget: `AdaptiveExecutionRouter`, `ExecutionLane`,
  `ExecutionWorkloadFeatures`, `ExecutionCostModel`, `ExecutionCostEstimate`,
  `ExecutionRouterDecision`, and `FrameBudgetStabilizer`.
- Fault/probe: `FaultEventKind` and `ProbeTriggerReason`.

`RenderConfig::adaptive()` starts in `RecommendOnly` shadow mode;
`adaptive_auto_switch()` enables frame-boundary auto-switching. Hardware
failover and visual equivalence require target/device verification.
`RenderBackendCandidate::is_direct_gpu()` returns `true` only for `GpuDirect`.
Adaptive offscreen 3D/water resolution is floored at
`FRAME_BUDGET_MIN_SCALE_GPU = 0.75` for GPU direct and
`FRAME_BUDGET_MIN_SCALE_SOFTWARE = 0.60` for CPU software fallback. Metal scene
passes prefer 4x MSAA when the device supports it; WebGL2 selects 4x, 2x, or no
MSAA from `MAX_SAMPLES` and framebuffer completeness. Evidence:
`core/src/render/adaptive/const.rs`, `core/src/render/gpu/fn.rs`, and
`core/src/platform/web/fn.rs`.

## GPU compute layout (`core/src/render/compute/`)

- `GpuComputeLayoutEngine::{probe,cpu_reference_only,is_hardware_compute_ready,dispatch,dispatch_steady_indirect,begin_steady_indirect_async,finish_steady_indirect_async}`.
- Records/enums: `GpuComputeSceneInput`, `GpuComputeDispatchResult`,
  `GpuDrawIndirectArgs`, `GpuLevelUniform`, `GpuLayoutMode`, `GpuJustifyMode`,
  `GpuAlignMode`, and `GpuComputeBackendKind`.
- CPU reference/telemetry: `execute_cpu_reference_compute`,
  `max_layout_output_error_px`, `last_gpu_compute_ns`, `last_gpu_render_ns`,
  `submitted_gpu_fence`, and `completed_gpu_fence`.
- ABI/shader constants include `GPU_DRAW_INDIRECT_ARGS_BYTES`,
  `GPU_LEVEL_UNIFORM_BYTES`, `GPU_COMPUTE_WORKGROUP_SIZE`,
  `GPU_LAYOUT_NO_PARENT`, `GPU_HIT_TEST_MISS`, `GPU_LAYOUT_MODE_MASK`,
  `GPU_LAYOUT_JUSTIFY_SHIFT`, `GPU_LAYOUT_ALIGN_SHIFT`, `GPU_LAYOUT_FLAG_*`,
  `GPU_INDIRECT_QUAD_VERTEX_COUNT`, `MSL_COMPUTE_LAYOUT_SHADER`,
  `WGSL_COMPUTE_LAYOUT_SHADER`, and `GLSL_ES31_COMPUTE_LAYOUT_SHADER`.

Example (not compiled):

```rust
use euv::{
    GpuComputeLayoutEngine, GpuComputeSceneInput, execute_cpu_reference_compute,
};

fn example() {
    let engine = GpuComputeLayoutEngine::cpu_reference_only();
    let gpu_scene = GpuComputeSceneInput::default();
    let result = execute_cpu_reference_compute(&gpu_scene);
    let _ = (engine, result);
}
```

`probe()` currently reports hardware readiness only for the Metal hardware
backend. `dispatch(scene, render_offscreen)` uses the CPU reference path when
hardware is unavailable. `dispatch_steady_indirect` and
`begin_steady_indirect_async` also take `upload_buffers: bool`; the async begin
method returns `Option<(usize, usize, usize)>` and
`finish_steady_indirect_async` consumes that tuple. CPU reference output must
be compared with `max_layout_output_error_px`, not by assuming bit-identical
GPU layout.

## Render graph (`core/src/render/graph/`)

- Planning/execution: `RenderGraph::{new,with_external_texture,plan_frame,execute_frame}`,
  `RenderGraphFramePlan`, `RenderGraphExecutionReceipt`,
  `RenderGraphFrameTarget`, `RenderGraphPlanCounts`, and
  `RenderGraphPassKind`.
- Pass order: `ComputeLayout`, `BlitAndAtlasUpload`,
  `OffscreenExternalTarget`, `DualKawaseBackdropBlur`, and
  `UberUiDirectAndIndirect`.
- Incremental atlases: `IncrementalGpuGlyphAtlas`, `GpuGlyphPlacement`,
  `IncrementalGpuImageAtlas`, and `GpuImagePlacement`. Use their
  `insert_or_get`, sync, dirty-rect, and flush methods rather than replacing the
  atlas each frame. The image atlas widens up to `4096` before resetting
  shelves; retained hardware batch identity includes both image-atlas revision
  and shelf-reset epoch.
- Dirty uploads: `coalesce_dirty_buffer_spans`.
- Defaults: `RENDER_GRAPH_DEFAULT_MAX_IN_FLIGHT = 2`,
  `RENDER_GRAPH_DIRTY_SPAN_GAP_BYTES = 256`, glyph/image atlases start at
  `1024 x 512`, grow to at most `4096` per dimension, use `1` texel padding, and
  `RENDER_GRAPH_MAX_BLUR_PASSES = 16`.

## GPU upload staging (`core/src/render/staging/`)

`GpuUploadBelt`, `GpuUploadTicket`, `GpuStagingRingSlot`, `GpuStagedMipSlice`,
`GpuUploadBeltTelemetry`, `GpuUploadKind`, and `GpuTextureMipUpload` provide
bounded upload scheduling.

`GpuUploadBelt::{with_caps,active_ring_slot,signal_gpu_fence,begin_frame,can_allocate_in_active_ring,enqueue,enqueue_mip_upload,try_consume_budget,remaining_bytes,remaining_time_us,drain_within_budget_timed,drain_within_budget,drain_mip_uploads_into,telemetry_snapshot}`.

Constants: `GPU_UPLOAD_BELT_MAX_BYTES_PER_FRAME = 4 MiB`,
`GPU_UPLOAD_BELT_MAX_TIME_US_PER_FRAME = 1_500`,
`GPU_UPLOAD_BELT_RING_SLOTS = 3`, and
`GPU_UPLOAD_BELT_RING_SLOT_BYTES = 4 MiB`.

## GPU driver, mobile presentation and fallback

- Driver/surface types: `NativeGpuDriver`, `NativeGpuRingSlot`,
  `GpuAdapterInfo`, `PixelDirtyRect`, `AdaptiveUploadPlan`,
  `DirectGpuBatchRange`, `DirectGpuAtlasUpload`, `DirectGpuFrameBatch`, and
  `Gles3InstanceAttribSpec`.
- Public functions: `probe_native_gpu`, `submit_native_gpu_batches`,
  `release_native_gpu_handles`, `native_gpu_last_presented_ns`,
  `native_gpu_last_exec_ns`, `metal_binary_archive_allowed`,
  `gles3_scissor_from_top_down`, `select_adaptive_upload_plan`,
  `damage_region_to_pixel_dirty_rects`,
  `build_direct_gpu_frame_batch_from_batches`, and
  `compile_display_list_direct_gpu_batch`.
- Mobile types: `MobilePresentPath`, `MobileUploadStrategy`,
  `MobilePresentTimingSource`, `MobileSurfaceFault`, `MobileFailoverAction`,
  `MobilePresentTelemetry`, and `MobileFailoverController`.
- Fallback types: `FallbackPolicyEngine`, `FallbackPolicyConfig`,
  `FallbackTrigger`, `FallbackCpuReason`, `FallbackLadderStep`,
  `FallbackAction`, `RenderResourceKind`, `RenderResourceHandle`,
  `RenderSemanticsContract`, and `SurfacePresentState`.
- Observability: `AdaptiveFrameMetrics`, `ObservableMetric`,
  `PresentTimingSource`, `UploadStrategy`, `SurfacePresentOutcome`, and the
  `UNOBSERVABLE_*` reason constants. Target-specific `apply_*_telemetry`
  helpers are cfg-gated.

`submit_native_gpu_batches` has a real Metal submission path on Apple targets;
other targets retain the public function but do not provide equivalent physical
GPU execution. Treat zero timestamps and `Unobservable` timing as missing
measurements, not successful zero-cost frames. Direct-GPU frame-image packing
tries slot caps `2044`, `1020`, `508`, and `252` within the byte/dimension
budget, downscaling oversized crops with bilinear filtering instead of dropping
visible images.

## Shader precompilation

`ShaderProgramId` has exactly four built-ins: `UiUber`, `BackdropBlur`,
`Engine3dPbr`, and `FluidOceanOptical`.

- `precompile_shaders(backend) -> ShaderPrecompileReport`.
- `precompile_shaders_async(backend)`.
- `shader_precompile_status() -> Option<ShaderPrecompileReport>`.
- `is_shader_precompile_in_flight() -> bool`.
- Report/cache types: `ShaderPrecompileReport` and `ShaderProgramCacheEntry`.

`ShaderCompileState` distinguishes `Pending`, `Compiling`,
`CompiledHardware`, `LoadedFromBinaryArchive`, `ValidatedFallback`, and
`Failed`. Async precompilation uses a background thread only on native
worker-capable targets; other targets use the synchronous fallback.
`RoutePrewarmer` uses `PrewarmWorkKind::PipelineWarmup` and bounded per-frame
upload/decode budgets.

Relevant source tests: `core/tests/gpu_compute_render/`,
`gpu_pbr_meshlet/`, `backdrop_blur_zorder/`, and `render/`.

## Glyph advances and native metric parity

`RasterizedGlyph::advance_px()` returns the exact fractional physical advance
from 1/16-pixel storage when populated, otherwise the integer advance.
`set_subpixel_metrics(advance_px, bearing_x)` and generated
`set_advance_q4` / `set_bearing_x` setters attach renderer metrics.
Direct GPU text compilation uses the active font provider's native/deterministic
mode, applies `bearing_x`, and steps spaces/tabs through
`measure_effective_glyph_advance_phys`; line advances are not shrunk to fit,
so wrapping, ellipsis, and clipping remain the only overflow controls
(`core/src/render/gpu/fn.rs`).
Software rendering uses the same advances and bearings
(`core/src/render/software/impl.rs`). See
[Fonts](api-fonts.md) for feature/target gates and tests.
