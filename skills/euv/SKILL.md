---
name: euv
description: "Use when developing, refactoring, or releasing the euv native Rust UI monorepo: workspace architecture, declarative macros, state, UI chrome, rendering, OTA, automation, and verification gates. Excludes unrelated Rust projects."
license: MIT
---

# Euv Architecture and Engineering Standards

Source baseline: `euv` `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Re-check the checkout before relying on versions, counts, cfg gates, or APIs.

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/euv-ui-standards` for `euv-ui` and Showcase UI work, `~/.agents/skills/euv-verify-protocol` for every change verification gate, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance, and `~/.agents/skills/git-standards` plus `~/.agents/skills/gh-pr-creation-workflow` for commits and PRs.
2. **AI-First Zero-Human-in-the-Loop Verification & Five Non-Regression Gates**: Every code change MUST guarantee (a) **UI consistency**, (b) **UI logic standards**, (c) **interaction consistency**, (d) **zero performance regression**, and (e) **zero visual quality regression** through real measured unit tests, stress benchmarks, and deterministic `euv-verify-protocol/v1` verdicts (display snapshot, event trace, runtime telemetry, and panic forensics). Structured protocol data is the PRIMARY source of truth; screenshots are strictly fail-only auxiliary evidence, and fake zeros for unobservable metrics are forbidden.
3. **All-Platform Cold-Path Panic Forensics (Always Active)**: Across ALL target platforms (macOS, Windows, Linux, Web/WASM, iOS/iPadOS/watchOS, Android, HarmonyOS, Terminal), keep cold-path `install_panic_forensics_hook()` always active in both default release and `devtools` builds. The hook itself performs one-time setup; hot-path `update_runtime_context` / `record_runtime_breadcrumb` are no-ops without `devtools`. Never silently swallow panics across `catch_unwind`. Capture forced live stack backtraces (`std::backtrace::Backtrace::force_capture()` on native; JS `Error().stack` via `js_sys` on `wasm32`), exact error message/payload, `file:line:col`, and thread metadata (emitting `[EUV_PANIC_FORENSICS_JSON]` to stderr/Console/`logcat`/`console.error` plus `window.__euvLastPanicForensics` on Web and clean terminal restore on TUI); `euv-core` wraps hot-path context/breadcrumb updates internally in `euv_devtools_or_prod!` so business code stays cfg-free while default builds skip that work.
4. **Root-Cause Redesign Over Patchwork**: Fix architectural, layout, rendering, and API flaws at their source rather than layering workarounds across themes, components, or platforms.
5. **Human Documentation Isolation**: Keep root `README.md`, crate `README.md` files, and user docs strictly free of `AGENTS.md`, `.agents/`, or AI skill references; follow the fixed `README.md` templates in `~/.agents/skills/agents-standards`.
6. **Native Rendering Architecture & Source-Before-Example**: Preserve the zero-VDOM retained scene graph across native OS APIs and Web Canvas/WebGPU/WebGL2 (embedded WebView hosting is an optional bridge, never the default UI path). Root `euv` re-exports `euv-core` and `euv-macros` only (plus wasm bindings on `wasm32`), never `euv-ui`. Verify public names, signatures, and target gates against the current checkout before editing.

## 2. Project Architecture & Standards

### Workspace Crate Boundaries

| Crate             | Path           | Architectural Responsibility                                                                                                     |
| :---------------- | :------------- | :------------------------------------------------------------------------------------------------------------------------------- |
| `euv`             | `src/`         | Umbrella facade crate re-exporting `euv-core` and `euv-macros` (never re-exports `euv-ui`)                                       |
| `euv-core`        | `core/`        | Reactivity, retained scene, deterministic layout, fonts, renderers, game/media, runtime services, panic forensics, OTA           |
| `euv-macros`      | `macros/`      | Zero-cost declarative UI, style, reactive, lifecycle, event, and `Props` procedural macros                                       |
| `euv-ui`          | `ui/`          | Standalone adaptive component crate, 17-scheme design system, 27 component modules, pure-component kits, chrome policy, router, 3D/studio viewports    |
| `euv-cli`         | `cli/`         | Multi-target build/dev CLI (15 top-level commands), `euv verify`, docs, Hyperlane OTA, Blender bake/cook/pack/Live-Link, `euv fmt`     |
| `euv-docs`        | `docs/`        | Native viewer, static HTML/SVG generator, compressed bundles, multi-locale WASM site builder                                     |
| `euv-automation`  | `automation/`  | AI Schema introspection, layout anomaly auditor, `euv-verify-protocol/v1` engine, E2E record/replay, `devtools`-gated (`default = []`) live bridge |
| `euv-performance` | `performance/` | Reproducible CPU/GPU/allocation/TTFF benchmarks, high-Hz stress matrix, versioned baselines, observability & protocol validators |
| `euv-example`     | `example/`     | Modular cross-platform showcase exercising `euv`, `euv-ui`, automation, 2D/3D/raytrace/fluid engines, media, and OTA             |

