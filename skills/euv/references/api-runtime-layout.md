# Runtime services and parallel/SoA layout

Source baseline: `euv` `0.73.13` at `f8131536bac6eff5b69c0d9d7957711681d58506`.

`euv-core` declares the source groups as private modules and root-re-exports their
public items; the `euv` facade then does `pub use { euv_core::*, euv_macros::* }`.
Use `euv::LayoutEngine` or `euv_core::LayoutEngine`, not a public
`euv_core::runtime::*` path. The only public source module under
`core/src/platform/` is `viewport`; the runtime/layout groups below are re-exported through
`pub use` globs.

Names and signatures below were checked against source. Rust snippets were not
compiled for this reconciliation. Runtime performance and target-specific behavior require compiler/device
verification.

## Worker pool (`core/src/parallel/`)

Public types: `EngineWorkerPool`, `AlignedAtomicUsize`, `EnginePoolState`.

- `EngineWorkerPool::{default,with_total_threads,worker_count,total_threads,set_spin_active,spin_limit,parallel_for_chunks,parallel_work_steal}`.
  Construct with `default()` or `with_total_threads(...)`.
- `AlignedAtomicUsize::{new,load,store,fetch_add}`.
- `parallel_for_chunks(total_items, grain_size, work_fn)` calls
  `work_fn(start, end, worker_lane)`; `parallel_work_steal(items, work_fn)` calls
  `work_fn(index, item, worker_lane)`. Lane `0` is the caller.
- Process-wide helpers: `global_engine_worker_pool`,
  `try_get_ready_engine_worker_pool`, `engine_worker_pool_state`,
  `is_engine_worker_pool_ready`, `engine_worker_active_spin_limit`,
  `set_engine_worker_spin_active`, and `warm_engine_worker_pool_async`.
- Constants: `ENGINE_WORKER_MAX_THREADS = 16`,
  `ENGINE_WORKER_SPIN_LIMIT_ACTIVE = 3_072`, and
  `ENGINE_WORKER_SPIN_LIMIT_IDLE = 0`.

`global_engine_worker_pool` and `try_get_ready_engine_worker_pool` are compiled
only on non-`wasm32` targets. On `wasm32`, pool construction has zero workers and
parallel work executes serially on the caller. Re-entrant native dispatch
also falls back to the caller lane while the stack-pinned payload remains
live. A dispatch that outlives its spin budget registers a waiter bit and
checks completion in the same atomic operation, preventing a lost wakeup when
a worker finishes before the caller parks. Evidence:
`core/src/parallel/impl.rs`.

## Resource isolation

The public contracts in `core/src/resource/` keep heavy work off the UI render thread:

- `ResourcePriority::{Background, Media, Interactive}` selects strict FIFO priority tiers; `Interactive` drains first, then `Media`, then `Background`.
- `recommended_background_worker_count(total_cpus)` reserves UI capacity and returns `1..=RESOURCE_ISOLATION_MAX_WORKERS` (`4`). `ResourceIsolationPool::{default,with_workers,global}` construct or access a pool; `with_workers` clamps native workers to `1..=4`, and `global()` is native-only.
- `submit(priority, job)` accepts `FnOnce() + Send + 'static` and isolates panics. It returns no submission result; inspect `submitted_count`, `completed_count`, and `in_flight_count` for telemetry rather than treating submission as completion.
- `ResourceActivityFlag::new()` (also available through `Default`) exposes lock-free `state`, `is_active`, `has_flag`, `set_state`, `set_flag`, `generation`, `bump_generation`, and `poll_changed`. Public activity bits are `RESOURCE_ACTIVITY_{IDLE,LOADING,PLAYING,RECORDING,DECODING}`.
- `FramePollPacer::{new,should_poll,mark_polled,try_acquire_poll}` polls immediately on first use or generation change, then at `interval_ms`; the default is `RESOURCE_DEFAULT_POLL_INTERVAL_MS = 120`.
- `BudgetedEventChannel<T>::{new,push,drain_within_budget}` delivers completions to the UI thread. `drain_within_budget(max_items, budget_us, on_event)` clamps the item limit to at least one, treats `budget_us = 0` as no time cutoff, and returns `ResourceDrainReceipt { drained_count, deferred_by_budget }`. `sender()` is native-only.
- `CachedResourceSnapshot<T>` requires `T: Clone + Send + Sync + 'static`; `new(ttl_ms)` clamps the TTL to at least 1 ms, `store(value, now_ms)` replaces the snapshot, clears its dirty flag, and increments `version()`, and `is_refreshing()` reports an in-flight refresh. `try_get` is nonblocking, `invalidate` marks stale data, and `trigger_refresh_if_stale(pool, now_ms, loader)` deduplicates refreshes and stores successful results. A panicking loader leaves the previous cached value intact and clears the refreshing flag.

