# `euv-benchmarks` public API and gates

Source: `benchmarks/src/` and `benchmarks/observability/` (crate names, paths,
baselines, and suite counts synced to `313a8420fd492b6f8ded6ea708192f53ad5b3fd9` / `0.78.8`;
symbol inventory originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).
Curated public API, not an exhaustive rustdoc dump. Code examples were not
compiled or executed; API names and signatures were checked only against source.
Benchmark numbers remain host/GPU specific and were not regenerated at this
HEAD.

`benchmarks` is a workspace member with its own manifest
(`--manifest-path benchmarks/Cargo.toml`). The root `euv` package excludes the
directory from its published archive; `euv-benchmarks` itself sets
`publish = true`. Its suite covers reactivity, layout caching, rasterization,
glyph/text caches, game ECS/physics/particles, 3D PBR/BVH, UI mounting/routing,
high-refresh stress, TTFF, allocations, and observability.

## CLI

The binary supports `--filter=<name>` (or `--filter <name>`), `--json`,
`--ttff`, `--stress-matrix`, `--hotspot-stress`, `--parallel-ab`, and
`--observability-json[=<path>]` (`benchmarks/src/main.rs`). It has no
`--help`/`--version` handler; unknown arguments are ignored, so invoking it with
`--help` runs the ordinary full benchmark suite.

```sh
cargo run --manifest-path benchmarks/Cargo.toml -- --json
cargo run --manifest-path benchmarks/Cargo.toml -- --filter reactive --json
cargo run --manifest-path benchmarks/Cargo.toml -- --ttff --json
cargo run --manifest-path benchmarks/Cargo.toml -- --stress-matrix --json
cargo run --manifest-path benchmarks/Cargo.toml -- --hotspot-stress --json
cargo run --manifest-path benchmarks/Cargo.toml -- --parallel-ab --json
cargo run --manifest-path benchmarks/Cargo.toml -- --observability-json=observability.json
```

`--observability-json` takes precedence over the other mode flags and runs the
stress matrix. `--ttff` uses eight cold-start iterations. `--parallel-ab` exits
non-zero when its report is not all-pass; ordinary benchmark and stress modes
print measurements without imposing a process exit gate.

With the default `allocation-tracking` feature, `CountingAllocator` is the
process `#[global_allocator]`; without it, allocation counters are inactive.
Use `allocation_tracking_active()` to check.

## Suite counts and report types

- Ordinary suite: **35 cases** in the authoritative `[BenchCase; 35]` array in
  `benchmarks/src/suite/fn.rs`.
- Stress matrix: **27 entries** in `run_filtered_stress_matrix`
  (`benchmarks/src/stress/fn.rs`), including partial-damage A/B, virtual-list
  tail, resize, TUI diff, 240/360/480Hz scenarios, 2D/3D pacing,
  floating-portal overlays, guest-WASM hot-swap, UI group stress suites, and
  cold-start TTFF.
- Hotspot stress suite: **17 cases** covering dirty layout, hit testing, pointer routing, display-list construction, rasterization, glyph shaping, reactive fan-out/diamonds, HiDPI quality, backend overhead, and 3D water-horizon quality. `run_filtered_hotspot_stress_suite(filter: Option<&str>) -> HotspotStressReport`, `format_hotspot_stress_report`, and `hotspot_stress_to_json` are public. Reports contain `HotspotStressEntry`; quality helpers expose `VisualQualityMetrics` and `Water3dHorizonMetrics`.
- Parallel A/B suite: **six cases**, AB-1 through AB-6: sparse reactivity,
  heavy text reflow, 20k grid, 50k spring indirect, mixed dashboard, and
  pipelined dirty spans.

Public reports include `BenchReport` / `BenchMetric`, `StressMatrixReport` /
`StressMatrixEntry` / `LatencyDistribution` / `PartialDamageAbSummary`,
  `ColdStartTtffReport` / `ColdStartTtffStages`, `ParallelAbReport` /
  `ParallelAbCaseResult`, `HotspotStressReport` / `HotspotStressEntry` /
  `VisualQualityMetrics` / `Water3dHorizonMetrics`, and `ObservabilityReportV1`.

## Public API by module

### `suite`

All `bench_*(iterations: usize) -> BenchMetric` functions are root-exported:
reactive signals/memos, selector O(1), layout cache, software rasterizer,
hardware GPU batching, Unicode glyph atlas, software full redraw, game ECS
physics, game particles, three 3D PBR/BVH/raytrace cases, five named stress
cases, rounded clips, primitives/image/vector, portal animation, active
batching, font wrap cache, smooth scroll, Markdown code-block mount, 500-node
`view!` mount, router freeze/switch, and data-table filter/select.

Runners/formatters are `run_full_benchmark_suite`,
`run_filtered_benchmark_suite`, `format_bench_report`, and `report_to_json`.
`RenderTelemetry`, `evaluate_budget`, and `synthesize_samples` are also public.

### `stress`

Scenario functions include `stress_partial_single_row_update_ab`,
`stress_virtual_list_scroll_tail`, `stress_window_resize_reflow`,
`stress_terminal_tui_diff`, `stress_scroll_240hz_stability`,
`stress_idle_anim_480hz_stability`, `stress_pointer_move_480hz_stability`,
`stress_game2d_240hz_stability`, `stress_game2d_480hz_pacing`,
`stress_game3d_240hz_stability`, `stress_game3d_240hz_stability_gpu`,
`stress_game3d_480hz_city_hud_pacing`, `stress_game3d_ue5_dense_city_240hz`,
`stress_floating_portal_overlay_240hz`, and `stress_cold_start_ttff`.

