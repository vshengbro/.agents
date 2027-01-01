---
name: euv
description: "Use when developing, refactoring, or releasing the euv native Rust UI monorepo: macros, state, UI, fonts, rendering, OTA, automation, and verification. Excludes unrelated Rust projects."
license: MIT
---

# Euv Architecture, UI, Design Restoration, and Verification Standards

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

Source baseline: `euv` `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0`.
Re-check the checkout before relying on versions, counts, cfg gates, dependency pins, or APIs.

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing Rust or Cargo files, `~/.agents/skills/unit-testing-standards` for test-first delivery, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance, and `~/.agents/skills/git-standards` for commits and PRs.
2. **Native Architecture Boundary**: Preserve the zero-VDOM retained scene graph across native OS APIs and Web Canvas/WebGPU/WebGL2. Embedded WebView hosting is optional, never the default UI path. Root `euv` re-exports `euv-core`, `euv-reactive`, `euv-binding`, and `euv-macros`, plus wasm support crates on `wasm32`; it never re-exports `euv-ui`. Keep `euv-core` strictly pure-imperative (zero reactive dependency) and `euv-reactive` GUI-free, bridged one-directionally by `euv-binding`.
3. **Source Before Example**: Verify public names, signatures, target gates, macro grammar, CLI flags, workspace members, and dependency pins against the checked-out source, tests, and generated code. Never substitute a sibling project's version or stale prose.
4. **Five Non-Regression Gates & AI-Friendly Replay**: Prove UI consistency, UI logic, interaction consistency, zero performance regression, and zero visual-quality regression via tests, benchmarks, and existing `euv-automation` surfaces (`AiSchemaProtocol`, `UiE2eRecorder`/`UiE2eReplayer`, `UiE2eResultV1`, `VerifyProtocolReportV1`). Structured evidence is primary; screenshots are fail-only. Never fabricate measurements or replace unavailable metrics with zero.
5. **Panic Forensics Always Active**: Keep the cold-path panic hook installed in default release and `devtools` builds on every target. Never swallow a panic without preserving diagnostics. Hot-path runtime context/breadcrumb work may be cfg-gated; the hook and truthful `Measured` versus `Unobservable` reporting may not be disabled.
6. **Root-Cause Redesign & Minimal Pre-1.0 APIs**: Fix architectural, layout, rendering, and API flaws at their source. Keep one minimal, unique public API per capability and prefer direct breaking changes with caller migration for pre-1.0 `euv` over compatibility shims or workarounds.
7. **Human Documentation Isolation**: Keep human-facing README and user documentation free of agent governance. Whenever macros or public APIs change, update human docs, rustdoc examples, and this skill together so no stale syntax or broken signatures remain.
8. **1:1 Multimodal Restoration**: Translate images, mockups, videos, prototypes, and prose into complete native UI with zero placeholders, full interaction-state matrices, centralized Light/Dark brand overrides, and viewport/DPR/keyframe pixel-diff closure. Precedence is user overrides > video > mockup/screenshot > prose.

## 2. Project Architecture & Standards

### Workspace Crate Boundaries

The root `euv` package plus ten `[workspace.members]` produce eleven metadata packages. Preserve these boundaries:

| Crate | Path | Architectural Responsibility |
| :--- | :--- | :--- |
| `euv` | `src/` | Umbrella facade for `euv-core`, `euv-reactive`, `euv-binding`, and `euv-macros`; never re-exports `euv-ui` |
| `euv-core` | `core/` | Pure imperative retained scene, layout, fonts, rendering, game/media, resource isolation, runtime services, panic forensics, OTA |
| `euv-reactive` | `reactive/` | Standalone GUI-free fine-grained reactive runtime (signals, memos, effects, scopes, resources, host hooks) |
| `euv-binding` | `binding/` | Strict one-directional reactive bridge connecting `euv-reactive` and `euv-core` for retained scene updates, lifecycle, routing, and platform event binding |
| `euv-macros` | `macros/` | Declarative UI, style, reactive, lifecycle, event, and `Props` procedural macros |
| `euv-ui` | `ui/` | Adaptive components, themes, hooks, chrome policy, router, overlays, and studio viewports |
| `euv-cli` | `cli/` | Multi-target build/dev, verification, docs, Hyperlane OTA, Blender pipeline, and formatting |
| `euv-docs` | `docs/` | Native viewer, static generator, compressed bundles, and multi-locale WASM site builder |
| `euv-automation` | `automation/` | AI Schema, anomaly auditing, verify protocol, and E2E record/replay |
| `euv-benchmarks` | `benchmarks/` | Reproducible benchmarks, stress matrices, baselines, and observability validators |
| `euv-showcase` | `showcase/` | Cross-platform showcase and integration fixtures |

