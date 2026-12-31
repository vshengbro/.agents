# `euv-automation` public API

Source: `automation/src/` (`DevAutomationBridge` / `UiE2eReplayer` `set_*`
setters synced to `313a8420fd492b6f8ded6ea708192f53ad5b3fd9` / `0.78.8`;
initial API inventory captured at `20c2fc9169a8c323ad95b8e59e37413ae94c8b3f` /
`0.73.27`). Curated API, not an exhaustive rustdoc dump. Names/signatures were
checked in source. Live device and cross-platform behavior require
the intended target/device.

The crate root glob-re-exports `anomaly`, `dev_gate`, `driver`, `e2e`,
`fixture`, `schema`, `selector`, `verify_protocol`, and `serde_json::Value`.
`default = []`; `devtools = ["euv/devtools"]`.

## Feature and target gates

The native live HTTP bridge is compiled under
`#[cfg(all(any(debug_assertions, feature = "devtools"), not(target_arch = "wasm32")))]`.
A debug build therefore compiles it without an explicit feature; a default
release build without `devtools` uses the zero-sized stub type. The wasm32 JS
bridge is separately gated by
`#[cfg(all(target_arch = "wasm32", any(debug_assertions, feature = "devtools")))]`.
The native C-ABI functions `euv_ai_protocol_dispatch_json` and
`euv_ai_protocol_free_string` use the same native debug/`devtools` gate.

Schema, driver, anomaly, E2E, fixture, pure-Rust dispatcher, live/headless
protocol runners, and display/event/telemetry/panic capture APIs remain
available without `devtools`. The gated parts are the native HTTP bridge,
native C-ABI entry points, and WASM JS bridge. A zero-sized stub describes the
release bridge type's layout only; it does not prove zero call overhead or a
zero-byte binary.

## AI Schema v1/v2

`AI_SCHEMA_PROTOCOL_VERSION = "euv.ai.schema.v1"` and
`AI_SCHEMA_V2_PROTOCOL_VERSION = "euv.ai.schema.v2"` coexist.
`AI_SCHEMA_JSON_SPEC` is the public machine-readable schema.

`AiSchemaProtocol` entry points include:

- `snapshot(&App, bool)`, `snapshot_with_hooks(&App, bool, Option<&AiAppHooks>)`,
  `snapshot_v2(&App, bool, Option<&AiAppHooks>)`, and
  `compact_snapshot(&App, Option<&AiAppHooks>, &mut AiCompactTracker, Option<u64>, usize, bool) -> AiCompactSnapshot`
  (also exposed via `AiSchemaRequest::CompactSnapshot`, serde alias
  `"compact_snapshot"`, with `diff_since_seq`, `max_nodes`, and `include_refs`).
- `logical_tree(&App)`, `paint_tree(&App)`, `query_nodes_projected`,
  `query_subtree`, `check_actionable`, `capture_same_frame`, and `hit_test_at`.
- `handle(&mut App, AiSchemaRequest)`, `handle_with_hooks`,
  `handle_with_hooks_and_delta`, `handle_json`, `handle_json_with_hooks`,
  `parse_protocol_uri`, and `handle_uri_with_hooks`.
- `accessibility_tree(&App)`, `snapshot_pretty_json`,
  `snapshot_pretty_json_with_hooks`, `execute_batch`, and `read_config`.

V2 support types include `AiDeltaTracker`, `AiCompactTracker` (`capture`,
`resolve_ref`), `AiCompactNode` (stable short refs `e1..`),
`AiCompactSnapshot` (`is_diff`, `requires_full_snapshot`, `truncated`,
`remaining_count`, `~/+/-` semantic-diff lines), `AiActionabilityReport`,
`AiSameFrameCapture`, `AiLogicalNode`, `AiPaintNode`, `AiLayoutState`,
`AiCaptureSource`, `AiRedactedRegion`, `AiRevisionDelta`, and
`AiSubtreeResult`. Snapshot/query types include `AiRuntimeSnapshot`,
`AiLayoutNode`, `AiWindowInfo`, `AiPerfInfo`, `AiReactiveInfo`, `AiA11yNode`,
`AiStyleSummary`, `AiHitTestResult`, `AiAppHooks`, `AiSchemaRequest`,
`AiSchemaResponse`, and `AiBatchReport`.

