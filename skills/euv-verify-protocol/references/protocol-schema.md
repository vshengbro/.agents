# Euv Verify Protocol v1 Schema and Runtime Bridge Reference

Authoritative contract for `euv-verify-protocol/v1`, `euv-verify-baseline/v1`, the five AI-first normalized runtime observability endpoints gated by the semantic Cargo feature `devtools` (`default = []`), encapsulated macro isolation inside `euv-core` and `euv-automation`, always-active cold-path panic forensics, and release-only CI artifact enforcement.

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

Stored at `performance/observability/baselines/v1.json` and populated exclusively from real benchmark executions:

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

## 5. Five Normalized Runtime Protocol Channels (`devtools` Feature Bridge; Always-Active Cold-Path Panic Hook)

### Debug-Auto `devtools` Gate (`default = []` Everywhere)

All AI runtime introspection, automation bridges, and test hooks are gated behind `#[cfg(any(debug_assertions, feature = "devtools"))]` (active automatically in debug builds on Native + WASM, opt-in via `--features devtools` in `--release` for `euv-cli` `euv verify`, and **NEVER** enabled in `default` features):

- `core/Cargo.toml`: `devtools = []`
- `Cargo.toml` (root `euv` facade): `devtools = ["euv-core/devtools"]`
- `automation/Cargo.toml`: `devtools = ["euv/devtools"]`
- `example/Cargo.toml`: `devtools = ["euv/devtools", "euv-automation/devtools"]`
- `cli/Cargo.toml`: enables `euv-automation/devtools` (standalone developer CLI tool running `euv verify`)

### Compile-Time Macro Isolation Encapsulated Inside Framework Internals (`euv-core` / `euv-automation`)

All `devtools` vs production code separation MUST use the canonical zero-cost compile-time macros exported by `euv-core` / `euv`, **encapsulated inside framework and component internals** so business/app code stays 100% normal with **zero `#[cfg(feature = "devtools")]` or `#[cfg(debug_assertions)]` boilerplate**:

- `euv_devtools_only! { ... }` — statement/block form expanding ONLY under `#[cfg(any(debug_assertions, feature = "devtools"))]` (zero-cost `{}` in default `--release`).
- `euv_devtools_only_items! { ... }` — item form annotating every item with `#[cfg(any(debug_assertions, feature = "devtools"))]` (zero tokens in default `--release`).
- `euv_prod_only! { ... }` / `euv_prod_only_items! { ... }` — expands ONLY under `#[cfg(not(any(debug_assertions, feature = "devtools")))]`.
- `euv_devtools_or_prod! { devtools => { ... }, prod => { ... } }` — compile-time dual-branch expression macro.

**Zero-Boilerplate Encapsulation Contract**:

- Business/app code (`example/src/`, user apps) calls normal framework APIs where needed (`DevAutomationBridge::start(...)`, `with_hooks(...)`, `poll(...)`, `update_runtime_context(...)`, `record_runtime_breadcrumb(...)`, `install_web_ai_protocol(...)`) without scattering manual `#[cfg(feature = "devtools")]` or `#[cfg(debug_assertions)]` blocks across pages or app startup.
- Inside `euv-core` (`panic_forensics`), `update_runtime_context(...)` and `record_runtime_breadcrumb(...)` wrap their bodies in `euv_devtools_only! { ... }` so default builds compile them away to `()` (**`0` mutex locks, `0` allocs, `0` instructions**).
- Inside `euv-automation` (`dev_gate/` / `verify_protocol/`), `DevAutomationBridge`, `AiAppHooks`, `AiSchemaProtocol`, `dispatch_ai_protocol_json`, `euv_ai_protocol_dispatch_json`, and `window.__euvAiProtocol` internally use `euv_devtools_only_items!` / `euv_devtools_or_prod!`:
  - **With `--features devtools`** (works in BOTH debug AND fast `--release --features devtools`): full all-platform 5-channel AI runtime & verification protocol across Desktop, Web/WASM, Mobile, HarmonyOS, and Terminal.
  - **Without `devtools`** (default builds & ALL production `--release` builds): collapses to **`0`-byte ZSTs & empty no-op methods** -> **EXACTLY `0` bytes and `0` runtime overhead** of AI/automation/verify code.

