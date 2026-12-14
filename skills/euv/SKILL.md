---
name: euv
description: "Use when developing, refactoring, or releasing the euv native Rust UI monorepo: macros, state, UI, fonts, rendering, OTA, automation, and verification. Excludes unrelated Rust projects."
license: MIT
---

# Euv Architecture, UI, Design Restoration, and Verification Standards

Source baseline: `euv` `1ce61a7f3acca0758ce71e1adb3f21530db097a8` / `0.73.1`.
Re-check the checkout before relying on versions, counts, cfg gates, or APIs.

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/unit-testing-standards` for test-first delivery, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance, and `~/.agents/skills/git-standards` for commits and PRs. Never introduce CSS class registries, DOM templates, or WebView UI workarounds; root `euv` re-exports `euv-core` and `euv-macros` only (never `euv-ui`).
2. **AI-First Zero-Human-in-the-Loop Verification & Five Non-Regression Gates**: Every code change MUST guarantee (a) **UI consistency**, (b) **UI logic standards**, (c) **interaction consistency**, (d) **zero performance regression**, and (e) **zero visual quality regression** through real measured unit tests, stress benchmarks, and deterministic `euv-verify-protocol/v1` verdicts (display snapshot, event trace, runtime telemetry, and panic forensics). Structured protocol data is the PRIMARY source of truth; screenshots are strictly fail-only auxiliary evidence, and fake zeros for unobservable metrics are forbidden.
3. **All-Platform Cold-Path Panic Forensics (Always Active)**: Across ALL target platforms (macOS, Windows, Linux, Web/WASM, iOS/iPadOS/watchOS, Android, HarmonyOS, Terminal), keep cold-path `install_panic_forensics_hook()` always active in both default release and `devtools` builds. The hook itself performs one-time setup; hot-path `update_runtime_context` / `record_runtime_breadcrumb` are no-ops in default release builds (`debug_assertions = false`, `devtools` off). Never silently swallow panics across `catch_unwind`. Capture forced live stack backtraces (`std::backtrace::Backtrace::force_capture()` on native; JS `Error().stack` via `js_sys` on `wasm32`), exact error message/payload, `file:line:col`, and thread metadata (emitting `[EUV_PANIC_FORENSICS_JSON]` to stderr/Console/`logcat`/`console.error` plus `window.__euvLastPanicForensics` on Web and clean terminal restore on TUI); `euv-core` guards hot-path context/breadcrumb work with direct `#[cfg(any(debug_assertions, feature = "devtools"))]` and `#[cfg(not(any(debug_assertions, feature = "devtools")))]` blocks so business code stays cfg-free while default release builds skip that work.
4. **Root-Cause Redesign Over Patchwork**: Fix architectural, layout, rendering, and API flaws at their source rather than layering workarounds across themes, components, or platforms.
5. **Human Documentation Isolation**: Keep root `README.md`, crate `README.md` files, and user docs strictly free of `AGENTS.md`, `.agents/`, or AI skill references; follow the fixed `README.md` templates in `~/.agents/skills/agents-standards`.
6. **Native Rendering Architecture & Source-Before-Example**: Preserve the zero-VDOM retained scene graph across native OS APIs and Web Canvas/WebGPU/WebGL2 (embedded WebView hosting is an optional bridge, never the default UI path). Root `euv` re-exports `euv-core` and `euv-macros` only (plus wasm bindings on `wasm32`), never `euv-ui`. Verify public names, signatures, and target gates against the current checkout before editing.
7. **1:1 Multimodal Design Restoration**: Translate images/screenshots, design mockups, videos/recordings/prototypes, and descriptions/PRDs (precedence: `user overrides > video > mockup/screenshot > prose`) into complete native `euv` + `euv-ui` code with zero placeholders, full interactive state matrices, centralized Light/Dark brand token overrides, and side-by-side viewport/DPR/keyframe pixel-diff closure.
8. **Syntax & Public API Documentation Sync**: Whenever macro/DSL syntax (`view!`, `style!`, `#[component]`, `#[derive(Props)]`, etc.) or public APIs change, synchronously update root and all crate `README.md` files, `docs/docs/**/*.md`, crate rustdoc examples, and `~/.agents/skills/euv` references before committing so zero stale pre-refactor syntax or broken signatures remain (keeping all human-facing `README.md` files strictly free of AI/agent governance).