Suite entry points are `run_stress_matrix`, `run_filtered_stress_matrix`,
`format_stress_matrix_report`, and `stress_matrix_to_json`. Public budget
constants are `BUDGET_480HZ_US`, `BUDGET_360HZ_US`, `BUDGET_240HZ_US`, and
`BUDGET_144HZ_MS`.

### `hotspot_stress`

`run_filtered_hotspot_stress_suite(filter: Option<&str>) -> HotspotStressReport` runs the 17 named hotspot cases. `format_hotspot_stress_report` renders the terminal table and `hotspot_stress_to_json` serializes it. `HotspotStressEntry` records percentiles, throughput, allocations, peak live bytes, and detail; `HotspotStressReport` adds `allocation_tracking`. `VisualQualityMetrics` and `Water3dHorizonMetrics` are returned by the visual-quality helper functions and can be inspected separately from the summary entry.

### `ttff`

`measure_single_cold_start_ttff`, `run_cold_start_ttff_report`,
`bench_cold_start_ttff`, `format_cold_start_ttff_report`, and
`cold_start_ttff_to_json`.

### `parallel_ab`

`run_parallel_ab1_sparse_reactive`, `run_parallel_ab2_heavy_text_reflow`,
`run_parallel_ab3_massive_grid_20k`, `run_parallel_ab4_50k_spring_indirect`,
`run_parallel_ab5_mixed_dashboard`, and
`run_parallel_ab6_pipelined_dirty_span`; suite runners/formatters are
`run_filtered_parallel_ab_suite`, `format_parallel_ab_report`, and
`parallel_ab_report_to_json`.

### `allocator`

`allocation_tracking_active`, `snapshot_raw_alloc_counters`,
`measure_allocations`, `probe_native_heap_lifecycle`, `RawAllocCounters`,
`AllocationSnapshot`, `AllocationScopeGuard`, and `NativeHeapLifecycleProbe`.

### `observability`

`emit_stress_observability_report`, `emit_adaptive_observability_report`,
`observability_report_to_json`, and `validate_observability_report`.
The schema version is `"1.0"` and the budget tag is
`"euv-perf-budget-v1"`. Public model types cover target/build/tool/workload,
coverage, metrics, thresholds, findings, evidence, and adaptive-router
snapshots. Enums distinguish `measured`, `proxy`, `unobservable`, `unmeasured`,
`unsupported`, `not_applicable`, `permission_denied`, and
`insufficient_samples`.

## Baselines and validators

`benchmarks/observability/baselines/v1.json` is an
`euv-verify-baseline/v1` document. It was recorded at commit
`23ee6046a5587883b2db6706d18bf5c187fc2bbe`, platform `macos-aarch64`, profile
`opt3-lto`; it is not a baseline measured at the current HEAD.
`benchmarks/observability/baselines/ci-perf-baseline.json` (`ci-perf-baseline/v2`)
provides CI performance baseline parity across both `macos-aarch64` and
`linux-x86_64` (`35` benchmarks, `27` stress scenarios), and
`scripts/test/test-ui-stress-coverage.py` enforces `180/180` renderable `Euv*`
UI component coverage inside `benchmarks/src/`.

Current tolerances are latency regression `5%`, steady-state allocations `0`,
WCAG contrast `4.5`, HiDPI sharpness floor `10.0`, sharpness drop `5%`, 3D
flicker variance `1.5`, SSIM `0.99`, PSNR `40 dB`, scrollbar grab jump
`0.001px`, idle FPS `0.0`, and live idle CPU `1%`.

```sh
python3 benchmarks/observability/scripts/validate_verify_protocol.py --self-test
python3 benchmarks/observability/scripts/validate_report.py --self-test
python3 benchmarks/observability/scripts/validate_verify_protocol.py \
  --baseline benchmarks/observability/baselines/v1.json /tmp/euv-verify.json
python3 benchmarks/observability/scripts/validate_report.py observability.json
```

The verify validator checks schema, required suites/metrics, finite values,
live-only metrics, baseline regressions, and fraudulent pass verdicts. The
observability validator checks the report schema/catalog, units, required
metrics, fake zeros, evidence links, coverage, thresholds, and blocking
findings. Both use only the Python standard library.

## Test/release gates

`scripts/test/e2e-all.sh` has six stages: formatting/clippy; workspace and
automation tests; eight target checks; native/WASM debug-vs-release devtools
marker scans; observability fixtures; and the release performance suite.
Stage 4 builds only `euv-showcase` as a native binary and WASM library in debug
and default release, then scans marker strings. It does not build
`--release --features devtools`, measure binary size or call overhead, or
inspect every distribution archive. Pure-Rust protocol APIs are not
`devtools`-gated and may retain protocol strings when linked, so the scan result
is specific to the produced `euv-showcase` artifacts.

At this baseline the release workflow packages Android `arm64-v8a`,
`armeabi-v7a`, and `x86_64` APKs; macOS `arm64`/`x86_64`, Windows
`x86_64`/`aarch64`, and Linux `x86_64`/`aarch64` native archives; an iOS
simulator `arm64` app bundle plus iOS device `arm64` and simulator `x86_64`
libraries; Web WASM; and `SHA256SUMS.txt`. Packaging uses release builds
without explicit `devtools`;
Android CI passes `--abi`, requires a release keystore, and verifies APK
signatures. These workflows are separate evidence from Stage 4.

The current CI coverage job installs `crate-cli` and runs `python3 -B scripts/test/coverage_runner.py crate coverage --profile coverage --line-threshold 78 --branch-threshold 58 --inc-line-threshold 90 --inc-branch-threshold 70 --base-ref <ref> --json-out dist/coverage/coverage-report.json --show-missed`. The wrapper validates the generated report before replacing the final output.