Minimal JSON request (not compiled; JSON shape checked against serde definitions):

```json
{"op":"QueryNodes","selector":{"type":"ByTestId","value":"orders.list"}}
```

```json
{"op":"ExecuteAction","action":{"kind":"Click","selector":{"type":"ByTestId","value":"orders.editor.save"}}}
```

`UiSelector` variants are `ByText`, `ByTextContains`, `ByPlaceholder`,
`ByInputValue`, `ByA11yLabel`, `ByRole`, `ByKind`, `ByNodeIndex`, `ByTestId`,
`ByStableKey`, `ByComponentKey`, `ByRowKey`, `Interactive`, `Nth`, and `All`.
Convenience constructors include `text`, `text_contains`, `placeholder`,
`input_value`, `a11y_label`, `role`, `kind`, `test_id`, `stable_key`,
`component_key`, `row_key`, `nth`, and `matches_node`.

`UiAutomator<'a>` wraps `&mut App` with query/action/assertion/script operations:
`step`, `query`, `query_all`, `exists`, `wait_until`, `hover`, `click`,
`click_at`, `double_click`, `focus`, `type_text`, `clear_input`, `drag`,
`drag_points`, `gesture`, `step_frames`, `step_game`, `set_fps_limit`,
`press_key`, `press_key_name`, `scroll`, `resize`, `assert_visible`,
`assert_not_visible`, `assert_text_equals`, `assert_no_horizontal_overflow`,
`assert_no_text_overlap`, `audit_ui_anomalies`, `assert_no_ui_anomalies`,
`assert_no_ui_anomalies_strict`, `assert_update_no_ghost_diff`,
`audit_scroll_chaining`, `audit_click_repaints`, `audit_selector_click_repaints`,
`audit_display_list_z_order`, `capture_same_frame`, and `run_script`.

## Native dev bridge

`DevAutomationBridge` exposes `is_enabled`, `start`, `start_read_only`,
`start_with_capacity`, `set_hooks`, `set_hooks_builder`,
`set_read_only_default`, `set_app_scope`, `set_session_clock`,
`issue_session`, `revoke_session`, `publish_observation`,
`consume_observation`, `consume_compact_observation`, `bound_address`,
`requests_served`,
`backpressure_rejected`, `auth_rejected`, `poll`, and `poll_budgeted`
(redundant `with_*` builders on `DevAutomationBridge` and `UiE2eReplayer` were
consolidated onto `set_*` setters in `0.78.8`).
All methods exist in both implementations. In the stub, constructors ignore
arguments, `is_enabled() == false`, `bound_address() == None`, and polls
return `0`.

Native `devtools`/debug builds use a resident worker, bounded UI command queue,
latest-frame observation coalescing, loopback-only binding, optional session
tokens, and read-only-by-default action policy. `start_read_only` enables that
policy explicitly; ordinary `start`/`start_with_capacity` do not.
`DevBridgeCapability` and `DevBridgeSession` model access policy.

Public constants include `DEV_AI_INSPECTOR_ADDR = "127.0.0.1:4174"`,
`DEV_BRIDGE_QUEUE_CAPACITY = 16`, `DEV_BRIDGE_DEFAULT_BUDGET_US = 2_000`,
`DEV_BRIDGE_HEADER_SESSION_TOKEN = "x-euv-session-token"`, and structured
backpressure/auth error codes. HTTP endpoints include `/schema`, `/snapshot`,
`/ai/snapshot`, `/ai/snapshot/v2`, `/ai/observation`, `/ai/query`, `/ai/action`,
`/ai/batch`, `/ai/e2e`, and the five `/euv/*` verification endpoints. `/snapshot`,
`/ai/snapshot`, `/ai/snapshot/v2`, and `/ai/observation` accept query parameters
`compact=true`, `diff_since_seq=<u64>`, `max_nodes=<usize>`, and
`include_refs=true` to return compact single-line summaries or `~/+/-` semantic
diffs.

## Anomaly auditor