## 2. Project Architecture & Standards

### Workspace Crate Boundaries

The root `euv` package plus eight `[workspace.members]` produce nine metadata packages. Preserve these boundaries:

| Crate             | Path           | Architectural Responsibility                                                                                                     |
| :---------------- | :------------- | :------------------------------------------------------------------------------------------------------------------------------- |
| `euv`             | `src/`         | Umbrella facade crate re-exporting `euv-core` and `euv-macros` (never re-exports `euv-ui`)                                       |
| `euv-core`        | `core/`        | Reactivity, retained scene, deterministic layout, fonts, renderers, game/media, runtime services, panic forensics, OTA           |
| `euv-macros`      | `macros/`      | Zero-cost declarative UI, style, reactive, lifecycle, event, and `Props` procedural macros                                       |
| `euv-ui`          | `ui/`          | Standalone adaptive component crate, 17 schemes × 2 modes = 34 themes, 29 public component modules plus private `html_preview`, pure-component kits, chrome policy, router, 3D/studio viewports    |
| `euv-cli`         | `cli/`         | Multi-target build/dev CLI (15 top-level commands), `euv verify`, docs, Hyperlane OTA, Blender bake/cook/pack/Live-Link, `euv fmt`     |
| `euv-docs`        | `docs/`        | Native viewer, static HTML/SVG generator, compressed bundles, multi-locale WASM site builder                                     |
| `euv-automation`  | `automation/`  | AI Schema introspection, layout anomaly auditor, `euv-verify-protocol/v1` engine, E2E record/replay; pure-Rust protocol APIs plus `devtools`/debug-gated native HTTP, native C-ABI, and WASM JS bridges (`default = []`) |
| `euv-performance` | `performance/` | Reproducible CPU/GPU/allocation/TTFF benchmarks, high-Hz stress matrix, versioned baselines, observability & protocol validators |
| `euv-example`     | `example/`     | Modular cross-platform showcase exercising `euv`, `euv-ui`, automation, 2D/3D/raytrace/fluid engines, media, and OTA             |

### Core Engineering Standards

