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
4. **Debug-Auto `devtools` Gate, Encapsulated Macro Isolation & Cold-Path Panic Forensics (All Platforms)**: Across every `euv` target platform (**macOS, Windows, Linux, Web/WASM, iOS/iPadOS/watchOS, Android, HarmonyOS, and Terminal**), gate all AI runtime introspection, automation bridges, and test hooks behind `#[cfg(any(debug_assertions, feature = "devtools"))]` (`default = []` across `core/`, root `euv`, `automation/`, `example/`; enabled by `cli/` for `euv verify`), encapsulating compile-time isolation macros (`euv_devtools_only!`, `euv_devtools_only_items!`, `euv_prod_only!`, `euv_prod_only_items!`, `euv_devtools_or_prod!`) **strictly inside `euv-core` and `euv-automation` internals** so business/app code calls normal APIs with **zero `#[cfg]` boilerplate**:
   - **Active in Debug & `--release --features devtools`**: ALL 5 AI protocol channels (`verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`), `DevAutomationBridge`, `window.__euvAiProtocol`, `euv_ai_protocol_dispatch_json`, and test hooks work automatically in debug builds on Native and WASM, and in fast `--release --features devtools` builds. In default production `--release` builds (`debug_assertions = false`, `devtools` OFF), framework internals collapse them to `0`-byte ZSTs and empty no-op methods — compiling out 100% of AI/devtools code to **EXACTLY `0` bytes and `0` runtime overhead**.
   - **Cold-Path Panic Forensics (`install_panic_forensics_hook()`)**: Always active in both default release and `devtools`/debug builds with **`0` hot-path locks/allocs** (executes ONLY when a panic actually fires), preserving an unconditional forced stack backtrace (`std::backtrace::Backtrace::force_capture()` on native even when `RUST_BACKTRACE` is unset; JS `Error().stack` via `js_sys` on `wasm32`), exact error message/payload, `file:line:col`, and thread info. Hot-path `update_runtime_context` / `record_runtime_breadcrumb` wrap their bodies internally in `euv_devtools_only!` (`0` mutex locks, `0` allocs, `0` instructions in default `--release` builds). Never swallow panics silently across `catch_unwind`.
5. **Release-Only CI Build Artifacts (`devtools` OFF), Zero-Byte Strip Gate & 100% Coverage Gate**: ALL packaged CI build artifacts (Desktop Linux/macOS/Windows, Web/WASM, GitHub Pages, Android APK, iOS, HarmonyOS, and GitHub Release assets) MUST be compiled strictly as `--release` packages WITHOUT `--features devtools`. `./scripts/test/e2e-all.sh` Stage 4 and CI strip checks MUST prove both: debug / `--features devtools` contains protocol markers (`>= 1`), and default `cargo build --release` contains **EXACTLY `0` matches** for all AI/devtools/automation/verify markers while preserving `EUV_PANIC_FORENSICS_JSON`. Every PR MUST pass `./scripts/test/coverage-gate.sh` (100% incremental line & branch coverage + full-workspace zero-regression ratchet).
6. **Global Skill Interlocks**: Apply `~/.agents/skills/euv`, `~/.agents/skills/euv-ui-standards`, `~/.agents/skills/rust-standards`, and `~/.agents/skills/git-standards` alongside this protocol.

## 2. Verification Protocol Architecture

### Two-Tier All-Platform Verification Flow

