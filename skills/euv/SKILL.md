---
name: euv
description: "Use when developing, refactoring, or releasing the euv native Rust UI monorepo: workspace architecture, declarative macros, state, UI chrome, rendering, OTA, automation, and verification gates. Excludes unrelated Rust projects."
license: MIT
---

# Euv Architecture and Engineering Standards

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery · §4 References

Source baseline: `euv` `0.53.0` at `e53efbb2652b2c88865327645b8037aafa9ebbbb`. Re-check the target checkout HEAD before applying version-sensitive commands.

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance, and `~/.agents/skills/git-standards` plus `~/.agents/skills/gh-pr-creation-workflow` for commits and PRs.
2. **Root-Cause Redesign Over Patchwork**: Fix architectural, layout, rendering, and API flaws at their source rather than layering workarounds across themes, components, or platforms.
3. **Human Documentation Isolation**: Keep root `README.md`, crate `README.md` files, and user docs strictly free of `AGENTS.md`, `.agents/`, or AI skill references; follow the fixed `README.md` templates in `~/.agents/skills/agents-standards`.
4. **Native Rendering Architecture**: Preserve the zero-VDOM retained scene graph. Native backends use direct OS APIs; Web uses Canvas/WebGPU/WebGL2, and embedded WebView hosting is an optional bridge rather than the default UI path. Root `euv` re-exports `euv-core` and `euv-macros` (plus wasm bindings on `wasm32`), never `euv-ui`.
5. **Source-Before-Example**: Verify public names, signatures, features, and target gates in the current checkout. Examples that were not compiled must be labelled unverified; never invent API to make a snippet look complete.

## 2. Project Architecture & Standards

### Workspace Crate Boundaries

| Crate             | Path           | Architectural Responsibility                                                                          |
| :---------------- | :------------- | :---------------------------------------------------------------------------------------------------- |
| `euv`             | `src/`         | Umbrella facade crate re-exporting `euv-core` and `euv-macros` (never re-exports `euv-ui`)            |
| `euv-core`        | `core/`        | Reactivity, retained scene, deterministic serial/parallel/SoA layout, fonts, renderers, game/media, runtime services, OTA |
| `euv-macros`      | `macros/`      | Zero-cost declarative UI, style, reactive, lifecycle, event, and `Props` procedural macros            |
| `euv-ui`          | `ui/`          | Separate component crate, 17-scheme design system, 20 component source modules, chrome policy, router, 3D viewport |
| `euv-cli`         | `cli/`         | Multi-target build/dev CLI with 48 `TargetArg` selectors, 38 concrete targets and 36 production plans; docs, Hyperlane OTA, Blender assets, layered `euv fmt` |
| `euv-docs`        | `docs/`        | Native viewer, static HTML/SVG generator, compressed bundles, multi-locale WASM site builder         |
| `euv-automation`  | `automation/`  | AI Schema v1/v2 introspection, layout anomaly auditor, E2E record/replay, debug-only dev bridge       |
| `euv-performance` | `performance/` | CPU/GPU/allocation/TTFF benchmarks, 14-entry stress matrix, six-case parallel A/B suite               |
| `euv-example`     | `example/`     | Cross-platform showcase exercising `euv`, `euv-ui`, automation, 2D/3D, media, and OTA                  |

### Core Engineering Standards

- **Macros, State & Naming**: Pre-bind named `style!` blocks outside `view!` using keyless one-rule-per-line typed rules with zero semicolons; `view!` accepts a `Style` value or style-function call, not inline style blocks/macros/builder chains. Keep multi-statement closures outside macros and proc-macro expansions minimal with zero emitted `use` statements. When a custom component accepts style overrides, model them as `style: Option<Style>`; mutate reactive state via `.set(...)` / `.set_if_changed(...)`; prefer Lombok accessors over `self.field`; enforce semantic English naming and fresh `///`/`//!` docstrings.
- **View Construction**: `view!` owns the ambient `Context`; struct components use named props inside `view!`, while lowercase component functions may take constructor arguments. Use `for`/`if`/`match` for structure, `bind_children` for reactive subtrees, `bind_style`/closure text for reactive values, and `CanvasCaching` for retained canvases. Loose CSS-like properties and inline style blocks are compile errors.
- **UI Design, Themes & Motion**: Never hardcode visual literals in business pages; resolve interactive states through unified theme tokens and check WCAG contrast in both Light and Dark schemes without hover-only border mutations; route shell chrome and fullscreen overlays through safe-area policies and avoid layout shifts; reveal hidden top/bottom navigation chrome automatically on route transitions; use strictly monotonic zero-overshoot overlay transitions with LIFO dismissal and consistent scroll chaining.
- **Rendering, 3D/Fluid & Lifecycle**: Thread physical `scale_factor` across text, vector, and canvas rendering; avoid steady-state allocations in hot rendering, layout, and game loops and verify with allocation benchmarks; maintain solid 3D collision without overlapping static world geometry; park frame pumping while background-frozen on targets that expose lifecycle events, then resume without losing state.
- **Automation, E2E & Observability**: Keep the live automation bridge native-debug-only; release and `wasm32` builds use the zero-sized no-op `DevAutomationBridge` stub. Enforce same-frame captures, secret/pixel redaction, strict unique-locator and occlusion checks, and assertion-preserving locator migrations; emit truthful schema-validated observability reports (never fake zeros for unobservable metrics) meeting high-refresh release budgets.
- **OTA & Layered Tooling**: Maintain `WasmComponent` and `DeclarativeData` OTA tracks on supported targets and verify the target matrix; keep `euv fmt` layered on `crate-cli` with double-run idempotency.

## 3. Verification & Delivery

```sh
crate fmt --check
cargo run --profile cli-fast -p euv-cli -- fmt --check
cargo fmt --all -- --check
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo clippy --manifest-path performance/Cargo.toml --all-targets --no-default-features -- -D warnings
cargo test -p euv-ui --no-default-features
cargo test --all-features --workspace
cargo run -p euv-example -- --headless --software
cargo run -p euv-docs -- --headless
./scripts/test/e2e-all.sh
```

- Pass all Rust, dependency-order, and pure-English gates in `~/.agents/skills/rust-standards` and `~/.agents/skills/git-standards`.
- Bump `[workspace.package].version`, run `crate sync`, and verify internal `[workspace.dependencies]` pins plus client build scripts with `cargo metadata --no-deps --format-version 1`.
- Deliver via feature branch, hooks-verified English commits, verified CI, and clean squash-merge per `~/.agents/skills/gh-pr-creation-workflow`.
- On failure, fix the source or the exact stale documentation; do not bypass hooks, fabricate passing output, or claim device/GPU behavior that was not exercised.

## 4. References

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