- **Macros, State & Naming**: Pre-bind every `style!` outside `view!` using keyless one-rule-per-line public `StyleApply` values such as `Flex::Direction(FlexDirection::Column)`, `Width::Size(Length::Number(100.0))`, `Space::Padding(Edges::all(8.0))`, `Paint::Background(color)`, `Text::Size(Length::Number(14.0))`, and `Text::Overflow(TextOverflow::Ellipsis)`, with zero semicolons. The only rule types are `Width`, `Height`, `Aspect`, `Flex`, `Layout`, `Space`, `Paint`, `Text`, `Interact`, `Style`, and `Option<Style>`; bare value enums are not `StyleApply` rules. Place `#[component]` on `struct` declarations (never on `impl`); keep multi-statement closures outside macros and proc-macro expansions minimal with zero emitted `use` statements. Model component style overrides as `style: Option<Style>`, mutate reactive state via `.set(...)`, `.set_if_changed(...)`, `.try_update(...)`, or `.update(...)` (prefer in-place `update` when it avoids cloning), prefer Lombok accessors over `self.field`, and use the explicit `World3D` mesh/BVH accessors to preserve copy-on-write sharing. Enforce semantic English naming with fresh `///`/`//!` docstrings.
- **View & Pure-Component Assembly**: Compose pages from canonical `euv-ui` primitives rather than hardcoded literals. Use `for`/`if`/`match` for structure, `bind_children` for reactive subtrees, `bind_style`/closure text for reactive values, and `CanvasCaching` for retained canvases.
- **UI Consistency, Themes & Interaction**: Resolve interactive states through unified theme tokens with WCAG `>= 4.5:1` across all 34 scheme/mode combinations and bit-exact hover-invariant text and borders; align fullscreen toggles, sibling toolbar buttons, and header bars to unified `OutlineSurface` styling with smooth monotonic enter/exit transitions; preserve the static HTML and native copy feedback reset (`1800ms` via `schedule_copy_feedback_reset` / `COPY_FEEDBACK_RESET_MS`); keep single-line inputs uncompressed with caret panning; size inline pills via `Width::Size(Length::FitContent)` for vertical row centering; enforce single-button game viewports; isolate `BackdropBlur` strictly behind navbars/drawers; reveal hidden top/bottom chrome on route transitions; guarantee zero pointer-move color-shift or flicker on translucent portal overlays; require all `UiAnomalyRule::ALL` checks including `PaintedTextOverlap` (currently 11); use `EuvResponsiveGrid::resolve_balanced_columns` / `partition_balanced_rows` for balanced rows and stretch remaining partial final rows; derive the `euv-docs` home route dynamically, use its recursive catalog sidebar and the real `/directory` page, reserve `DOCS_BNAV_CATALOG_ROUTE` for the mobile drawer sentinel, and scope project sidebars strictly to the active project; ensure crisp unclipped luminous-light app icons across all targets.
- **Rendering, 3D/Fluid & Lifecycle**: Thread physical `scale_factor` across text, vector, and canvas rendering; use `with_native_text_metrics(enabled, scale, body)` for scoped native/deterministic metric parity and `RasterizedGlyph::advance_px()` for fractional physical advances; keep hot rendering, layout, and game loops steady-state allocation-free (`0` steady-state allocs) and flicker-free; wrap every heavy page-embedded `GameScene` in `DeferredGameScene<S, B>` (`DeferredSceneConfig`, optional `with_fast_ready_check` / `with_bg_enabled_flag` / `with_on_state_change` / `with_loading_renderer`) paired with `GameEngineHost::with_resume_defer_frames(DEFAULT_DEFERRED_RESUME_FRAMES)` and `freeze()` / `resume_clean()` so Frame 0 route transitions and cached re-entries never hitch or drop frames; guarantee solid 3D collision, interactive street props/flora, amphibious vehicle water response, seamless river-ocean confluence, continuous boost, and deadlock-free NPCs; settle idle scenes cleanly to `0.0` FPS / `~0%` CPU and freeze background work losslessly.
- **Test-First New Feature Discipline**: Before implementing any new feature or behavioral addition, first write and complete the corresponding unit tests in the target crate's `tests/` tree covering expected behavior, boundary conditions, and error/fallback branches.
- **Debug-Auto `devtools`, Pure-Rust Protocol APIs & Transport Gates**: `default = []` across `core/`, root `euv`, `automation/`, and `example/`; `euv-cli` depends on `euv-automation` with `devtools` enabled. Pure-Rust `dispatch_ai_protocol_json`, `dispatch_headless_ai_protocol_json`, `run_live_verify_protocol`, `run_headless_verify_protocol`, and the display/event/telemetry/panic capture APIs are **not** `devtools`-gated. The native HTTP `DevAutomationBridge`, native C-ABI `euv_ai_protocol_dispatch_json` / `euv_ai_protocol_free_string`, and WASM `install_wasm_ai_protocol_bridge` / `window.__euvAiProtocol` are gated by `#[cfg(any(debug_assertions, feature = "devtools"))]` plus their native/WASM target gates. Debug native/WASM builds therefore compile those transports automatically; default release builds without `devtools` use the no-bridge/stub paths. The release `DevAutomationBridge` stub is a zero-sized type, but call sites and no-op function bodies remain; do not claim zero-byte binaries or zero runtime overhead without measurements. Keep cold-path `install_panic_forensics_hook()` and truthful `Measured` vs `Unobservable` reporting.
- **Release Packaging Policy, Stage 4 Marker Checks & Coverage Ratchets**: Distribution build commands should use `--release` without explicitly enabling `devtools`; verify this in each platform packaging workflow/artifact rather than assuming one script covers every package. `./scripts/test/e2e-all.sh` Stage 4 builds only `euv-example` as a native binary and WASM library in debug and default release, then scans marker strings: debug matches `>= 1`, default-release matches `0`, and `EUV_PANIC_FORENSICS_JSON` remains `>= 1`. It does not build `--release --features devtools`, compare binary size, measure call overhead, or inspect desktop/mobile/Pages/release archives. Pure-Rust protocol APIs remain available and may retain protocol strings when linked, so the marker result is specific to the scanned `euv-example` artifacts. `python3 -B scripts/test/coverage_runner.py crate coverage --profile coverage --line-threshold 78 --branch-threshold 58 --inc-line-threshold 90 --inc-branch-threshold 70 --base-ref origin/master --json-out dist/coverage/coverage-report.json --show-missed` is the CI wrapper and enforces full line `78%`, full branch `58%`, incremental line `90%`, and incremental branch `70%`.
- **Crash Prevention, Concurrency & Lock Standardization**: Standardize all shared locks on `tokio::sync::RwLock` and strictly forbid `std::sync::RwLock` and `std::sync::Mutex` in production `src/`. Prefer root-exported `safe_rwlock_read` / `safe_rwlock_write`; they use `block_in_place` only on multi-thread runtimes, bounded yielding retries on current-thread runtimes, and blocking acquisition outside Tokio. Their `Option` result can be `None` under persistent current-thread contention, so callers need a deterministic fallback. Use `try_safe_rwlock_read` / `try_safe_rwlock_write` for strictly nonblocking probes and `safe_clamp_f32` / `safe_clamp_f64` / `safe_utf8_prefix` for panic-free numeric and string bounds. Handle ALL concurrency and async branches exhaustively (success, error, timeout, cancellation, closed/full channels, stale-generation completions, and RAII cleanup on every exit path) so state machines never deadlock, wedge, or drop workflow transitions. Eliminate production `.unwrap()`/`.expect()`, unguarded dynamic `.clamp(lo, hi)` (guard `NaN` and `lo > hi`), UTF-8 byte slicing, unchecked arena/atlas slot indexing across LRU evictions, and re-entrant `RefCell` borrows held across signal writes or callbacks. Guard FFI/JNI/ObjC bridges, background worker threads, OS audio focus/route interruptions, and mobile foreground-service restrictions cleanly without swallowing panic forensics; see [crash-prevention.md](references/crash-prevention.md).
- **OTA & Layered Tooling**: Maintain dual-track dynamic OTA parity across supported targets and keep `euv fmt` layered on `crate-cli` with double-run idempotency.

