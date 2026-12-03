Source: `performance/src/` at `cac868b59e1e540ffd4ca1eb53dd58764ef3571c` / `0.50.0`.
Curated public-API inventory, not an exhaustive rustdoc dump. Names were checked
in source; cfg-gated signatures and runtime behavior require compiler/device verification.

`performance` is a workspace member with its own manifest
(`--manifest-path performance/Cargo.toml`). The root `euv` package excludes the
directory from its published archive; `euv-performance` itself sets
`publish = true`. Its suite covers
reactivity, the layout cache, both rasterizers, the glyph atlas, the game
ECS/physics/particles paths, the 3D PBR/BVH path and the stress scenarios
(100k list, 2000-node layout, 1000 bulk signals, wasm hot-swap, 4x HiDPI).


## CLI and 0.50.0 reports

The binary supports `--filter=<name>`, `--json`, `--ttff`, `--stress-matrix`,
and `--observability-json[=<path>]` (`performance/src/main.rs`). The ordinary
benchmark suite contains **29 cases** (`suite/fn.rs`); the stress matrix pushes
**14 entries** (`stress/fn.rs`), including 240/360/480Hz, TUI diff, partial
damage, game 2D/3D, resize and TTFF scenarios.

Allocation tracking uses `CountingAllocator` as `#[global_allocator]`.
Public reports include `ColdStartTtffReport`, `StressMatrixReport`, and
`ObservabilityReportV1`; schema output is `report-v1.schema.json`.
`run_filtered_benchmark_suite`, `run_filtered_stress_matrix`,
`run_cold_start_ttff_report`, and `emit_stress_observability_report` expose the
corresponding library paths.

```sh
cargo run --manifest-path performance/Cargo.toml -- --json
cargo run --manifest-path performance/Cargo.toml -- --ttff --json
cargo run --manifest-path performance/Cargo.toml -- --stress-matrix --json
cargo run --manifest-path performance/Cargo.toml -- --observability-json=observability.json
```

### crate root
- (lib) pub use {allocator::*, observability::*, stress::*, suite::*, ttff::*};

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
- (fn) pub fn bench_stress_long_list_100k(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_complex_layout_2000(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_bulk_reactive_1000(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_wasm_dynamic_hotswap(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_hidpi_4x_1440x3168(iterations: usize) -> BenchMetric {
- (fn) pub fn bench_stress_scroll_physics_and_hittest(iterations: usize) -> BenchMetric {
- (fn) pub fn run_full_benchmark_suite() -> BenchReport {
- (fn) pub fn format_bench_report(report: &BenchReport) -> String {
- (fn) pub fn report_to_json(report: &BenchReport) -> String {
- (mod) pub use {r#const::*, r#fn::*, r#struct::*};
- (struct) pub struct BenchMetric {
- (struct) pub struct BenchReport {

