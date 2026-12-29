# Euv Verify Protocol v1 Schema and Runtime Bridge Reference

Authoritative contract for `euv-verify-protocol/v1`, `euv-verify-baseline/v1`, the five normalized runtime observability channels, their debug/`devtools` transport gates, always-active cold-path panic forensics, and release marker checks.

Source baseline: `euv` `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.

## 1. Measurement Truthfulness (`MeasuredValue<T>`)

Every numeric metric in `VerifyProtocolReportV1` is serialized with `#[serde(tag = "status", rename_all = "snake_case")]`:

```json
{ "status": "measured", "value": 4.82 }
```

or, when a probe cannot observe a metric in the active execution mode (for example `gpu_validation_errors` or `idle_cpu_percent` under `headless_cpu`):

```json
{ "status": "unobservable", "reason": "No physical GPU telemetry counter in headless_cpu mode" }
```

Strict schema invariants:

- `"measured"` MUST include a finite numeric `"value"` and MUST NOT include `"reason"`.
- `"unobservable"` MUST include a non-empty `"reason"` string and MUST NOT include `"value"` (preventing fake `0` / `0.0` defaults).
- A required metric marked `"unobservable"` in a suite that requires measurement CANNOT produce a `"pass"` verdict.

## 2. Top-Level Report Schema (`euv-verify-protocol/v1`)

`VerifyProtocolReportV1` (`additionalProperties: false`):

| Field            | Type   | Contract |
| :--------------- | :----- | :------- |
| `schema_version` | string | Exact literal `"euv-verify-protocol/v1"` |
| `commit_sha`     | string | Non-empty Git revision SHA (or working-tree identifier) |
| `platform`       | string | Canonical platform triple/name (e.g. `"macos-aarch64"`, `"ios-simulator"`, `"android-arm64"`, `"web-wasm"`) |
| `execution_mode` | string | `"headless_cpu"` or `"live_bridge"` |
| `suite_filter`   | string | `"all"`, `"ui"`, `"interaction"`, `"perf"`, `"visual"`, or `"3d"` |
| `timestamp_utc`  | string | RFC3339 UTC timestamp (`YYYY-MM-DDTHH:MM:SSZ` or fractional seconds) |
| `elapsed_ms`     | u64    | Total measured verification duration in milliseconds |
| `verdict`        | string | `"pass"` or `"fail"` (`"pass"` forbidden if any error failure exists or any executed suite failed) |
| `suites`         | object | Required map containing `ui_consistency`, `interaction_logic`, `perf_non_regression`, and `visual_quality` |
| `failures`       | array  | Zero or more `VerifyFailure` records (must have 0 `"error"` entries when `verdict == "pass"`) |

### `VerifyFailure` Entry (`additionalProperties: false`)

| Field                 | Type           | Contract |
| :-------------------- | :------------- | :------- |
| `suite`               | string         | `"ui_consistency"`, `"interaction_logic"`, `"perf_non_regression"`, or `"visual_quality"` |
| `rule_id`             | string         | Stable machine-readable rule identifier (e.g. `"perf.frame_latency_p95_regression"`) |
| `severity`            | string         | `"error"` or `"warning"` |
| `expected`            | string         | Expected threshold or invariant expression |
| `actual`              | string         | Measured violating value |
| `route`               | string         | Affected route or scope (e.g. `"/markdown"`, `"/game3d"`, `"all"`) |
| `diagnostic_artifact` | string \| null | Optional path to a fail-only PNG or scene dump; MUST be `null` when no failure artifact was captured |

## 3. Suite Definitions and Pass Contracts

Every suite object carries `status` (`"pass"`, `"fail"`, or `"skipped"`), `elapsed_ms` (`u64`), and its typed `MeasuredValue<T>` metrics. When `suite_filter == "all"`, all four suites MUST be `"pass"` (none `"skipped"`) for an overall `"pass"` verdict.

### 3.1 `ui_consistency`

| Metric                                | Type | Pass Rule |
| :------------------------------------ | :--- | :-------- |
| `anomaly_error_count`                 | u64  | `== 0` |
| `anomaly_warning_count`               | u64  | Measured non-negative count (`0` target) |
| `overlap_count`                       | u64  | `== 0` |
| `clipping_overflow_count`             | u64  | `== 0` |
| `blur_zorder_violation_count`         | u64  | `== 0` |
| `theme_pairs_checked`                 | u64  | `>= 34` for full suite (`>= 2` minimal) |
| `min_wcag_contrast_ratio`             | f64  | `>= tolerances.min_wcag_contrast_ratio` (`4.5`) |
| `single_fullscreen_button_violations` | u64  | `== 0` |