### References

- [Public export index](references/exports.md): find the owning crate and source group before selecting a guide.

- Verification protocol & non-regression gates: [protocol-schema.md](references/protocol-schema.md), [verification.md](references/verification.md), [validate_verify_protocol.py](scripts/validate_verify_protocol.py)
- UI component & theme standards: [ui-standards.md](references/ui-standards.md), [public-api.md](references/public-api.md), [design-tokens.md](references/design-tokens.md), [component-templates.md](references/component-templates.md), [cross-platform-runtime.md](references/cross-platform-runtime.md), [rich-content.md](references/rich-content.md)
- 1:1 multimodal design restoration & pixel QA: [modality-pipelines.md](references/modality-pipelines.md), [euv-component-mapping.md](references/euv-component-mapping.md), [pixel-1to1-qa-protocol.md](references/pixel-1to1-qa-protocol.md)
- Macros and `view!` grammar: [api-macros.md](references/api-macros.md)
- Core facade and dynamic OTA: [api-core.md](references/api-core.md), [api-fonts.md](references/api-fonts.md)
- Reactivity, scene, layout/style: [reactive.md](references/reactive.md), [scene.md](references/scene.md), [layout.md](references/layout.md)
- Runtime services and parallel/SoA layout: [api-runtime-layout.md](references/api-runtime-layout.md)
- Rendering, adaptive GPU, compute and render graph: [render.md](references/render.md), [api-render-gpu.md](references/api-render-gpu.md)
- Game, 3D, Blender and media: [api-game3d.md](references/api-game3d.md), [api-media-system.md](references/api-media-system.md), [api-blender.md](references/api-blender.md)
- Platforms and window/OS integration: [platform.md](references/platform.md), [api-platform.md](references/api-platform.md)
- UI components, themes and routing: [theme.md](references/theme.md), [api-ui.md](references/api-ui.md)
- CLI, docs, automation and performance: [api-cli.md](references/api-cli.md), [api-docs.md](references/api-docs.md), [api-automation.md](references/api-automation.md), [api-performance.md](references/api-performance.md)
- Crash prevention & lock standards: [crash-prevention.md](references/crash-prevention.md)
- Failure symptoms: [pitfalls.md](references/pitfalls.md)