On native targets the pool owns persistent low-priority workers and applies Darwin QoS or Windows thread priority where supported. On `wasm32`, `worker_count()` is `0` and `submit` runs inline on the caller; it does not create background threads. The channel uses an `Rc<RefCell<VecDeque<T>>>` queue on WASM, and its time budget is ignored there.

Native source-checked example (not compiled as a standalone crate):

```rust
use euv::{
    BudgetedEventChannel, ResourceIsolationPool, ResourcePriority,
    RESOURCE_DEFAULT_FRAME_COMMIT_BUDGET_US, RESOURCE_DEFAULT_MAX_EVENTS_PER_FRAME,
};

fn example() {
    let pool: ResourceIsolationPool = ResourceIsolationPool::with_workers(2);
    let events: BudgetedEventChannel<u32> = BudgetedEventChannel::new();
    let sender: std::sync::mpsc::Sender<u32> = events.sender();
    pool.submit(ResourcePriority::Background, move || {
        let _: Result<(), std::sync::mpsc::SendError<u32>> = sender.send(42);
    });
    let receipt = events.drain_within_budget(
        RESOURCE_DEFAULT_MAX_EVENTS_PER_FRAME,
        RESOURCE_DEFAULT_FRAME_COMMIT_BUDGET_US,
        |value: u32| {
            let _ = value;
        },
    );
    let _ = (receipt.get_drained_count(), receipt.get_deferred_by_budget());
}
```

Evidence: `core/src/resource/{const,enum,fn,impl,struct,type}.rs`; tests in `core/tests/resource/fn.rs`.

## UI dispatcher (`core/src/runtime/dispatcher/`)

`UiDispatcher` is a bounded, priority-aware cross-thread task queue. Public
types: `DispatchPriority`, `DispatchBackpressurePolicy`, `DispatchError`,
`UiDispatchMetrics`, and `UiDrainSummary`.

- `UiDispatcher::with_capacity(capacity, policy)` clamps capacity to at least 1.
  `default()` uses `DEFAULT_DISPATCHER_CAPACITY = 4_096` and
  `DispatchBackpressurePolicy::RejectNew`.
- Methods: `set_wakeup_hook`, `clear_wakeup_hook`, `dispatch`,
  `dispatch_with_priority`, `has_pending`, `pending_len`, `drain_budget`,
  `drain_budget_isolated`, `drain_all`, `close`, `is_closed`, and `metrics`.
- `dispatch` returns `Result<u64, DispatchError>` with a monotonic sequence.
  Handle `QueueFull`, `Closed`, and `LockPoisoned`; do not treat submission as
  infallible.
- `drain_budget_isolated(max_tasks, boundary, timestamp_ms)` catches per-task
  panics through `ErrorBoundary` and reports the isolated count in
  `UiDrainSummary`.
- `DEFAULT_DISPATCHER_BATCH_LIMIT = 256`.

```rust
use euv::{
    DispatchBackpressurePolicy, DispatchError, UiDispatcher,
};

fn example() {
    let dispatcher = UiDispatcher::with_capacity(
        1024,
        DispatchBackpressurePolicy::RejectNew,
    );
    match dispatcher.dispatch(|| {
        // UI-thread mutation; dispatched closures must be Send + 'static.
    }) {
        Ok(sequence) => { /* use sequence */ }
        Err(DispatchError::QueueFull | DispatchError::Closed) => { /* retry or shut down */ }
        Err(other) => { /* report LockPoisoned or future variants */ }
    }
    let _summary = dispatcher.drain_budget(256);
}
```

## Fault isolation (`core/src/runtime/fault/`)

Public types: `ErrorBoundary`, `FaultRecord`, `ErrorBoundaryTelemetry`,
`ErrorBoundaryState`, and `FaultOrigin`.

- `ErrorBoundary::{default,named,with_limits,guard,guard_or,recover,is_tripped,last_fault,recent_faults,telemetry}`.
- Free functions: `extract_panic_message` and `run_isolated`.
- Defaults: `DEFAULT_FAULT_HISTORY_LIMIT = 32` and
  `DEFAULT_MAX_CONSECUTIVE_FAULTS = 5`.
- `guard` returns `Result<T, FaultRecord>`; `guard_or` invokes the fallback with
  `&FaultRecord`. A tripped boundary remains tripped until `recover()`.

## Asset manager (`core/src/runtime/assets/`)

Public types: `AssetManager`, `AssetHandle`, `AssetBudgetConfig`,
`AssetManagerStats`, `AssetStorageKind`, `AssetLoadState`, and `AssetError`.