`anomaly_error_count` includes all 11 `UiAnomalyRule` variants; the
`PaintedTextOverlap` rule contributes error findings when unshielded painted
text lines intersect in the same display-list layer.

### 3.2 `interaction_logic`

| Metric                                | Type | Pass Rule |
| :------------------------------------ | :--- | :-------- |
| `hover_invariance_violations`         | u64  | `== 0` (bit-exact `fg` and `border` across all 34 themes) |
| `route_pre_reveal_violations`         | u64  | `== 0` (hidden top/bottom chrome reveals on route switch) |
| `smooth_scroll_continuity_violations` | u64  | `== 0` |
| `scrollbar_grab_max_jump_px`          | f64  | `<= tolerances.max_scrollbar_grab_jump_px` (`0.001`) |
| `webview_frame0_native_dispatches`    | u64  | `== 0` (defer native attach on Frame 0 so half-sheet opens hitch-free) |
| `portal_pointer_move_max_rgb_drift`   | f64  | `== 0.0` (0 pixel color shift on translucent portal hover sweeps) |
| `boost_3d_dropout_count`              | u64  | `== 0` (continuous 3D boost without key/particle dropouts) |
| `npc_3d_deadlock_count`               | u64  | `== 0` (zero NPC wall-stuck or deadlock stalls) |

### 3.3 `perf_non_regression`

| Metric                     | Type | Pass Rule |
| :------------------------- | :--- | :-------- |
| `frame_latency_p50_ms`     | f64  | Measured `> 0.0`, `<= baseline * (1 + latency_regression_pct / 100)` |
| `frame_latency_p95_ms`     | f64  | Measured `> 0.0`, `<= baseline * (1 + latency_regression_pct / 100)` |
| `frame_latency_p99_ms`     | f64  | Measured `> 0.0`, `<= baseline * (1 + latency_regression_pct / 100)` |
| `cold_ttff_ms`             | f64  | Measured `> 0.0`, `<= baseline * (1 + latency_regression_pct / 100)` |
| `steady_state_alloc_count` | u64  | Measured `<= tolerances.max_steady_state_allocs` (`0`) |
| `idle_live_fps`            | f64  | Measured `<= tolerances.max_idle_fps` (`0.0`) |
| `idle_present_fps`         | f64  | Measured `<= tolerances.max_idle_fps` (`0.0`) |
| `idle_redraw_count`        | u64  | Measured `== 0` |
| `idle_cpu_percent`         | f64  | Live-only (`unobservable` allowed in `headless_cpu`); when measured `<= tolerances.max_idle_cpu_percent` (`1.0`) |

### 3.4 `visual_quality`

| Metric                         | Type | Pass Rule |
| :----------------------------- | :--- | :-------- |
| `hidpi_sharpness_score`        | f64  | Measured `>= min_hidpi_sharpness_score` and drop vs baseline `<= max_sharpness_drop_pct` (`5.0%`) |
| `wcag_contrast_floor`          | f64  | Measured `>= tolerances.min_wcag_contrast_ratio` (`4.5`) |
| `temporal_3d_flicker_variance` | f64  | Measured `<= tolerances.max_temporal_3d_flicker_variance` (`1.5`) |
| `reference_ssim`               | f64  | Measured in `[0.0, 1.0]`, `>= tolerances.min_reference_ssim` (`0.99`) |
| `reference_psnr_db`            | f64  | Measured finite `>= tolerances.min_reference_psnr_db` (`40.0`) |
| `gpu_validation_errors`        | u64  | Live-only (`unobservable` allowed in `headless_cpu`); when measured MUST be `== 0` |
| `console_errors`               | u64  | Live-only (`unobservable` allowed in `headless_cpu`); when measured MUST be `== 0` |

## 4. Versioned Baseline Schema (`euv-verify-baseline/v1`)

Stored at `benchmarks/observability/baselines/v1.json` and populated exclusively from real benchmark executions:

```json
{
  "schema_version": "euv-verify-baseline/v1",
  "recorded_commit": "<git-sha>",
  "recorded_platform": "macos-aarch64",
  "recorded_profile": "release",
  "recorded_at_utc": "2026-12-05T00:00:00Z",
  "tolerances": {
    "latency_regression_pct": 5.0,
    "max_steady_state_allocs": 0,
    "min_wcag_contrast_ratio": 4.5,
    "min_hidpi_sharpness_score": 10.0,
    "max_sharpness_drop_pct": 5.0,
    "max_temporal_3d_flicker_variance": 1.5,
    "min_reference_ssim": 0.99,
    "min_reference_psnr_db": 40.0,
    "max_scrollbar_grab_jump_px": 0.001,
    "max_idle_fps": 0.0,
    "max_idle_cpu_percent": 1.0
  },
  "metrics": {
    "frame_latency_p50_ms": 0.0,
    "frame_latency_p95_ms": 0.0,
    "frame_latency_p99_ms": 0.0,
    "cold_ttff_ms": 0.0,
    "hidpi_sharpness_score": 0.0,
    "wcag_contrast_floor": 4.5,
    "temporal_3d_flicker_variance": 0.0,
    "reference_ssim": 1.0,
    "reference_psnr_db": 100.0
  }
}
```

(Baseline `metrics` in the repository MUST hold real positive measured timings/scores, never placeholder zeros.)

## 5. Runtime APIs, feature gates, and panic forensics

`default = []` for `euv-core`, `euv`, `euv-automation`, and `euv-showcase`. `euv-cli` defaults to `update-server` and depends on `euv-automation` with `devtools` enabled. The semantic feature controls diagnostic transports and hot-path runtime breadcrumbs; it does **not** gate the pure-Rust protocol APIs.

### Available without `devtools`

- `dispatch_ai_protocol_json(app: Option<&mut App>, hooks: Option<&AiAppHooks>, request_json: &str) -> String`
- `dispatch_headless_ai_protocol_json(request_json: &str) -> String`
- `run_live_verify_protocol(&mut App, VerifySuiteFilter, Option<&AiAppHooks>)`
- `run_headless_verify_protocol(&VerifyRunConfig)`
- `AiSchemaProtocol`, `AiAppHooks`, display/event/telemetry/panic capture and baseline APIs
- `install_panic_forensics_hook()` and the panic-record query/drain APIs

The dispatcher accepts `verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`, and `dispatch_action`. Call it directly for terminal, headless, or embedded use; a live `App` is optional.

### Debug/`devtools` transports

Native HTTP `DevAutomationBridge`, native C-ABI `euv_ai_protocol_dispatch_json` / `euv_ai_protocol_free_string`, and WASM `install_wasm_ai_protocol_bridge` / `window.__euvAiProtocol` use `#[cfg(any(debug_assertions, feature = "devtools"))]` plus their target gates. Debug builds compile them automatically. A default release build uses the no-bridge/stub path; the zero-sized stub type is not evidence of zero call overhead or zero binary size.

Hot-path `update_runtime_context` and `record_runtime_breadcrumb` use direct `#[cfg(any(debug_assertions, feature = "devtools"))]` and complementary production blocks inside `euv-core`. Business code calls them normally. The WASM bridge entry point is `install_wasm_ai_protocol_bridge`.

The five normalized protocol channels are `verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, and `panic_forensics`. The bridge serves them under `/euv/*`; pure-Rust callers use the dispatcher and capture APIs. `dispatch_action` is a sixth dispatcher operation, not a sixth normalized report channel.

### Cold-path panic hook

`install_panic_forensics_hook()` is always active and idempotent. On native it uses `std::backtrace::Backtrace::force_capture()`; on WASM it uses JS `Error().stack` via `js_sys`. It records message/payload, source location, thread metadata, runtime context when enabled, and emits `[EUV_PANIC_FORENSICS_JSON]` to stderr/Console/`logcat`/HiLog. `EUV_PANIC_REPORT_PATH` enables file output; WASM also exposes `window.__euvLastPanicForensics`. Never swallow a panic without preserving its diagnostics.

## 6. Release marker checks

`./scripts/test/e2e-all.sh` Stage 4 builds `euv-showcase` as a native binary and WASM library in debug and default release. It requires at least one diagnostic marker in each debug artifact, zero matches in each default-release artifact, and at least one `EUV_PANIC_FORENSICS_JSON` marker in each release artifact.

The scanned pattern covers AI schema/verify/display/event/telemetry and bridge names. Pure-Rust protocol APIs are not `devtools`-gated and can retain protocol strings when linked, so this result is specific to the produced `euv-showcase` artifacts. Stage 4 does not build `--release --features devtools`, measure binary size or call overhead, or inspect every distribution archive. Inspect each packaging workflow separately; never claim universal zero overhead from this scan.