### Core Engineering Standards

- **Macros, State & Naming**: Pre-bind keyless one-rule-per-line `style!` values outside `view!`; never emit `use` statements from proc-macro expansions. Put `#[component]` on structs, keep multi-statement closures outside macros, model overrides as `style: Option<Style>` and `parts: EuvPartStyles` with `Custom(...)` visual enum variants, prefer in-place reactive updates and generated accessors, and preserve copy-on-write `World3D` access. Use semantic English names and current docstrings.
- **View & Pure-Component Assembly**: Compose from canonical `euv-ui` primitives. Use Rust control flow for structure, `bind_children` for reactive subtrees, `bind_style` or closure text for reactive values, and retained canvas caching for static drawing.
- **UI Consistency & Interaction**: Resolve states from live theme tokens, enforce WCAG text contrast and bit-exact hover-invariant foreground/borders, use unified toolbar/fullscreen surfaces and monotonic motion, keep inputs uncompressed with caret panning, use built-in password/trailing-input affordances, keep sibling row controls on a single line whenever they fit horizontally without artificial orphan wraps, balance responsive rows, isolate backdrop blur behind chrome, reveal hidden chrome on route transitions, and require every anomaly rule.
- **Docs Navigation**: Derive the home route dynamically, use the recursive project-scoped catalog and real `/directory` page, and keep mobile directory navigation in the header drawer rather than restoring a redundant bottom navigation bar.
- **Rendering & Lifecycle**: Thread physical scale through text, vector, and canvas rendering; share native/deterministic metrics and color-emoji cluster fallback; keep hot loops allocation-free and flicker-free; defer heavy embedded game scenes; freeze background work losslessly; settle idle scenes without continuous frames.
- **Runtime Safety & Isolation**: Standardize shared locks on Tokio `RwLock`, handle acquisition failure and every async/concurrency branch, drop borrows before callbacks, guard numeric and UTF-8 bounds, validate arena/atlas slots across eviction, and preserve panic diagnostics across FFI and worker boundaries. Move heavy media/audio/model/file work to `ResourceIsolationPool`; use activity flags, paced polling, budgeted event drains, and nonblocking cached snapshots at the UI boundary.
- **Protocol & Transport Gates**: Pure-Rust schema, dispatcher, capture, and verify APIs remain available without `devtools`; native HTTP/C-ABI and WASM JS transports remain debug/`devtools`-gated. A release stub is not evidence of zero overhead.
- **Release & Tooling**: Package default release artifacts without explicitly enabling `devtools`; inspect every platform workflow and artifact. Keep dual-track OTA parity and layered `euv fmt` idempotency. Marker scans prove only the scanned artifacts, not universal zero overhead.
- **Test-First Delivery**: Write behavior, boundary, and fallback tests in the target crate's `tests/` tree before implementing a feature. Never weaken expectations to obtain green.

### References

- [Public export index](references/exports.md): owning crate and source group lookup.
- Verification: [protocol-schema.md](references/protocol-schema.md), [verification.md](references/verification.md), [validate_verify_protocol.py](scripts/validate_verify_protocol.py)
- UI and themes: [ui-standards.md](references/ui-standards.md), [public-api.md](references/public-api.md), [api-ui.md](references/api-ui.md), [theme.md](references/theme.md), [design-tokens.md](references/design-tokens.md)
- Composition and runtime: [component-templates.md](references/component-templates.md), [cross-platform-runtime.md](references/cross-platform-runtime.md), [rich-content.md](references/rich-content.md)
- Design restoration: [modality-pipelines.md](references/modality-pipelines.md), [euv-component-mapping.md](references/euv-component-mapping.md), [pixel-1to1-qa-protocol.md](references/pixel-1to1-qa-protocol.md)
- Macros and core: [api-macros.md](references/api-macros.md), [api-core.md](references/api-core.md), [api-fonts.md](references/api-fonts.md)
- Reactivity, scene, and layout: [reactive.md](references/reactive.md), [scene.md](references/scene.md), [layout.md](references/layout.md), [api-runtime-layout.md](references/api-runtime-layout.md)
- Rendering: [render.md](references/render.md), [api-render-gpu.md](references/api-render-gpu.md)
- Game, media, and Blender: [api-game3d.md](references/api-game3d.md), [api-media-system.md](references/api-media-system.md), [api-blender.md](references/api-blender.md)
- Platforms: [platform.md](references/platform.md), [api-platform.md](references/api-platform.md)
- CLI, docs, automation, benchmarks: [api-cli.md](references/api-cli.md), [api-docs.md](references/api-docs.md), [api-automation.md](references/api-automation.md), [api-benchmarks.md](references/api-benchmarks.md)
- Safety and failures: [crash-prevention.md](references/crash-prevention.md), [pitfalls.md](references/pitfalls.md)

