# euv-automation public API

Source: `automation/src/` at `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` /
`0.57.0`. Curated API, not an exhaustive rustdoc dump. Names/signatures were
checked in source; live device and cross-platform behavior require the intended
target/device.

The crate root glob-re-exports `anomaly`, `dev_gate`, `driver`, `e2e`,
`fixture`, `schema`, `selector`, `verify_protocol`, and `serde_json::Value`.
`default = []`; `devtools = ["euv/devtools"]`.

## Feature gates

The native live HTTP bridge is compiled under
`#[cfg(all(feature = "devtools", not(target_arch = "wasm32")))]`. Release
without `devtools` and `wasm32` use the zero-sized no-op `DevAutomationBridge`
stub; this is **feature-based, not `debug_assertions`-based**. A debug build
without `--features devtools` also gets the stub.

`verify_protocol` adds a separate wasm bridge installed only when both
`target_arch = "wasm32"` and `feature = "devtools"` are active. Other automation
library APIs (schema, driver, anomaly, E2E, protocol runner) remain available
without `devtools`; live hooks/bridges are the gated part.

## AI Schema v1/v2

`AI_SCHEMA_PROTOCOL_VERSION = "euv.ai.schema.v1"` and
`AI_SCHEMA_V2_PROTOCOL_VERSION = "euv.ai.schema.v2"` coexist.

- `AiSchemaProtocol::{snapshot,snapshot_with_hooks,snapshot_v2,logical_tree,
  paint_tree,query_nodes_projected,query_subtree,check_actionable,
  capture_same_frame,hit_test_at,execute_batch,handle,handle_with_hooks,
  handle_json,handle_json_with_hooks,handle_uri_with_hooks}`.
- V2 support types: `AiDeltaTracker`, `AiActionabilityReport`,
  `AiSameFrameCapture`, `AiBatchReport`, `AiLogicalNode`, `AiPaintNode`.
- Snapshot/query types: `AiRuntimeSnapshot`, `AiLayoutNode`,
  `AiWindowInfo`, `AiPerfInfo`, `AiReactiveInfo`, `AiA11yNode`,
  `AiStyleSummary`, `AiHitTestResult`, `AiAppHooks`, `AiSchemaRequest`,
  `AiSchemaResponse`.
- `AiSchemaProtocol::accessibility_tree(&App)` and
  `snapshot_pretty_json(&App)` are convenience entry points.
- `UiSelector::{text,text_contains,placeholder,input_value,a11y_label,role,
  kind,test_id,stable_key,component_key,row_key,nth,matches_node}`.
- `UiAutomator` wraps `&mut App` with query/action/assertion/script operations,
  including `capture_same_frame`, `run_script`, `step_game`, `scroll`,
  `resize`, `assert_visible`, `assert_text_equals`, and
  `assert_no_horizontal_overflow`.

## Native dev bridge

`DevAutomationBridge` exposes `is_enabled`, `start`, `start_read_only`,
`start_with_capacity`, `with_hooks`, `bound_address`, `poll`, and
`poll_budgeted`. All of these methods exist in both implementations;
`start_read_only` and `start_with_capacity` are not native-only. Native builds
with `devtools` start a live bridge. When `devtools` is absent or the target is
`wasm32`, these constructors return the zero-sized no-op stub, ignore their
arguments, report `is_enabled() == false` and `bound_address() == None`, and
make polls return `0`. `DevBridgeCapability` and `DevBridgeSession` model access
policy.

Public constants include `DEV_AI_INSPECTOR_ADDR = "127.0.0.1:4174"`,
`DEV_BRIDGE_QUEUE_CAPACITY = 16`, `DEV_BRIDGE_DEFAULT_BUDGET_US = 2_000`,
`DEV_BRIDGE_HEADER_SESSION_TOKEN = "x-euv-session-token"`, and structured
backpressure/auth error codes. The native `devtools` bridge uses a resident
worker, bounded UI command queue, latest-frame observation coalescing, optional
session tokens, and read-only-by-default action policy; `start_read_only`
enables that policy explicitly (ordinary `start`/`start_with_capacity` do
not). Verify security behavior on the target before exposing it beyond
localhost.

## Anomaly auditor

`UiAnomalyAuditor`, `UiAnomalyAuditConfig`, `UiAnomalyFinding`,
`UiAnomalyReport`, `UiAnomalyRule`, and `UiAnomalySeverity` implement layout and
interaction auditing. The rules include nested inset, contrast floor, sibling
overlap, safe-area collision, clipped/overflowing content, edge protrusion,
control-height parity, scroll chaining/traps, reactive render coherency,
dual-scroll regions, and display-list z-order.

## E2E record/replay

The `euv.ui-e2e.v1` contract is public through `UiE2eFlowV1`, `UiE2eStepV1`,
`UiE2eStepResultV1`, `UiE2eResultV1`, `UiE2eRecorder`, `UiE2eReplayer`,
`UiE2eVerdict`, and `UiE2ePlatformAdapter`. Adapters include
`HeadlessE2eAdapter`, `DeclaredPlatformAdapter`, `TerminalCliPipeAdapter`,
and `TerminalTuiGridAdapter`; `UiE2eHtmlReport` renders results.
`LivePlatformAiSession` and `AiCrossPlatformParityVerifier` support live and
cross-platform runs. Locator migration helpers validate assertion preservation.
Unsupported/blocked/retired runs are reported as such rather than converted
into graphical passes.

## EuvVerifyProtocol v1

Public schema constants include `VERIFY_PROTOCOL_SCHEMA_V1 =
"euv-verify-protocol/v1"`, `VERIFY_BASELINE_SCHEMA_V1`, event-trace,
panic-forensics, display-snapshot and runtime-telemetry schema identifiers.

- Run: `VerifyRunConfig`, `VerifySuiteFilter`,
  `run_headless_verify_protocol(&VerifyRunConfig) -> VerifyProtocolReportV1`,
  `run_live_verify_protocol`, `dispatch_ai_protocol_json`,
  `dispatch_headless_ai_protocol_json`, `install_wasm_ai_protocol_bridge`,
  `euv_ai_protocol_dispatch_json`.
- Reports: `VerifyProtocolReportV1`, `VerifySuitesReport`,
  `UiConsistencySuiteReport`, `InteractionLogicSuiteReport`,
  `PerfNonRegressionSuiteReport`, `VisualQualitySuiteReport`,
  `VerifyFailure`, `VerifyVerdict`, `VerifySuiteStatus`,
  `VerifySeverity`, `VerifyExecutionMode`.
- Channels: `VerifyDisplaySnapshotV1`, `VerifyEventTraceV1`,
  `VerifyRuntimeTelemetryV1`, `VerifyPanicForensicsReportV1`; capture helpers
  are `capture_display_snapshot`, `capture_event_trace`,
  `capture_runtime_telemetry`, and `capture_panic_forensics_report`.
- Baselines: `VerifyBaselineV1`, `VerifyBaselineMetrics`,
  `VerifyBaselineTolerances`, `evaluate_against_baseline`,
  `apply_baseline_evaluation`, `validate_verify_report_structure`.
- Metrics use `MeasuredValue<T>` so unobservable slots are not fabricated as
  zero. `VerifyCountingAllocator` / `VerifyAllocGuard` support measured
  allocation runs; `is_verify_allocator_installed` reports installation.
- Pixel helpers: `compute_framebuffer_sharpness` and
  `compute_rgba_ssim_psnr`.

The CLI wrapper is `euv verify`; see [CLI](api-cli.md) and
[Protocol Schema](protocol-schema.md) for gates and report interpretation.
