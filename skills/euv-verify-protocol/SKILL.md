---
name: euv-verify-protocol
description: "Use when verifying euv changes via deterministic protocol suites, display snapshots, event traces, telemetry, panic forensics, or baseline regression gates. Excludes manual-only visual checks and unrelated projects."
license: MIT
---

# Euv AI-First Verification Protocol Standards

## Index

§1 Mandatory Rules · §2 Verification Protocol Architecture · §3 Verification & Delivery

## 1. Mandatory Rules

1. **AI-First Zero-Human-in-the-Loop Primary Truth**: Structured, deterministic runtime protocol data (`verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`) is the PRIMARY source of truth for all `euv` development, debugging, verification, and optimization. Screenshots are strictly fail-only auxiliary diagnostic evidence (`diagnostic_artifact` captured ONLY when a rule fails) — never the primary sign-off loop.
2. **Five Non-Regression Invariants (Every Code Change)**: No `euv` code change may land until real unit tests, stress benchmarks, and `euv-verify-protocol/v1` verdicts prove ALL five invariants:
   - **UI Consistency**: Theme tokens only, 34-theme WCAG `>= 4.5:1`, uniform icon-only ECharts-aligned fullscreen toggles, single-button game viewports, zero overlap/clipping/truncation, strict `BackdropBlur` Z-order below navbars, crisp unclipped luminous-light app icons.
   - **UI Logic Standards**: Pure `euv-ui` component assembly, pre-bound keyless `style!`, `.set(...)`/`.set_if_changed(...)` mutations, and full `~/.agents/skills/rust-standards` compliance.
   - **Interaction Consistency**: Bit-exact hover-invariant button text/borders across 34 themes, route-switch navbar pre-reveal, continuous smooth scrolling & `<= 0.001px` scrollbar grab stability, zero-hitch WebView Frame 0, `0` RGB drift/flicker on pointer moves across translucent portal lightboxes/overlays, zero-dropout continuous 3D boost, and zero 3D NPC deadlocks.
   - **Zero Performance Regression**: Versioned baseline gate (`performance/observability/baselines/v1.json`) enforcing real measured p50/p95/p99 frame latency (`<= +5%`), cold TTFF, `0` steady-state allocations, and real `Idle` (`0.0` live/present FPS, `0` idle redraws, `<= 1.0%` CPU on live probes).
   - **Zero Visual Quality Regression**: Real measured HiDPI sharpness (`<= 5%` drop, above floor), WCAG contrast floor (`>= 4.5:1`), 3D temporal anti-flicker variance (`<= 1.5`), SSIM (`>= 0.99`) / PSNR (`>= 40.0 dB`), `0` GPU validation errors, and `0` console errors.
3. **Strict Measurement Truthfulness (Zero Fake Zeros)**: Represent every metric as `MeasuredValue<T>` (`{"status": "measured", "value": <T>}` vs `{"status": "unobservable", "reason": "<non-empty>"}`). Never emit `0`, `0.0`, or `"pass"` for an unmeasured or unobservable metric; schema validators MUST reject missing suites, fake zeros, and unmeasured passes.
4. **All-Platform Parity & Always-Active Panic Forensics**: Every `euv` target platform (**macOS, Windows, Linux, Web/WASM, iOS/iPadOS/watchOS, Android, HarmonyOS, and Terminal**) MUST support both the 5-channel AI runtime protocol (`debug_assertions` or opt-in `ai-protocol` feature; default `--release` builds strip debug automation schemas to `0` bytes for `e2e-all.sh` Stage 4) AND **always-active lightweight panic forensics in debug and release builds**. Every panic MUST capture an unconditional forced stack backtrace (`std::backtrace::Backtrace::force_capture()` on native even when `RUST_BACKTRACE` is unset; JS `Error().stack` via `js_sys` on `wasm32`), exact payload/message, `file:line:col`, thread info, and zero-alloc live runtime breadcrumbs (active route, recent `UiEvent` ring, active overlays, theme/viewport/scale, frame sequence). Never swallow panics silently across `catch_unwind`.
5. **Global Skill Interlocks**: Apply `~/.agents/skills/euv`, `~/.agents/skills/euv-ui-standards`, `~/.agents/skills/rust-standards`, and `~/.agents/skills/git-standards` alongside this protocol.

