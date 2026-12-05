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
4. **Encapsulated Macro-Isolated Dev-Only AI Runtime & Cold-Path Panic Forensics (All Platforms)**: Across every `euv` target platform (**macOS, Windows, Linux, Web/WASM, iOS/iPadOS/watchOS, Android, HarmonyOS, and Terminal**), encapsulate compile-time dev/release isolation macros (`euv_dev_only!`, `euv_dev_only_items!`, `euv_release_only!`, `euv_release_only_items!`, `euv_dev_or_release!`) **strictly inside `euv-core` and `euv-automation` framework/component internals** so business/app code calls normal APIs with **zero `#[cfg(debug_assertions)]` or macro boilerplate**:
   - **Strictly Dev-Only AI Introspection & Automation (`#[cfg(debug_assertions)]`)**: ALL AI runtime introspection (`display_snapshot`, `event_trace`, `runtime_telemetry`, live `verify_protocol`), `DevAutomationBridge`, `window.__euvAiProtocol`, `euv_ai_protocol_dispatch_json`, and automated test hooks run **strictly in dev mode (`#[cfg(debug_assertions)]`)** — framework internals collapse them to `0`-byte ZST no-ops in release, compiling out 100% of dev/AI code to **`0` bytes and `0` runtime overhead in ALL `--release` builds (including `--release --all-features`)**.
   - **Cold-Path Panic Forensics (`install_panic_forensics_hook()`)**: Active in both debug and release builds with **`0` hot-path locks/allocs** (executes ONLY when a panic actually fires), preserving an unconditional forced stack backtrace (`std::backtrace::Backtrace::force_capture()` on native even when `RUST_BACKTRACE` is unset; JS `Error().stack` via `js_sys` on `wasm32`), exact error message/payload, `file:line:col`, and thread info. Per-frame/per-event breadcrumb recording (`update_runtime_context`, `record_runtime_breadcrumb`) wraps its body internally in `euv_dev_only!` so callers use normal APIs while release builds compile it away to `()` (`0` locks/allocs/instructions). Never swallow panics silently across `catch_unwind`.
5. **Release-Only CI Build Artifacts & Zero-Byte Strip Gate**: ALL CI build artifacts (Desktop Linux/macOS/Windows, Web/WASM, GitHub Pages, Android APK, iOS, HarmonyOS, and GitHub Release assets) MUST be compiled strictly as `--release` packages with **`0` bytes of dev/AI/automation/verify code**, verified for BOTH `cargo build --release` and `cargo build --release --all-features` via `./scripts/test/e2e-all.sh` Stage 4 and CI strip checks.
6. **Global Skill Interlocks**: Apply `~/.agents/skills/euv`, `~/.agents/skills/euv-ui-standards`, `~/.agents/skills/rust-standards`, and `~/.agents/skills/git-standards` alongside this protocol.

## 2. Verification Protocol Architecture

### Two-Tier All-Platform Verification Flow

- **Tier 1 — Fast Local Headless Protocol (`< 15s`)**: `cargo run -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out <path>` executes real in-process `SceneTree`, `UiAnomalyAuditor`, 34-theme hover invariance, smooth-scroll, translucent portal pointer-move pixel diff, framebuffer sharpness/contrast/SSIM/PSNR, allocation, and frame-timing probes via the transport-agnostic `dispatch_ai_protocol_json(request_json)` engine, emitting a schema-validated `euv-verify-protocol/v1` JSON verdict.
- **Tier 2 — Live Cross-Platform Protocol Probe (`< 8s`/platform, Dev-Only)**: Strictly dev-mode only (`#[cfg(debug_assertions)]` via `euv_dev_only!` / `euv_dev_only_items!` / `euv_dev_or_release!`) across ALL targets — compiled out completely to **`0` bytes and `0` runtime overhead in ALL `--release` builds (including `--release --all-features`)**, capturing diagnostic PNGs ONLY on failure:
  - **Desktop (macOS/Windows/Linux) & Mobile Loopback (iOS/iPadOS/watchOS, Android via `adb forward`, HarmonyOS)**: `DevAutomationBridge` HTTP endpoints (`/euv/...`) via `euv verify --live-url <url>` plus C-ABI/FFI `euv_ai_protocol_dispatch_json` for Swift/ObjC, JNI, and NAPI hosts.
  - **Web (`wasm32`)**: Dev-only `wasm_bindgen` global `window.__euvAiProtocol` (`invoke`, `verifyProtocol`, `displaySnapshot`, `eventTrace`, `runtimeTelemetry`, `panicForensics`, `dispatchAction`); cold-path `install_panic_forensics_hook()` (debug + release, `0` hot-path overhead) writes `window.__euvLastPanicForensics` and `console.error("[EUV_PANIC_FORENSICS_JSON] ...")` only when a panic fires.
  - **Terminal (TUI/CLI)**: Identical dev-only `euv verify` and `dispatch_ai_protocol_json` path; cold-path panic hook restores terminal cleanly before emitting `[EUV_PANIC_FORENSICS_JSON]` to stderr.

### Five Normalized Runtime Protocol Channels (Dev-Only Live Bridge; Cold-Path Panic Hook in Release)

| Endpoint / Command  | Normalized JSON Payload | Primary AI Verification Scope |
| :------------------ | :---------------------- | :---------------------------- |
| `verify_protocol`   | `VerifyProtocolReportV1` | Dev-only (`#[cfg(debug_assertions)]`) live 4-suite verdict + baseline regression evaluation (`GET/POST /euv/verify-protocol`) |
| `display_snapshot`  | Scene & DisplayList JSON | Dev-only `SceneTree` rects, clips, z-index, opacity, resolved colors, WCAG contrast, scroll state, and `DisplayList` bounds |
| `event_trace`       | Bounded `UiEvent` Ring   | Dev-only chronological pointer/scroll/key/click/hover/focus/route/overlay/IME/idle events plus reactive state summary |
| `runtime_telemetry` | Frame & Engine Telemetry | Dev-only `layout_ms`, `paint_ms`, `gpu_ms`, `present_ms`, `live_fps`, `present_fps`, `is_idle`, allocs, GPU/3D/console errors |
| `panic_forensics`   | `PanicForensicsRecord[]` | Cold-path `install_panic_forensics_hook()` in debug & release (`0` hot-path locks/allocs; forced backtrace + error + location; dev-only breadcrumbs) |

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

- Pass criteria: command exit `0`, `verdict == "pass"`, all required suites `"pass"` with real `measured` values, `0` baseline regressions, `0` panic forensics errors, `0` dev/AI/automation markers in `--release` and `--release --all-features` binaries (`e2e-all.sh` Stage 4), strictly `--release` CI build artifacts, and zero stale diagnostic artifacts left in the workspace.
- When verifying live native/simulator builds, run Tier 2 `--live-url` against the debug build (`#[cfg(debug_assertions)]`), inspect failures directly from protocol JSON (`failures[].rule_id`, `expected`, `actual`, `route`, `diagnostic_artifact`), fix root causes, and re-run until exit `0`.