### Core Engineering Standards

- **Macros, State & Naming**: Pre-bind every `style!` outside `view!` using keyless one-rule-per-line typed rules with zero semicolons; keep multi-statement closures outside macros and proc-macro expansions minimal with zero emitted `use` statements. Model component style overrides as `style: Option<Style>`, mutate reactive state strictly via `.set(...)` / `.set_if_changed(...)`, prefer Lombok accessors over `self.field`, and use the explicit `World3D` mesh/BVH accessors to preserve copy-on-write sharing. Enforce semantic English naming with fresh `///`/`//!` docstrings.
- **View & Pure-Component Assembly**: Compose pages from canonical `euv-ui` primitives rather than hardcoded literals. Use `for`/`if`/`match` for structure, `bind_children` for reactive subtrees, `bind_style`/closure text for reactive values, and `CanvasCaching` for retained canvases.
- **UI Consistency, Themes & Interaction**: Resolve interactive states through unified theme tokens with WCAG `>= 4.5:1` across all 34 Light/Dark pairs and bit-exact hover-invariant text and borders; align fullscreen toggles, sibling toolbar buttons, and header bars to unified `OutlineSurface` styling with smooth monotonic enter/exit transitions; preserve the static HTML copy reset (`1200ms`) and do not claim a scheduled native copy reset that current source does not implement; keep single-line inputs uncompressed with caret panning; size inline pills via `Length::FitContent` for vertical row centering; enforce single-button game viewports; isolate `BackdropBlur` strictly behind navbars/drawers; reveal hidden top/bottom chrome on route transitions; guarantee zero pointer-move color-shift or flicker on translucent portal overlays; derive the `euv-docs` home route dynamically, use its recursive catalog sidebar and mobile drawer sentinel rather than a `/directory` route, and scope project sidebars strictly to the active project; ensure crisp unclipped luminous-light app icons across all targets.
- **Rendering, 3D/Fluid & Lifecycle**: Thread physical `scale_factor` across text, vector, and canvas rendering; keep hot rendering, layout, and game loops steady-state allocation-free (`0` steady-state allocs) and flicker-free; wrap every heavy page-embedded `GameScene` in `DeferredGameScene<S, B>` (`DeferredSceneConfig`, optional `with_fast_ready_check` / `with_bg_enabled_flag` / `with_on_state_change` / `with_loading_renderer`) paired with `GameEngineHost::with_resume_defer_frames(DEFAULT_DEFERRED_RESUME_FRAMES)` and `freeze()` / `resume_clean()` so Frame 0 route transitions and cached re-entries never hitch or drop frames; guarantee solid 3D collision, interactive street props/flora, amphibious vehicle water response, seamless river-ocean confluence, continuous boost, and deadlock-free NPCs; settle idle scenes cleanly to `0.0` FPS / `~0%` CPU and freeze background work losslessly.
- **Test-First New Feature Discipline**: Before implementing any new feature or behavioral addition, first write and complete the corresponding unit tests in the target crate's `tests/` tree covering expected behavior, boundary conditions, and error/fallback branches.
- **Debug-Auto `devtools` & Zero-Byte `--release` Stripping**: Gate ALL AI runtime introspection (`display_snapshot`, `event_trace`, `runtime_telemetry`, live `verify_protocol`), `DevAutomationBridge`, `window.__euvAiProtocol`, `euv_ai_protocol_dispatch_json`, and automated test hooks behind `#[cfg(any(debug_assertions, feature = "devtools"))]` (`default = []` across `core/`, root `euv`, `automation/`, `example/`; enabled by `cli/` for `euv verify`), encapsulating compile-time isolation macros (`euv_devtools_only!`, `euv_devtools_only_items!`, `euv_prod_only!`, `euv_prod_only_items!`, `euv_devtools_or_prod!`) **inside `euv-core` and `euv-automation` internals** so business/app code calls normal APIs with **zero `#[cfg]` boilerplate**. Debug builds on Native and WASM automatically enable all 5 protocol channels (and `--release --features devtools` enables fast protocol verification); default production `--release` builds (`debug_assertions = false`, `devtools` OFF) collapse gated internals to no-op paths / zero-sized bridge stubs (`0` bytes, `0` runtime overhead) while retaining cold-path `install_panic_forensics_hook()` and truthful `Measured` vs `Unobservable` validation against versioned baselines.
- **Release-Only CI Artifacts (`devtools` OFF) & 100% Coverage Gate**: ALL packaged CI build artifacts (Desktop Linux/macOS/Windows, Web/WASM, GitHub Pages, Android APK, iOS, HarmonyOS, and GitHub Release assets) MUST be compiled strictly as `--release` packages WITHOUT `--features devtools`, verified by `./scripts/test/e2e-all.sh` Stage 4 (debug / `--features devtools` has markers `>= 1`; default `--release` has `0` AI/devtools/automation matches while keeping `EUV_PANIC_FORENSICS_JSON`), and every PR MUST pass `./scripts/test/coverage-gate.sh` (100% incremental line & branch coverage + full-workspace zero-regression ratchet).
- **OTA & Layered Tooling**: Maintain dual-track dynamic OTA parity across supported targets and keep `euv fmt` layered on `crate-cli` with double-run idempotency.

