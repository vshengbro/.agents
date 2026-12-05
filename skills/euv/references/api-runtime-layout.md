# Runtime services and parallel/SoA layout

Source: `core/src/parallel/`, `core/src/runtime/`, `core/src/layout/` at `e53efbb2652b2c88865327645b8037aafa9ebbbb` / `0.53.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures checked in source; runtime performance and target-specific behavior require compiler/device verification.

## Worker pool (`parallel`)

Public items include `EngineWorkerPool`, `AlignedAtomicUsize`, `EnginePoolState`,
`ENGINE_WORKER_MAX_THREADS`, `ENGINE_WORKER_SPIN_LIMIT_ACTIVE`, and
`ENGINE_WORKER_SPIN_LIMIT_IDLE`.

- `EngineWorkerPool::{new,with_total_threads,worker_count,total_threads,set_spin_active,spin_limit,parallel_for_chunks,parallel_work_steal}`.
- Process-wide helpers: `global_engine_worker_pool`, `try_get_ready_engine_worker_pool`,
  `engine_worker_pool_state`, `is_engine_worker_pool_ready`,
  `engine_worker_active_spin_limit`, `set_engine_worker_spin_active`, and
  `warm_engine_worker_pool_async`.

## UI dispatcher (`runtime::dispatcher`)

`UiDispatcher` is a bounded, priority-aware task queue. Public types:
`DispatchPriority`, `DispatchBackpressurePolicy`, `DispatchError`,
`UiDispatchMetrics`, and `UiDrainSummary`.

Key methods: `UiDispatcher::{with_capacity,set_wakeup_hook,clear_wakeup_hook,dispatch,dispatch_with_priority,has_pending,pending_len,drain_budget,drain_budget_isolated,drain_all,close,is_closed,metrics}`.
`DEFAULT_DISPATCHER_CAPACITY` is 4096 and `DEFAULT_DISPATCHER_BATCH_LIMIT` is 256.

## Fault isolation (`runtime::fault`)

`ErrorBoundary`, `FaultRecord`, `ErrorBoundaryTelemetry`, `ErrorBoundaryState`,
and `FaultOrigin` provide guarded execution and fault history. Use
`ErrorBoundary::{named,with_limits,guard,guard_or,recover,is_tripped,last_fault,recent_faults,telemetry}`
or the free functions `extract_panic_message` and `run_isolated`.

## Asset manager (`runtime::assets`)

`AssetManager`, `AssetHandle`, `AssetBudgetConfig`, `AssetManagerStats`,
`AssetStorageKind`, `AssetLoadState`, and `AssetError` implement budgeted async
asset loading. Key methods include `with_budget`, `begin_load`, `cancel_load`,
`complete_load`, `insert_ready`, `get`, `get_by_key`, `set_pinned`, `release`,
`evict_to_budget`, `release_owner`, and `stats`. Defaults are 64 MiB RAM and
128 MiB VRAM.

## Layout engine

`LayoutEngine::{compute,compute_serial,compute_parallel,set_parallel_enabled,is_parallel_enabled,sync_layout_soa,layout_soa,layout_soa_mut,last_parallel_stats,layout_telemetry,reset_telemetry,split_cache_stats,subtree_bounds,hit_test,hit_test_with_visited}`.

```rust
let mut engine: LayoutEngine = LayoutEngine::default();
engine.set_parallel_enabled(true);
let stats: LayoutStats = engine.compute(&mut tree, viewport);
let parallel: ParallelLayoutStats = engine.last_parallel_stats();
```

The example is illustrative and was not compiled as a standalone crate.

## Parallel layout and partitioning

- `ParallelLayoutSolver`, `ParallelLayoutStats`, `WorkerLayoutScratch`.
- Thresholds: `PARALLEL_LAYOUT_MIN_CHILDREN = 4`,
  `PARALLEL_LAYOUT_MIN_SUBTREE_NODES = 48`, `PARALLEL_LAYOUT_TREE_THRESHOLD = 96`.
- SIMD helpers: `simd_measure_ascii_advance`, `simd_translate_rect`,
  `simd_translate_subtree_4x`, `simd_translate_rects_contiguous_4x`, and
  `simd_cull_pack_primitives_4x`.
- `SubtreePartitionPlanner`, `SubtreePartitionPlan`, `SubtreePartitionConfig`,
  `SubtreePartitionMetrics`, `LayoutBoundary`, `SubtreeLane`,
  `GpuSubtreeRejectReason`, `evaluate_subtree_gpu_eligibility`, and
  `build_gpu_compute_scene_from_subtree`.

## Scene layout SoA and GPU packing

`SceneLayoutSoa`, `FlatBfsTopology`, `SoaTextSlice`, `SoaNodeKindTag`,
`SoaSyncMode`, `DirtySpanCoalescer`, `DirtyBufferSpan`, `GpuLayoutNodeInput`,
`GpuLayoutNodeOutput`, and `GpuVisualStyleInput` are public. Use
`SceneLayoutSoa::{rebuild_from_tree,sync_from_tree,sync_gpu_outputs_from_boxes,to_gpu_compute_scene}`
or the packing helpers `pack_gpu_layout_node_input`, `pack_gpu_visual_style_input`,
and `encode_gpu_length`.