## Shortest Path and Error Handling

1. Confirm `git rev-parse HEAD` is `1ce61a7f3acca0758ce71e1adb3f21530db097a8`, root version is `0.73.1`, and `cargo metadata --no-deps --format-version 1` matches the crate table.
2. Import core types/macros from `euv`; import components/themes/hooks from `euv_ui`. Pre-bind valid `StyleApply` rules, then compose `view!` or `EuvAiDynamicUi` for JSON-driven UI.
3. For Markdown/HTML code preview, use `EuvCodeBlock` with `EuvCodeLanguage::Markdown` or `Html`, or `Auto` with a recognized filename (`.md`/`.mdx`/`.markdown` or `.htm`/`.html`); `default_preview` starts in Preview and `.allow_preview(false)` disables the toggle. The standalone HTML preview renderer is crate-private.
4. On compile errors, use [pitfalls.md](references/pitfalls.md) and the cited source; on layout/paint defects, inspect all 11 anomaly findings; on unavailable metrics, preserve `unobservable` plus the real reason and run the intended live/device probe.

## 3. Verification & Delivery

```sh
cargo run -p euv-cli --bin euv -- fmt
cargo run -p euv-cli --bin euv -- fmt
crate fmt
crate fmt
cargo run -p euv-cli --bin euv -- fmt --check
crate fmt --check && cargo fmt --all -- --check
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo clippy --manifest-path performance/Cargo.toml --all-targets --no-default-features -- -D warnings
cargo test -p euv-ui --no-default-features
cargo test --all-features --workspace
cargo test --workspace --exclude euv-cli --no-default-features
cargo run --release -p euv-cli --bin euv -- verify --suite all --viewports --baseline performance/observability/baselines/v1.json --json-out /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py --baseline performance/observability/baselines/v1.json /tmp/euv-verify.json
python3 performance/observability/scripts/validate_report.py --self-test
python3 -B scripts/test/coverage_runner.py crate coverage --profile coverage --line-threshold 78 --branch-threshold 58 --inc-line-threshold 90 --inc-branch-threshold 70 --base-ref origin/master --json-out dist/coverage/coverage-report.json --show-missed
./scripts/test/e2e-all.sh
cargo test -p euv-ui --lib html_preview::
cargo test -p euv-ui --lib code_block_preview_toggle_supports_markdown_html_recursion_guard_and_hides_for_other_langs
cargo test -p euv-core --lib native_text_metrics_single_source_matches_rasterized_advances_for_mixed_cjk_latin_symbols
cargo test -p euv-core --lib mixed_cjk_latin_symbols_hardware_and_software_renderers_zero_glyph_overlap_and_zero_fit_crush
cargo test -p euv-automation --lib painted_text_overlap_detector_catches_mixed_cjk_overflow_and_respects_shields_and_layers
```

- CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; the `dev` and `release` profiles also set `incremental = false`. Pass all Rust, dependency-order, pure-English, protocol, and `euv-example` native/WASM marker checks described by `~/.agents/skills/rust-standards`, `~/.agents/skills/unit-testing-standards`, `~/.agents/skills/git-standards`, and this skill. Unit-testing gates are mandatory: write `<crate>/tests/` behavior tests first and do not weaken expectations to obtain green. Separately inspect each distribution packaging workflow/artifact for its release/features; Stage 4 is not proof of zero overhead or of every packaged artifact.
- Bump `[workspace.package].version`, run `crate sync`, and verify internal `[workspace.dependencies]` pins plus client build scripts in `scripts/build/`.
- Deliver via the repository's authorized route with hooks-verified English commits, verified CI, and a clean merge; never bypass hooks, fabricate passing data, or claim unexercised runtime behavior.
