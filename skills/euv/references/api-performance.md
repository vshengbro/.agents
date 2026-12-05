Source: `performance/src/` at `e53efbb2652b2c88865327645b8037aafa9ebbbb` / `0.53.0`.
Curated public-API inventory, not an exhaustive rustdoc dump. Module headings
are source paths; their public items are glob-re-exported at the crate root.
Names were checked in source; cfg-gated signatures and runtime behavior require compiler/device verification.

`performance` is a workspace member with its own manifest
(`--manifest-path performance/Cargo.toml`). The root `euv` package excludes the
directory from its published archive; `euv-performance` itself sets
`publish = true`. Its suite covers
reactivity, the layout cache, both rasterizers, the glyph atlas, the game
ECS/physics/particles paths, the 3D PBR/BVH path and the stress scenarios
(100k list, 2000-node layout, 1000 bulk signals, wasm hot-swap, 4x HiDPI).


## CLI and 0.53.0 reports

The binary supports `--filter=<name>`, `--json`, `--ttff`, `--stress-matrix`,
`--parallel-ab`, and `--observability-json[=<path>]`
(`performance/src/main.rs`). The ordinary benchmark suite contains **29 cases**
(`[BenchCase; 29]` in `suite/fn.rs`); the executed array is authoritative. The stress matrix pushes
**14 entries** (`stress/fn.rs`), including 240/360/480Hz, TUI diff, partial
damage, game 2D/3D, resize and TTFF scenarios. The parallel A/B suite contains
six cases: sparse reactivity, heavy text reflow, 20k grid, 50k spring indirect,
mixed dashboard, and pipelined dirty spans.

With the default `allocation-tracking` feature, `CountingAllocator` is the
process `#[global_allocator]`; without that feature, allocation counters are inactive.
Public reports include `ColdStartTtffReport`, `StressMatrixReport`, and
`ObservabilityReportV1`; schema output is `report-v1.schema.json`.
`run_filtered_benchmark_suite`, `run_filtered_stress_matrix`,
`run_cold_start_ttff_report`, and `emit_stress_observability_report` expose the
corresponding library paths.

```sh
cargo run --manifest-path performance/Cargo.toml -- --json
cargo run --manifest-path performance/Cargo.toml -- --ttff --json
cargo run --manifest-path performance/Cargo.toml -- --stress-matrix --json
cargo run --manifest-path performance/Cargo.toml -- --parallel-ab --json
cargo run --manifest-path performance/Cargo.toml -- --observability-json=observability.json
```

### crate root
- (lib) pub use {allocator::*, observability::*, parallel_ab::*, stress::*, suite::*, ttff::*};

### suite
- (const) pub const BENCH_FLAG_JSON: &str = "--json";
- (fn) pub fn bench_reactive_signals_and_memos(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_selector_o1(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_layout_cache(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_software_rasterizer(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_hardware_gpu_batching(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_unicode_glyph_atlas(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_software_full_redraw(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_game_ecs_physics(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_game_particles(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_game3d_pbr_bvh_raytrace(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_game3d_cinematic_max_rt(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_game3d_ue5_dense_city_hiz_tsr(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_long_list_100k(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_complex_layout_2000(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_bulk_reactive_1000(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_wasm_dynamic_hotswap(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_hidpi_4x_1440x3168(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_scroll_physics_and_hittest(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_software_rounded_clip_cards(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_software_primitives_image_vec(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_software_portal_overlay_anim(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_hardware_active_batching(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_font_text_wrap_measure_cache(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_app_smooth_scroll_fractional(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_ui_markdown_codeblock_mount(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_ui_view_macro_mount_500_nodes(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_ui_router_freeze_switch(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_ui_datatable_filter_select(iterations: usize) -> BenchMetric {
- (fn) pub fn run_full_benchmark_suite() -> BenchReport {
- (fn) pub fn run_filtered_benchmark_suite(filter: Option<&str>) -> BenchReport {
- (fn) pub fn format_bench_report(report: &BenchReport) -> String {
- (fn) pub fn report_to_json(report: &BenchReport) -> String {
- (mod) pub use {r#const::*, r#fn::*, r#struct::*};
- (struct) pub struct BenchMetric {
- (struct) pub struct BenchReport {

### parallel_ab

- (const) pub const BENCH_FLAG_PARALLEL_AB: &str = "--parallel-ab";
- (fn) pub fn run_filtered_parallel_ab_suite(filter: Option<&str>) -> ParallelAbReport {
- (fn) pub fn format_parallel_ab_report(report: &ParallelAbReport) -> String {
- (fn) pub fn parallel_ab_report_to_json(report: &ParallelAbReport) -> String {
- (struct) pub struct ParallelAbCaseResult {
- (struct) pub struct ParallelAbReport {

### ttff

- (const) pub const BENCH_FLAG_TTFF: &str = "--ttff";
- (fn) pub fn bench_cold_start_ttff(iterations: usize) -> BenchMetric {
- (fn) pub fn run_cold_start_ttff_report(iterations: usize) -> ColdStartTtffReport {
- (fn) pub fn format_cold_start_ttff_report(report: &ColdStartTtffReport) -> String {
- (fn) pub fn cold_start_ttff_to_json(report: &ColdStartTtffReport) -> String {
- (struct) pub struct ColdStartTtffStages {
- (struct) pub struct ColdStartTtffReport {