### Shortest Path and Error Handling

1. Confirm `git rev-parse HEAD`, root version, and `cargo metadata --no-deps --format-version 1` match this baseline and the crate table.
2. Import core types/macros from `euv` and components/themes/hooks from `euv_ui`; pre-bind valid styles, then compose `view!` or `EuvAiDynamicUi`.
3. For Markdown/HTML preview, use `EuvCodeBlock` with explicit `Markdown`/`Html` or filename-recognized `Auto`; use `default_preview` and `.allow_preview(false)`. The standalone HTML preview renderer is crate-private.
4. On compile errors, use [pitfalls.md](references/pitfalls.md) and the cited source. On layout/paint defects, inspect every anomaly finding. On unavailable metrics, preserve `unobservable` with the real reason and run the intended live/device probe.

## 3. Verification & Delivery

```sh
cargo run --profile cli-fast -p euv-cli --bin euv -- fmt
cargo run --profile cli-fast -p euv-cli --bin euv -- fmt
crate fmt
crate fmt
cargo run --profile cli-fast -p euv-cli --bin euv -- fmt --check
crate fmt --check && cargo fmt --all -- --check
python3 -B scripts/package_version.py
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo clippy --manifest-path benchmarks/Cargo.toml --all-targets --no-default-features -- -D warnings
cargo test -p euv-ui --no-default-features
python3 -B scripts/test/workspace_tests.py cli-fast
python3 -B scripts/test/ui_verify.py showcase --suite quick --json-out target/ui/quick.json --timeout 900
python3 -B scripts/test/hot_update_e2e.py --json-out dist/e2e/hot-update-e2e.json
cargo test --all-features --workspace
cargo test --workspace --exclude euv-cli --no-default-features
cargo run --release -p euv-cli --bin euv -- verify --suite all --viewports --baseline benchmarks/observability/baselines/v1.json --json-out /tmp/euv-verify.json
python3 benchmarks/observability/scripts/validate_verify_protocol.py --baseline benchmarks/observability/baselines/v1.json /tmp/euv-verify.json
python3 benchmarks/observability/scripts/validate_report.py --self-test
python3 -B scripts/test/coverage_runner.py crate coverage --profile coverage --line-threshold 78 --branch-threshold 58 --inc-line-threshold 90 --inc-branch-threshold 70 --base-ref origin/master --json-out dist/coverage/coverage-report.json --show-missed
./scripts/test/e2e-all.sh
```

- CI and hooks export `CARGO_INCREMENTAL=0`; `dev`, `release`, `test`, `bench`, `cli-fast`, and `coverage` disable incremental compilation. Keep `dev`/check profiles fast and unoptimized (or use `cli-fast` for `euv-cli`) while `release` stays optimized for release verification and baselines. CI sets `RUST_TEST_THREADS=1` and uses `scripts/test/workspace_tests.py` for serial timing-sensitive phases. Use existing `euv-automation` replay/verify surfaces ([verification.md](references/verification.md), [api-automation.md](references/api-automation.md)); monitor exact-head CI asynchronously, continue independent iteration while checks run, and fold failures into the next iteration.
- Coverage minima are full line `78%`, full branch `58%`, incremental line `90%`, and incremental branch `70%`. Stage 4 scans only `euv-showcase` native/WASM debug and default-release artifacts; inspect distribution workflows separately.
- Bump `[workspace.package].version`, run `crate sync`, and verify internal `[workspace.dependencies]` pins plus client build scripts in `scripts/build/`.
- Deliver through the authorized route with hooks-verified English commits, verified CI, and a clean merge. Never bypass hooks, fabricate passing data, stage unrelated changes, or claim unexercised runtime behavior.
