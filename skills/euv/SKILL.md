---
name: euv
description: "Use when developing, styling, restoring 1:1 multimodal designs into, verifying, or releasing the euv native Rust UI monorepo: workspace, macros, euv-ui tokens/components, overlays, and verify-protocol gates. Excludes CSS/DOM UI."
license: MIT
---

# Euv Architecture, UI, Design Restoration, and Verification Standards

Source baseline: `euv` `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` / `0.57.0`. Re-check the checkout before relying on versions, counts, cfg gates, or APIs.

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/unit-testing-standards` for test-first delivery, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance (keeping human docs strictly free of AI/skill references), and `~/.agents/skills/git-standards` for commits and PRs. Never introduce CSS class registries, DOM templates, or WebView UI workarounds; root `euv` re-exports `euv-core` and `euv-macros` only (never `euv-ui`).
2. **AI-First Zero-Human-in-the-Loop Verification & Five Non-Regression Gates**: Structured runtime protocol data (`verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`) is the PRIMARY source of truth; screenshots are fail-only diagnostic evidence (`diagnostic_artifact`). Every change MUST prove: (a) **UI consistency**, (b) **UI logic standards**, (c) **interaction consistency**, (d) **zero performance regression** against `performance/observability/baselines/v1.json`, and (e) **zero visual quality regression** (`SSIM >= 0.99`, `PSNR >= 40.0 dB`, `0` GPU/console errors). Represent metrics strictly via `MeasuredValue<T>` (`measured` vs `unobservable` with non-empty reason; zero fake zeros).
3. **Pure-Component Assembly, 34-Theme Hover Invariance & Chrome Parity**: Compose pages from canonical `euv-ui` primitives (`EuvPageScaffold`, `EuvSection`, `EuvSettingRow`, `EuvStreamingMarkdown`, `EuvDataGrid`, `EuvSceneStudio`, `EuvCard`, `EuvField`, `EuvActionRow`, `EuvHeader`, `EuvStatGrid`) and register showcase routes solely in `SHOWCASE_ROUTES`. Resolve tokens live via `use_live_tokens` / `live_tokens_untracked` across all 34 Light/Dark pairs (`WCAG >= 4.5:1`) with bit-exact hover/press text and borders (`hover.fg == idle.fg`, `hover.border == idle.border`; bg tint only). Unify `EuvFullscreenButton`, toolbar actions, and headers on `OutlineSurface` with smooth monotonic enter/exit transitions, auto-resetting copy feedback, and single-button game viewports (`/game`, `/game3d`, `/water`, studio frames).
4. **Input, Pill, Overlay, Safe-Area & Docs Invariants**: Keep single-line inputs uncompressed with caret panning and focus clearance; size inline pills via `Length::FitContent` for vertical row centering; guarantee `0` RGB drift/flicker on pointer moves over translucent portal overlays; isolate `BackdropBlur` below navbars/drawers; reveal chrome on route switches; keep `SafeAreaInsets.bottom` free of `ime.bottom` while hiding mobile bottom docks and lifting focused inputs `>= 16dp` above soft keyboards; register portals on `EuvOverlayStack` with `clear_subtree_hover` on close and `cancel_node_transitions` on chrome; preserve scroll chaining (`0.0000px` grab stability, no inline `StopScrollPropagation(true)`); hide `euv-docs` sidebars on home and `/directory` while scoping project sidebars to the active project.
5. **1:1 Multimodal Design Restoration**: Translate **Images/Screenshots**, **Design Mockups** (Figma, Sketch, MasterGo, Pixso, XD), **Videos/Recordings/Prototypes**, and **Descriptions/PRDs** (precedence: `user overrides > video > mockup/screenshot > prose`) into complete native `euv` + `euv-ui` code with zero placeholders, full interactive state matrices, centralized Light/Dark brand token overrides (never scattered hex literals), and side-by-side viewport/DPR/keyframe pixel-diff closure.
6. **Debug-Auto `devtools`, Cold-Path Panic Forensics & Release-Only CI**: Gate AI introspection, `DevAutomationBridge`, `window.__euvAiProtocol`, and `euv_ai_protocol_dispatch_json` behind `#[cfg(any(debug_assertions, feature = "devtools"))]` (`default = []`; `cli/` enables `devtools` for `euv verify`), encapsulating `euv_devtools_*` / `euv_prod_*` macros inside `euv-core` and `euv-automation` so app code stays `#[cfg]`-free and default `--release` builds strip 100% of AI/devtools code (`0` bytes, `0` overhead). Keep cold-path `install_panic_forensics_hook()` always active across all 8 platform families (`0` hot-path locks/allocs; forced backtrace + `[EUV_PANIC_FORENSICS_JSON]`; never swallow panics). Ship ALL CI/Release artifacts strictly `--release` WITHOUT `devtools` and pass 100% incremental coverage (`coverage-gate.sh`).
7. **Root-Cause Redesign & Test-First Discipline**: Fix architectural, layout, and rendering flaws at their source, and write failing unit tests in `<crate>/tests/` before implementing new features or fixes.

## 2. Project Architecture & Standards

### Workspace Crate Boundaries