`UiAnomalyAuditor`, `UiAnomalyAuditConfig`, `UiAnomalyFinding`,
`UiAnomalyReport`, `UiAnomalyRule`, and `UiAnomalySeverity` implement layout and
interaction auditing. `UI_ANOMALY_RULE_COUNT` is derived from `UiAnomalyRule::ALL.len()` (currently **19**):
`EdgeFlushInset`, `ClippedOrOverflowingContent`, `SafeAreaCollision`,
`SiblingOverlap`, `ContrastFloor`, `SiblingControlHeightParity`,
`ScrollTrapWithoutChaining`, `ReactiveRenderCoherency`,
`DisplayListZOrder`, `DualScrollRegion`, `PaintedTextOverlap`,
`ViewportHorizontalOverflow`, `RowControlAlignmentDrift`,
`TextNativeBoxOverflow`, `IdleLayoutJitter`, `ExcessiveBlankVoid`,
`StaleGhostPixels`, `OrphanInputActionButton`, and `InteriorBlankVoid`.

`UiAnomalyAuditConfig::with_painted_text_overlap(bool)` controls the new rule;
`ANOMALY_DEFAULT_PAINTED_TEXT_OVERLAP_TOLERANCE = 2.0` is the public default, and
`get_painted_text_overlap_tolerance()` exposes the configured value. `audit_painted_text_overlaps(display_list, region, scale, tolerance)`
uses native OS metrics, while `audit_painted_text_overlaps_with_mode(..., use_native)`
can match deterministic headless metrics. `audit_text_native_box_fit` reports
text whose native painted width exceeds its declared box.

`UiAnomalyReport` provides `is_clean`, `is_strictly_clean`, `has_rule`,
`findings_for_rule`, `assert_clean`, `assert_strictly_clean`,
`assert_clean_for`, `to_json`, and `summary`. Direct auditor entry points
include `audit_app`, `audit_scene_tree`, `audit_scroll_chaining`,
`audit_click_repaints`, `audit_text_not_occluded_by_later_fills`,
`audit_canvas_graphic_text_overlaps`, `audit_backdrop_blur_layering`,
`effective_background_color`, and `wcag_contrast_ratio`.

## E2E record/replay

The `euv.ui-e2e.v1` contract is public through `UiE2eFlowV1`, `UiE2eStepV1`,
`UiE2eStepOp`, `UiE2eLocator`, `UiE2eStepResultV1`, `UiE2eResultV1`,
`UiE2eRecorder`, `UiE2eReplayer`, `UiE2eVerdict`, and
`UiE2ePlatformAdapter`. Result schema is `euv.ui-e2e.result.v1`; locator
migration schema is `euv.ui-e2e.migration.v1`.

Adapters include `HeadlessE2eAdapter`, `DeclaredPlatformAdapter`,
`TerminalCliPipeAdapter`, and `TerminalTuiGridAdapter`; `UiE2eHtmlReport`
renders results. `LivePlatformAiSession` and
`AiCrossPlatformParityVerifier` support live and cross-platform runs.
Locator migration helpers validate assertion preservation. Unsupported,
blocked, retired, headless-only, and emulator runs retain their honest status
rather than becoming graphical passes.

The bundled `fixture` module exposes `OrderWorkspaceFixture`,
`OrderFixtureConfig`, `OrderStoreHandle`, `OrderRecord`, route/test-id
constants, and a happy-path E2E flow.

## EuvVerifyProtocol v1

Public schema constants include `VERIFY_PROTOCOL_SCHEMA_V1 =
"euv-verify-protocol/v1"`, `VERIFY_BASELINE_SCHEMA_V1`, event-trace,
panic-forensics, display-snapshot, and runtime-telemetry identifiers.

- Run: `VerifyRunConfig`, `VerifySuiteFilter`,
  `run_headless_verify_protocol(&VerifyRunConfig) -> VerifyProtocolReportV1`,
  `run_live_verify_protocol(&mut App, VerifySuiteFilter, Option<&AiAppHooks>)`,
  `dispatch_ai_protocol_json`, `dispatch_headless_ai_protocol_json`,
  `install_wasm_ai_protocol_bridge`, and the native C-ABI dispatcher. `VerifyRunConfig` exposes suite, commit, `fail_fast`, and `multi_viewport`; multi-viewport UI auditing uses the strict zero-warning config and seven canonical viewport cases.