### All-Platform Transport & Five Channels (`#[cfg(feature = "devtools")]`)

A single transport-agnostic pure-Rust dispatcher `dispatch_ai_protocol_json(request_json: &str) -> String` (supporting `verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`, and `dispatch_action`) compiles cleanly across all targets (`macos-arm64`, `x86_64-pc-windows-gnu`, `aarch64-unknown-linux-gnu`, `wasm32-unknown-unknown`, `aarch64-apple-ios`, `aarch64-linux-android`, HarmonyOS, Wearables, and Terminal) under `#[cfg(feature = "devtools")]`.

- **Cold-Path Panic Forensics (`install_panic_forensics_hook()`)** remain ALWAYS active in both default release and `devtools` builds on every platform with **`0` hot-path locks/allocs** (executes ONLY if a panic actually fires, preserving full forced stack backtrace + exact error message/payload + `file:line:col` + thread info; hot-path breadcrumb recording compiles away to `()` in default builds via internal `euv_devtools_only!`).

1. **`verify_protocol`** (`GET/POST /euv/verify-protocol`, `--features devtools`, `schema_version: "euv-verify-protocol/v1"`, optional `?suite=all|ui|interaction|perf|visual|3d`): executes the protocol suite inside the live `devtools` process and returns `VerifyProtocolReportV1`, writing diagnostic PNG artifacts ONLY when a rule fails.
2. **`display_snapshot`** (`GET /euv/display-snapshot`, `--features devtools`, `schema_version: "euv-display-snapshot/v1"`):
   - Top-level fields: `schema_version`, `frame_id`, `scene_revision`, `viewport_width`, `viewport_height`, `scale_factor`, `node_count`, `nodes`, `display_command_count`, `display_commands`, `anomaly_error_count`, `anomaly_warning_count`.
   - `nodes[]`: `node_id`, `kind`, `role`, `label`, `bounds`, `clipped_bounds`, `z_index`, `opacity`, `bg_rgba`, `fg_rgba`, `wcag_contrast`, `scroll_offset_x`, `scroll_offset_y`, `visible`.
   - `display_commands[]`: `index`, `kind`, `bounds`, `text_preview`, `blur_radius`.
3. **`event_trace`** (`GET /euv/event-trace`, `--features devtools`, `schema_version: "euv-event-trace/v1"`):
   - Top-level fields: `schema_version`, `frame_seq`, `active_route`, `is_idle`, `reactive_node_count`, `event_count`, `events`.
   - `events[]`: `seq`, `kind`, `detail`, `frame_seq`.
4. **`runtime_telemetry`** (`GET /euv/runtime-telemetry`, `--features devtools`, `schema_version: "euv-runtime-telemetry/v1"`):
   - Top-level fields: `schema_version`, `frame_id`, `layout_ms`, `paint_ms`, `gpu_ms`, `present_ms`, `live_fps`, `present_fps`, `is_idle`, `steady_state_alloc_count`, `layout_nodes`, `draw_commands`, `pixels_shaded`, `gpu_validation_errors`, `console_errors` (timings, allocation counts, and error counts encoded as `MeasuredValue<T>`).
5. **`panic_forensics`** (live query `GET /euv/panic-forensics` is `--features devtools`; cold-path `install_panic_forensics_hook()` runs on panic in both default release and `devtools` builds, `schema_version: "euv-panic-forensics/v1"`):
   - Top-level fields: `schema_version`, `panic_count`, `records`.
   - `records[]` (`PanicForensicsRecord`): `timestamp_utc`, `message`, `location_file`, `location_line`, `location_col`, `thread_name`, `backtrace_frames`, `raw_backtrace`, `runtime_context`.
   - `runtime_context` (`PanicRuntimeContext`): populated from `devtools`-gated breadcrumbs (`active_route`, `viewport_width`, `viewport_height`, `scale_factor`, `theme`, `active_overlays`, `frame_seq`, `recent_breadcrumbs`); zero hot-path locks/allocs in default builds.

## 6. All-Platform Transport, Panic Forensics & Release CI Matrix