| Crate | Path | Architectural Responsibility |
| :-- | :-- | :-- |
| `euv` | `src/` | Umbrella facade crate re-exporting `euv-core` and `euv-macros` (never `euv-ui`) |
| `euv-core` | `core/` | Reactivity, retained scene, deterministic layout, fonts, renderers, game/media, runtime services, panic forensics, OTA |
| `euv-macros` | `macros/` | Zero-cost declarative `view!`, keyless `style!`, reactive, lifecycle, event, and `Props` procedural macros |
| `euv-ui` | `ui/` | Standalone 17-scheme adaptive component crate, pure-component kits, chrome policy, router, 3D/studio viewports |
| `euv-cli` | `cli/` | Multi-target build/dev CLI, `euv verify`, docs, Hyperlane OTA, Blender bake/cook/pack/Live-Link, `euv fmt` |
| `euv-docs` | `docs/` | Native viewer, static HTML/SVG generator, compressed bundles, multi-locale WASM site builder |
| `euv-automation` | `automation/` | AI Schema v1/v2, `UiAnomalyAuditor`, `euv-verify-protocol/v1` engine, E2E record/replay, `devtools`-gated live bridge |
| `euv-performance` | `performance/` | CPU/GPU/allocation/TTFF benchmarks, high-Hz stress matrix, versioned baselines, observability & protocol validators |
| `euv-example` | `example/` | Modular cross-platform showcase exercising `euv`, `euv-ui`, automation, 2D/3D/raytrace/fluid engines, media, and OTA |

### Core Authoring, Rendering & Two-Tier Verification Standards

- **Macros, State & Component Layout**: Pre-bind keyless one-rule-per-line `style!` outside `view!` with zero semicolons and explicit `FlexDirection::Row`/`Column` on reactive row/column styles; keep multi-statement closures outside macros, accept `style: Option<Style>` on `#[derive(Props)]` components, mutate `Signal<T>` via `.set(...)`/`.set_if_changed(...)`, defer `EuvWebViewSheet` native dispatch until slide-up settles, and expose `A11yRole` + `a11y_label` on interactive controls.
- **Rendering, 3D/Fluid & Idle Lifecycle**: Thread physical `scale_factor` across text/vector/canvas passes, keep steady-state loops allocation-free (`0` allocs), wrap heavy embedded `GameScene` hosts in `DeferredGameScene<S, B>` + `GameEngineHost::with_resume_defer_frames(DEFAULT_DEFERRED_RESUME_FRAMES)` with `freeze()`/`resume_clean()`, settle static routes to `Idle` (`0.0` FPS), freeze background work losslessly, and maintain dual-track OTA parity.
- **Two-Tier Protocol Verification**: **Tier 1 (`< 15s`)** runs headless `euv verify --suite all` in-process across all 4 suites (`ui`, `interaction`, `perf`, `visual`); **Tier 2 (`< 8s`/platform, `--features devtools`)** probes live desktop/mobile loopback (`--live-url` / `euv_ai_protocol_dispatch_json`), Web (`window.__euvAiProtocol`), and TUI targets across the 5 normalized channels.

### References

- Macros, core, reactivity, scene, layout & runtime: [api-macros.md](references/api-macros.md), [api-core.md](references/api-core.md), [reactive.md](references/reactive.md), [scene.md](references/scene.md), [layout.md](references/layout.md), [api-runtime-layout.md](references/api-runtime-layout.md)
- Rendering, GPU, 3D/game, Blender, media & platforms: [render.md](references/render.md), [api-render-gpu.md](references/api-render-gpu.md), [api-game3d.md](references/api-game3d.md), [api-blender.md](references/api-blender.md), [api-media-system.md](references/api-media-system.md), [platform.md](references/platform.md), [api-platform.md](references/api-platform.md)
- UI tokens, components, templates & runtime patterns: [theme.md](references/theme.md), [api-ui.md](references/api-ui.md), [design-tokens.md](references/design-tokens.md), [component-templates.md](references/component-templates.md), [cross-platform-runtime.md](references/cross-platform-runtime.md), [rich-content.md](references/rich-content.md)
- 1:1 multimodal design restoration & pixel QA: [modality-pipelines.md](references/modality-pipelines.md), [euv-component-mapping.md](references/euv-component-mapping.md), [pixel-1to1-qa-protocol.md](references/pixel-1to1-qa-protocol.md)
- CLI, docs, automation, performance, verify schema & pitfalls: [api-cli.md](references/api-cli.md), [api-docs.md](references/api-docs.md), [api-automation.md](references/api-automation.md), [api-performance.md](references/api-performance.md), [protocol-schema.md](references/protocol-schema.md), [validate_verify_protocol.py](scripts/validate_verify_protocol.py), [pitfalls.md](references/pitfalls.md)

## 3. Verification & Delivery

```sh
cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt --check
crate fmt --check && cargo fmt --all -- --check
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo clippy --manifest-path performance/Cargo.toml --all-targets --no-default-features -- -D warnings
cargo test -p euv-ui --no-default-features && cargo test --all-features --workspace
cargo run --release -p euv-cli -- verify --suite all --baseline performance/observability/baselines/v1.json --json-out /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --baseline performance/observability/baselines/v1.json /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --self-test && python3 performance/observability/scripts/validate_report.py --self-test
./scripts/test/coverage-gate.sh && ./scripts/test/e2e-all.sh
```

- Confirm `verdict == "pass"` with real `measured` metrics, `0` `UiAnomalyAuditor` or panic-forensics errors across all 34 themes and `SHOWCASE_ROUTES`, side-by-side 1:1 visual parity on restoration tasks, and `0` AI/devtools markers in default `--release` artifacts (`e2e-all.sh` Stage 4).
- Bump `[workspace.package].version`, run `crate sync`, and deliver via `~/.agents/skills/rust-standards` and `~/.agents/skills/git-standards`.
