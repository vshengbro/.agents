# Rendering, adaptive GPU, compute and render graph

Source: `core/src/render/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures checked in source; physical GPU execution and cross-device parity were not verified.

## Render configuration

`RenderConfig::{default,software,software_reference,hardware,hardware_direct,hybrid,adaptive,adaptive_auto_switch,with_direct_gpu_present,with_max_fps,max_fps_limit,with_max_frames_in_flight,with_adaptive_switch_mode,resolve_direct_gpu_present,preferred_backend_value}`.

`DEFAULT_MAX_FPS = 0` means uncapped. `DEFAULT_MAX_FRAMES_IN_FLIGHT = 1`,
`PIPELINED_MAX_FRAMES_IN_FLIGHT = 2`, and `MAX_ALLOWED_FRAMES_IN_FLIGHT = 3`.
`FrameStats` additionally reports `composite_only`, `gpu_direct_draw`,
`cpu_rgba_upload_bytes`, `submit_outcome`, and `wait_in_flight`; use
`present_outcome` / `record_present_outcome` to project submission state.

## Adaptive rendering

Public types include `AdaptiveRenderRouter`, `AdaptiveRouterConfig`,
`AdaptiveRouterSnapshot`, `AdaptiveDecision`, `RenderBackendCandidate`,
`AdaptiveSwitchMode`, `VisualEquivalenceContract`, `HostCapabilityProfile`,
`WinnerCache`, `TelemetrySample`, `HandoffCoordinator`, `AdaptiveExecutionRouter`,
`ExecutionCostModel`, and `FrameBudgetStabilizer`.

`RenderConfig::adaptive()` starts in `RecommendOnly` shadow mode;
`adaptive_auto_switch()` enables frame-boundary auto-switching. Hardware
failover and visual equivalence require target/device verification.

## GPU compute layout (`render::compute`)

- `GpuComputeLayoutEngine::{probe,cpu_reference_only,is_hardware_compute_ready,dispatch,dispatch_steady_indirect,begin_steady_indirect_async,finish_steady_indirect_async}`.
- `GpuComputeSceneInput`, `GpuComputeDispatchResult`, `GpuDrawIndirectArgs`,
  `GpuLevelUniform`, `GpuLayoutMode`, `GpuJustifyMode`, `GpuAlignMode`, and
  `GpuComputeBackendKind`.
- CPU reference and telemetry: `execute_cpu_reference_compute`,
  `max_layout_output_error_px`, `last_gpu_compute_ns`, `last_gpu_render_ns`,
  `submitted_gpu_fence`, and `completed_gpu_fence`.

```rust
let engine: GpuComputeLayoutEngine = GpuComputeLayoutEngine::cpu_reference_only();
let result: GpuComputeDispatchResult =
    execute_cpu_reference_compute(&gpu_scene); // gpu_scene: GpuComputeSceneInput
```

The example is illustrative and was not compiled as a standalone crate.

## Render graph (`render::graph`)

`RenderGraph`, `RenderGraphFramePlan`, `RenderGraphExecutionReceipt`,
`RenderGraphFrameTarget`, `RenderGraphPlanCounts`, and `RenderGraphPassKind`
describe frame planning/execution. Incremental glyph/image atlases are
`IncrementalGpuGlyphAtlas` and `IncrementalGpuImageAtlas`; dirty uploads use
`coalesce_dirty_buffer_spans`.

## GPU upload staging (`render::staging`)

`GpuUploadBelt`, `GpuUploadTicket`, `GpuStagingRingSlot`, `GpuStagedMipSlice`,
`GpuUploadBeltTelemetry`, `GpuUploadKind`, and `GpuTextureMipUpload` provide
bounded upload scheduling. `GpuUploadBelt::{with_caps,begin_frame,enqueue,
enqueue_mip_upload,drain_within_budget,drain_within_budget_timed,
signal_gpu_fence,telemetry_snapshot}` ties uploads to frame byte/time budgets.
Constants include `GPU_UPLOAD_BELT_MAX_BYTES_PER_FRAME`,
`GPU_UPLOAD_BELT_MAX_TIME_US_PER_FRAME`, `GPU_UPLOAD_BELT_RING_SLOTS`, and
`GPU_UPLOAD_BELT_RING_SLOT_BYTES`.

## Shader precompilation

`ShaderProgramId` has exactly four built-ins: `UiUber`, `BackdropBlur`,
`Engine3dPbr`, and `FluidOceanOptical`. `precompile_shaders` returns
`ShaderPrecompileReport`; `precompile_shaders_async` schedules work.
`ShaderCompileState` distinguishes `Pending`, `Compiling`, `CompiledHardware`,
`LoadedFromBinaryArchive`, `ValidatedFallback`, and `Failed`.
`RoutePrewarmer` uses `PrewarmWorkKind::PipelineWarmup` and bounded per-frame
upload/decode budgets.