- Methods: `with_budget`, `is_handle_valid`, `begin_load`, `cancel_load`,
  `complete_load`, `insert_ready`, `get`, `get_by_key`, `set_pinned`, `release`,
  `evict_to_budget`, `release_owner`, and `stats`.
- `begin_load` and the mutating lifecycle methods take a `ResourceAccountant`;
  keep one authoritative accountant for the owner.
- `complete_load` and `insert_ready` return `Result<..., AssetError>` and can
  fail with `InvalidHandle`, `Canceled`, or `ExceedsBudget`.
- Defaults: `DEFAULT_ASSET_RAM_BUDGET_BYTES = 64 MiB` and
  `DEFAULT_ASSET_VRAM_BUDGET_BYTES = 128 MiB`.

## Asset streaming (`core/src/runtime/streaming/`)

- `AssetStreamCoordinator::{new,new_cooperative,with_worker_count,budget,execution_mode,set_budget,warm_bind_mip_tail_superblock,request_asset,request_path,request_texture,reprioritize,cancel,register_spatial_asset,report_texture_coverage,update_camera_prefetch,pump_frame_cooperative,pump_frame,is_idle,pump_until_idle,drain_gpu_uploads,pending_gpu_upload_count,residency_pool,residency_pool_mut,accountant,accountant_mut,release_all_resident,telemetry_snapshot}`.
- Queue types: `PriorityStreamQueue`, `StreamWorkItem`, `StreamRequestHandle`,
  `CancelToken`, `StreamPriority`, `StreamJobKind`, and `StreamExecutionMode`.
- Residency/prefetch types: `ProgressiveResidencyPool`, `AssetStreamBudget`,
  `TextureMipSpec`, `TextureResidencyTier`, `ResidencyAssetKind`,
  `SpatialPrefetchGrid`, `SpatialAssetAnchor`, and `SpatialPrefetchVolume`.
- Telemetry/encoding: `StreamingTelemetrySnapshot`, `StreamingTelemetryCounters`,
  and `encode_euvtex_mip_payload`.
- Defaults: `ASSET_STREAM_DEFAULT_RAM_BUDGET_BYTES = 256 MiB`,
  `ASSET_STREAM_DEFAULT_VRAM_BUDGET_BYTES = 128 MiB`, and
  `ASSET_STREAM_DEFAULT_MAX_DECODE_US = 1_500`.

`new` selects native worker threads on non-`wasm32` and cooperative time-sliced
decoding on `wasm32`. `new_cooperative` and `with_worker_count(..., 0)` select
cooperative mode on any target. Call `pump_frame`/`pump_frame_cooperative` and
handle the boolean/`usize` completion results; a request handle is not proof
that decoding succeeded.

## VFS (`core/src/runtime/vfs/`)

- Writer: `EuvPakWriter::{default,add_entry,add_entry_hashed,add_mip_tail,add_mip_tail_hashed,entry_count,finish_bytes}`.
  `finish_bytes` returns `Result<Vec<u8>, String>`.
- Archive: `EuvPakArchive::{open_mmap,from_bytes,lookup_path,lookup_hash,read_path_decoded,read_entry_decoded,verify_entry_crc,mip_tail_entries,all_entries,entry_count,toc_bucket_count,mip_tail_superblock,advise_mip_tails_willneed,advise_random_access,is_os_mapped}`.
  `from_bytes` takes `Arc<Vec<u8>>`; decoded reads return `Result<Vec<u8>, String>`.
- Public metadata: `EuvPakEntryMeta`, `EuvPakEntryKind`, and `EuvPakSlice`.
- Mapping: `EuvPakMapping::{default,from_bytes,open_mmap,advise_willneed,advise_random,as_bytes,base_non_null,len,is_empty,is_os_mapped}`.
  `base_non_null` is native-only (`unix`/`windows`).
- Incremental LZ4: `Lz4StreamDecoder::{new,decoded_bytes,decoded_slice,decode_up_to_bytes,into_output}`.
  `decode_up_to_bytes` returns `Result<bool, String>` and `into_output` validates
  the exact expected length.
- Public helpers/constants: `euvpak_crc32`, `hash_euvpak_path`,
  `lz4_compress_block`, `lz4_decompress_block`, `EUVPAK_MAGIC`,
  `EUVPAK_FORMAT_VERSION = 1`, and `EUVPAK_ALIGNMENT_BYTES = 64`.

`open_mmap` exists on `wasm32` but returns an unsupported error; use
`from_bytes` there.

## Layout engine (`core/src/layout/`)

Public engine/cache types: `LayoutEngine`, `AvailableSpace`, `LayoutStats`,
`LayoutTelemetry`, and `SplitCacheStats`.

`LayoutEngine::{compute,compute_serial,compute_parallel,set_parallel_enabled,is_parallel_enabled,sync_layout_soa,layout_soa,layout_soa_mut,last_parallel_stats,layout_telemetry,reset_telemetry,split_cache_stats,subtree_bounds,hit_test,hit_test_with_visited}`.