### References

- Verification protocol & non-regression gates: `~/.agents/skills/euv-verify-protocol`
- UI component & theme standards: `~/.agents/skills/euv-ui-standards`
- Macros and `view!` grammar: [api-macros.md](references/api-macros.md)
- Core facade and dynamic OTA: [api-core.md](references/api-core.md)
- Reactivity, scene, layout/style: [reactive.md](references/reactive.md), [scene.md](references/scene.md), [layout.md](references/layout.md)
- Runtime services and parallel/SoA layout: [api-runtime-layout.md](references/api-runtime-layout.md)
- Rendering, adaptive GPU, compute and render graph: [render.md](references/render.md), [api-render-gpu.md](references/api-render-gpu.md)
- Game, 3D, Blender and media: [api-game3d.md](references/api-game3d.md), [api-media-system.md](references/api-media-system.md), [api-blender.md](references/api-blender.md)
- Platforms and window/OS integration: [platform.md](references/platform.md), [api-platform.md](references/api-platform.md)
- UI components, themes and routing: [theme.md](references/theme.md), [api-ui.md](references/api-ui.md)
- CLI, docs, automation and performance: [api-cli.md](references/api-cli.md), [api-docs.md](references/api-docs.md), [api-automation.md](references/api-automation.md), [api-performance.md](references/api-performance.md)
- Failure symptoms: [pitfalls.md](references/pitfalls.md)

## 3. Verification & Delivery

```sh
cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt --check
crate fmt --check && cargo fmt --all -- --check
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo clippy --manifest-path performance/Cargo.toml --all-targets --no-default-features -- -D warnings
cargo test -p euv-ui --no-default-features
cargo test --all-features --workspace
cargo run --release -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --baseline performance/observability/baselines/v1.json /tmp/euv-verify.json
python3 performance/observability/scripts/validate_report.py --self-test
./scripts/test/coverage-gate.sh
./scripts/test/e2e-all.sh
```

- Pass all Rust, dependency-order, and pure-English gates in `~/.agents/skills/rust-standards` and `~/.agents/skills/git-standards`, plus the protocol verification and default `--release` zero-byte `devtools`-strip gates in `~/.agents/skills/euv-verify-protocol`; verify ALL packaged CI build artifacts are `--release` packages built WITHOUT `--features devtools`.
- Bump `[workspace.package].version`, run `crate sync`, and verify internal `[workspace.dependencies]` pins plus client build scripts in `scripts/build/`.
- Deliver via feature branch, hooks-verified English commits, verified CI, and clean squash-merge per `~/.agents/skills/gh-pr-creation-workflow`; never bypass hooks, fabricate passing data, or claim unexercised runtime behavior.