- Reports: `VerifyProtocolReportV1`, `VerifySuitesReport`,
  `UiConsistencySuiteReport`, `InteractionLogicSuiteReport`,
  `PerfNonRegressionSuiteReport`, `VisualQualitySuiteReport`, `VerifyFailure`,
  `VerifyVerdict`, `VerifySuiteStatus`, `VerifySeverity`, and
  `VerifyExecutionMode`.
- Evidence: `VerifyDisplaySnapshotV1`, `VerifyEventTraceV1`,
  `VerifyRuntimeTelemetryV1`, `VerifyPanicForensicsReportV1`; capture helpers
  are `capture_display_snapshot`, `capture_event_trace`,
  `capture_runtime_telemetry`, and `capture_panic_forensics_report`.
- Baselines: `VerifyBaselineV1`, `VerifyBaselineMetrics`,
  `VerifyBaselineTolerances`, `evaluate_against_baseline`,
  `apply_baseline_evaluation`, and `validate_verify_report_structure`.
- Metrics use `MeasuredValue<T>` so unobservable slots carry a reason instead
  of a fabricated zero. `VerifyCountingAllocator` / `VerifyAllocGuard` support
  measured allocation runs; `is_verify_allocator_installed` reports installation.
- Pixel helpers: `compute_framebuffer_sharpness` and `compute_rgba_ssim_psnr`.

There are four suite payloads. The `3d` selector runs the 3D checks inside the
interaction and visual suites; it is not a fifth suite report.
`VerifyProtocolReportV1` stamps `verifier_version`, and
`PerfNonRegressionSuiteReport` records `idle_rss_bytes`,
`long_scroll_latency_p95_ms`, `soak_frames_completed`, `soak_live_node_drift`,
and `soak_latency_p95_ms` alongside matching `VerifyBaselineTolerances`
(`max_idle_rss_bytes`, `max_long_scroll_latency_p95_ms`, `min_soak_frames`,
`max_soak_latency_p95_ms`). In `headless_cpu` mode, OS idle CPU, OS idle RSS,
GPU validation errors, and console errors are truthfully `unobservable`.

Minimal dispatcher request:

```json
{"op":"verify_protocol","suite":"all","viewports":true,"fail_fast":false}
```

The CLI wrapper is `euv verify`; see [CLI](api-cli.md),
[Protocol Schema](protocol-schema.md) for gates and report interpretation,
and [Benchmarks](api-benchmarks.md) for baseline and validator commands.

Source evidence: `automation/src/anomaly/enum.rs` (`UiAnomalyRule`),
`automation/src/anomaly/struct.rs` (`UiAnomalyAuditConfig`, `UiAnomalyFinding`), and
`automation/src/anomaly/impl.rs` (`audit_painted_text_overlaps*`, `audit_text_native_box_fit`).
Exercise the anomaly tests with `cargo test -p euv-automation --lib --features devtools tests::anomaly::`.

## Live and visual checks

`AiSchemaRequest::VerifyProtocol` takes `suite`, `fail_fast` and `multi_viewport` (JSON request key `viewports`). Both flags default to false. Use `VerifyRunConfig::set_multi_viewport(true)` for the seven-viewport strict sweep. The headless runner serializes verification; do not re-enter it. Native live verification isolates the probe on a worker. Investigate `protocol.isolated_worker_failed` before trusting a live result. A native HTTP request needs one loopback `Host` and at most one allowed loopback HTTP(S) `Origin`; malformed or duplicate headers produce HTTP 403.

```text
pub fn evaluate_hidpi_visual_reference_probe() -> (f64, f64, bool);
pub fn evaluate_visual_reference_against_probe(reference: &Framebuffer, probe: &Framebuffer) -> (f64, f64, bool);
pub fn render_hidpi_visual_reference_framebuffer() -> Framebuffer;
pub fn run_live_verify_protocol_with_config(app: &mut App, config: &VerifyRunConfig, hooks: Option<&AiAppHooks>) -> VerifyProtocolReportV1;
```

Call `evaluate_hidpi_visual_reference_probe()` for `(ssim, psnr_db, passed)`. To compare your own probe, build the independent reference with `render_hidpi_visual_reference_framebuffer()`. Incompatible dimensions or pixel lengths return `(0.0, 0.0, false)`.