```rust
use euv::{LayoutEngine, SceneTree, Size};

fn example() {
    let mut tree = SceneTree::default();
    let mut engine = LayoutEngine::default();
    engine.set_parallel_enabled(true);
    let stats = engine.compute(&mut tree, Size::new(390.0, 844.0));
    let parallel = engine.last_parallel_stats();
    let _ = (stats, parallel);
}
```

## Parallel layout and partitioning

- `ParallelLayoutSolver`, `ParallelLayoutStats`, and `WorkerLayoutScratch`.
- Thresholds: `PARALLEL_LAYOUT_MIN_CHILDREN = 4`,
  `PARALLEL_LAYOUT_MIN_SUBTREE_NODES = 48`, and
  `PARALLEL_LAYOUT_TREE_THRESHOLD = 96`.
- Public SIMD helpers: `simd_measure_ascii_advance`, `simd_translate_rect`,
  `simd_translate_subtree_4x`, `simd_translate_rects_contiguous_4x`, and
  `simd_cull_pack_primitives_4x`. Implementations select NEON, SSE2,
  WASM-SIMD128, or scalar fallback by `cfg`; the functions remain public on all
  targets.
- Partition types: `SubtreePartitionPlanner`, `SubtreePartitionPlan`,
  `SubtreePartitionConfig`, `SubtreePartitionMetrics`, `SubtreePartitionEntry`,
  `LayoutBoundary`, `LayoutBoundaryHint`, `SubtreeLane`, and
  `GpuSubtreeRejectReason`.
- Partition helpers: `is_wrapping_text_node`, `is_node_gpu_layout_supported`,
  `measure_subtree_metrics`, `evaluate_subtree_gpu_eligibility`, and
  `build_gpu_compute_scene_from_subtree`.
- Defaults: `DEFAULT_MIN_GPU_SUBTREE_NODES = 512`,
  `DEFAULT_MAX_GPU_TEXT_WRAP_RATIO = 0.15`, and
  `DEFAULT_MAX_GPU_SUBTREE_DEPTH = 32`.

GPU eligibility is only a planning decision. Actual compute dispatch currently
reports hardware readiness only for the Metal hardware backend; other targets
use the CPU reference path or reject the subtree.

Native text metrics are process-wide by default and thread-local inside
`with_native_text_metrics`; parallel layout propagates both mode and DPI scale
to workers. Text measurement caches key native mode and quantized scale, and
the ASCII SIMD fast path is bypassed while native metrics are active. See
[Layout](layout.md#native-text-metrics-and-cache-coherence) and
[Fonts](api-fonts.md).

## Scene layout SoA and GPU packing

Public types: `SceneLayoutSoa`, `FlatBfsTopology`, `SoaTextSlice`,
`SoaNodeKindTag`, `SoaSyncMode`, `DirtySpanCoalescer`, `DirtyBufferSpan`,
`GpuLayoutNodeInput`, `GpuLayoutNodeOutput`, and `GpuVisualStyleInput`.

- `SceneLayoutSoa::{rebuild_from_tree,sync_from_tree,sync_gpu_outputs_from_boxes,to_gpu_compute_scene}`.
- Packing helpers: `soa_kind_from_node_kind`, `encode_gpu_length`,
  `pack_gpu_layout_node_input`, and `pack_gpu_visual_style_input`.
- ABI constants: `GPU_LAYOUT_NODE_INPUT_BYTES = 64`,
  `GPU_LAYOUT_NODE_OUTPUT_BYTES = 32`, `GPU_VISUAL_STYLE_INPUT_BYTES = 48`,
  `GPU_LAYOUT_INDEX_NONE = u32::MAX`, and
  `DIRTY_SPAN_MERGE_GAP_BYTES = 256`.
- Public flag/size-mode constants include `GPU_LAYOUT_WIDTH_MODE_SHIFT`,
  `GPU_LAYOUT_HEIGHT_MODE_SHIFT`, `GPU_SOA_FLAG_DIRTY`,
  `GPU_LAYOUT_FLAG_PREMEASURED_LEAF`, `GPU_LAYOUT_FLAG_WRAPPING_TEXT`,
  `GPU_LAYOUT_FLAG_IS_PORTAL`, `GPU_LAYOUT_FLAG_IS_SCROLL`,
  `GPU_SIZE_MODE_AUTO`, `GPU_SIZE_MODE_PX`, `GPU_SIZE_MODE_PERCENT`, and
  `GPU_SIZE_MODE_VIEWPORT`.

Relevant source tests: `core/tests/runtime_prod/`, `asset_streaming/`,
`layout/`, and `parallel_layout/`.