| Platform Group | `devtools` AI Runtime Transport (`--features devtools`; `0` bytes in default `--release`) | Cold-Path Panic Forensics (Always Active, `0` Hot-Path Locks/Allocs) |
| :------------- | :---------------------------------------------------------------------------------------- | :------------------------------------------------------------------- |
| **Desktop** (macOS, Windows, Linux) | `DevAutomationBridge` HTTP `/euv/*` (`euv verify --live-url`) + `euv_ai_protocol_dispatch_json` C-ABI | On panic only: `Backtrace::force_capture()` -> global ring + `[EUV_PANIC_FORENSICS_JSON]` stderr + `EUV_PANIC_REPORT_PATH` |
| **Mobile & HarmonyOS** (iOS/iPadOS/watchOS, Android via `adb forward`, HarmonyOS) | `DevAutomationBridge` loopback HTTP `/euv/*` + C-ABI `euv_ai_protocol_dispatch_json` (Swift/ObjC, JNI, NAPI) | On panic only: `Backtrace::force_capture()` -> global ring + `[EUV_PANIC_FORENSICS_JSON]` to Console/`logcat`/HiLog + `EUV_PANIC_REPORT_PATH` |
| **Web (`wasm32`)** | `wasm_bindgen` `window.__euvAiProtocol` (`invoke`, `verifyProtocol`, `displaySnapshot`, `eventTrace`, `runtimeTelemetry`, `panicForensics`, `dispatchAction`) | On panic only: JS `Error().stack` via `js_sys` -> global ring + `window.__euvLastPanicForensics` + `web_sys::console::error_1("[EUV_PANIC_FORENSICS_JSON] ...")` |
| **Terminal (TUI/CLI)** | `euv verify` + `dispatch_ai_protocol_json` | On panic only: clean terminal restore + `Backtrace::force_capture()` -> global ring + `[EUV_PANIC_FORENSICS_JSON]` stderr + `EUV_PANIC_REPORT_PATH` |

### Core Panic Forensics & Release Strip Contract (`euv_core` / `euv`)

Exported functions: `install_panic_forensics_hook()`, `latest_panic_forensics()`, `all_panic_forensics()`, `drain_panic_forensics()`, `record_runtime_breadcrumb(...)`, and `update_runtime_context(...)`.

- `install_panic_forensics_hook()` stays ALWAYS active in both default release and `devtools` builds with **`0` hot-path locks/allocs** (executes ONLY if a panic actually fires), is idempotent, chains any previous panic hook cleanly, and captures forced stack traces unconditionally via `std::backtrace::Backtrace::force_capture()` on native (even when `RUST_BACKTRACE` is unset) and JS `Error().stack` via `js_sys` on `wasm32`, along with exact error message/payload, `file:line:col`, and thread info.
- Hot-path context and breadcrumb recording (`record_runtime_breadcrumb`, `update_runtime_context`) wraps its body internally in `euv_devtools_only! { ... }` (`#[cfg(feature = "devtools")]`) inside `euv-core`, so business/app code calls them normally with zero `#[cfg]` clutter while default builds compile them away to `()` (**`0` mutex locks, `0` allocs, `0` instructions**).
- **Strict Zero-Byte Default `--release` Strip & Release-Only CI Artifacts**: `./scripts/test/e2e-all.sh` Stage 4 and CI strip checks MUST verify both: `cargo build --features devtools -p euv-example` contains AI runtime protocol markers (`>= 1`), and default `cargo build --release -p euv-example` (WITHOUT `devtools`) contains **EXACTLY `0` matches** for ALL AI/devtools/automation/verify markers (`euv.ai.schema.v1`, `euv-verify-protocol`, `euv-display-snapshot`, `euv-event-trace`, `euv-runtime-telemetry`, `__euvAiProtocol`, `euv_ai_protocol_dispatch`) while `EUV_PANIC_FORENSICS_JSON` remains active on the cold panic path. ALL packaged CI build artifacts (Desktop Linux/macOS/Windows, Web/WASM, GitHub Pages, Android APK, iOS, HarmonyOS, and GitHub Release assets) MUST be compiled strictly as `--release` packages with `devtools` OFF (never distributing `cli-fast` host helpers as release assets).