- **Tier 1 — Fast Local Headless Protocol (`< 15s`)**: `cargo run --release -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out <path>` (`euv-cli` enables `euv-automation/devtools`) executes real in-process `SceneTree`, `UiAnomalyAuditor`, 34-theme hover invariance, smooth-scroll, translucent portal pointer-move pixel diff, framebuffer sharpness/contrast/SSIM/PSNR, allocation, and frame-timing probes via the transport-agnostic `dispatch_ai_protocol_json(request_json)` engine, emitting a schema-validated `euv-verify-protocol/v1` JSON verdict.
- **Tier 2 — Live Cross-Platform Protocol Probe (`< 8s`/platform, `--features devtools`)**: Active across ALL targets ONLY when `--features devtools` is explicitly enabled (both debug and fast `--release --features devtools`), and collapsed to **`0`-byte ZST no-ops (`0` bytes, `0` runtime overhead)** in all default builds and production `--release` builds, capturing diagnostic PNGs ONLY on failure:
  - **Desktop (macOS/Windows/Linux) & Mobile Loopback (iOS/iPadOS/watchOS, Android via `adb forward`, HarmonyOS)**: `DevAutomationBridge` HTTP endpoints (`/euv/...`) via `euv verify --live-url <url>` plus C-ABI/FFI `euv_ai_protocol_dispatch_json` for Swift/ObjC, JNI, and NAPI hosts.
  - **Web (`wasm32`)**: `devtools`-gated `wasm_bindgen` global `window.__euvAiProtocol` (`invoke`, `verifyProtocol`, `displaySnapshot`, `eventTrace`, `runtimeTelemetry`, `panicForensics`, `dispatchAction`); always-active cold-path `install_panic_forensics_hook()` (`0` hot-path overhead) writes `window.__euvLastPanicForensics` and `console.error("[EUV_PANIC_FORENSICS_JSON] ...")` only when a panic fires.
  - **Terminal (TUI/CLI)**: Identical `devtools`-gated `euv verify` and `dispatch_ai_protocol_json` path; cold-path panic hook restores terminal cleanly before emitting `[EUV_PANIC_FORENSICS_JSON]` to stderr.

### Five Normalized Runtime Protocol Channels (`--features devtools` Bridge; Cold-Path Panic Hook Always Active)

| Endpoint / Command  | Normalized JSON Payload | Primary AI Verification Scope |
| :------------------ | :---------------------- | :---------------------------- |
| `verify_protocol`   | `VerifyProtocolReportV1` | `devtools`-only live 4-suite verdict + baseline regression evaluation (`GET/POST /euv/verify-protocol`) |
| `display_snapshot`  | Scene & DisplayList JSON | `devtools`-only `SceneTree` rects, clips, z-index, opacity, resolved colors, WCAG contrast, scroll state, and `DisplayList` bounds |
| `event_trace`       | Bounded `UiEvent` Ring   | `devtools`-only chronological pointer/scroll/key/click/hover/focus/route/overlay/IME/idle events plus reactive state summary |
| `runtime_telemetry` | Frame & Engine Telemetry | `devtools`-only `layout_ms`, `paint_ms`, `gpu_ms`, `present_ms`, `live_fps`, `present_fps`, `is_idle`, allocs, GPU/3D/console errors |
| `panic_forensics`   | `PanicForensicsRecord[]` | Cold-path `install_panic_forensics_hook()` always active (`0` hot-path locks/allocs; forced backtrace + error + location; `devtools`-only breadcrumbs) |

### Protocol Artifacts & Validator

- Full schema, suite metrics, baseline tolerances, and live endpoint contracts: [Protocol Schema Reference](references/protocol-schema.md)
- Standalone schema, truthfulness, and non-regression validator (`--self-test` verified): [Protocol Validator](scripts/validate_verify_protocol.py)

## 3. Verification & Delivery

```sh
cargo run --release -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --baseline performance/observability/baselines/v1.json /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --self-test
python3 performance/observability/scripts/validate_report.py --self-test
./scripts/test/coverage-gate.sh
./scripts/test/e2e-all.sh
```

- Pass criteria: command exit `0`, `verdict == "pass"`, all required suites `"pass"` with real `measured` values, `0` baseline regressions, `0` panic forensics errors, `--features devtools` builds contain protocol markers (`>= 1`), default `--release` builds (without `devtools`) contain `0` AI/devtools/automation markers (`e2e-all.sh` Stage 4), all CI build artifacts are `--release` packages with `devtools` OFF, and zero stale diagnostic artifacts remain in the workspace.
- When verifying live native/simulator/Web builds, run Tier 2 `--live-url` against a `--features devtools` build (debug or `--release --features devtools`), inspect failures directly from protocol JSON (`failures[].rule_id`, `expected`, `actual`, `route`, `diagnostic_artifact`), fix root causes, and re-run until exit `0`.