## 2. Verification Protocol Architecture

### Two-Tier All-Platform Verification Flow

- **Tier 1 — Fast Local Headless Protocol (`< 15s`)**: `cargo run -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out <path>` executes real in-process `SceneTree`, `UiAnomalyAuditor`, 34-theme hover invariance, smooth-scroll, translucent portal pointer-move pixel diff, framebuffer sharpness/contrast/SSIM/PSNR, allocation, and frame-timing probes via the transport-agnostic `dispatch_ai_protocol_json(request_json)` engine, emitting a schema-validated `euv-verify-protocol/v1` JSON verdict.
- **Tier 2 — Live Cross-Platform Protocol Probe (`< 8s`/platform)**: Exposed across ALL targets when `debug_assertions` or `--features ai-protocol` is enabled (and stripped to `0` bytes in default `--release` production builds), capturing diagnostic PNGs ONLY on failure:
  - **Desktop (macOS/Windows/Linux) & Mobile Loopback (iOS/iPadOS/watchOS, Android via `adb forward`, HarmonyOS)**: `DevAutomationBridge` HTTP endpoints (`/euv/...`) via `euv verify --live-url <url>` plus C-ABI/FFI `euv_ai_protocol_dispatch_json` for Swift/ObjC, JNI, and NAPI hosts.
  - **Web (`wasm32`)**: `wasm_bindgen` global `window.__euvAiProtocol` (`invoke`, `verifyProtocol`, `displaySnapshot`, `eventTrace`, `runtimeTelemetry`, `panicForensics`, `dispatchAction`); always-active panic forensics also writes `window.__euvLastPanicForensics` and `console.error("[EUV_PANIC_FORENSICS_JSON] ...")`.
  - **Terminal (TUI/CLI)**: Identical `euv verify` and `dispatch_ai_protocol_json` path; restores terminal cleanly before emitting `[EUV_PANIC_FORENSICS_JSON]` to stderr.

### Five Normalized Runtime Protocol Channels (All Platforms)

| Endpoint / Command  | Normalized JSON Payload | Primary AI Verification Scope |
| :------------------ | :---------------------- | :---------------------------- |
| `verify_protocol`   | `VerifyProtocolReportV1` | End-to-end 4-suite verdict + baseline regression evaluation (`GET/POST /euv/verify-protocol`) |
| `display_snapshot`  | Scene & DisplayList JSON | Full `SceneTree` rects, clips, z-index, opacity, resolved colors, WCAG contrast, scroll state, and `DisplayList` bounds |
| `event_trace`       | Bounded `UiEvent` Ring   | Chronological pointer/scroll/key/click/hover/focus/route/overlay/IME/idle events plus reactive state summary |
| `runtime_telemetry` | Frame & Engine Telemetry | `layout_ms`, `paint_ms`, `gpu_ms`, `present_ms`, `live_fps`, `present_fps`, `is_idle`, allocs, GPU/3D/console errors |
| `panic_forensics`   | `PanicForensicsRecord[]` | Forced backtrace frames, payload, `file:line:col`, thread info, and live runtime scene breadcrumbs |

### Protocol Artifacts & Validator

- Full schema, suite metrics, baseline tolerances, and live endpoint contracts: [Protocol Schema Reference](references/protocol-schema.md)
- Standalone schema, truthfulness, and non-regression validator (`--self-test` verified): [Protocol Validator](scripts/validate_verify_protocol.py)

## 3. Verification & Delivery

```sh
cargo run -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --baseline performance/observability/baselines/v1.json /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --self-test
python3 performance/observability/scripts/validate_report.py --self-test
./scripts/test/e2e-all.sh
```

- Pass criteria: command exit `0`, `verdict == "pass"`, all required suites `"pass"` with real `measured` values, `0` baseline regressions, `0` panic forensics errors, and zero stale diagnostic artifacts left in the workspace.
- When verifying live native/simulator builds, run Tier 2 `--live-url` against the debug build, inspect failures directly from protocol JSON (`failures[].rule_id`, `expected`, `actual`, `route`, `diagnostic_artifact`), fix root causes, and re-run until exit `0`.
