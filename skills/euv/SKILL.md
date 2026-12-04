---
name: euv
description: "Use when developing, refactoring, or releasing the euv native Rust UI monorepo: workspace architecture, declarative macros, state, UI chrome, rendering, OTA, automation, and verification gates. Excludes unrelated Rust projects."
license: MIT
---

# Euv Architecture and Engineering Standards

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/agents-standards` for `AGENTS.md` and `README.md` governance, and `~/.agents/skills/git-standards` plus `~/.agents/skills/gh-pr-creation-workflow` for commits and PRs.
2. **Root-Cause Redesign Over Patchwork**: Fix architectural, layout, rendering, and API flaws at their source rather than layering workarounds across themes, components, or platforms.
3. **Human Documentation Isolation**: Keep root `README.md`, crate `README.md` files, and user docs strictly free of `AGENTS.md`, `.agents/`, or AI skill references; follow the fixed `README.md` templates in `~/.agents/skills/agents-standards`.
4. **Zero-Cost Native Architecture**: Preserve `euv`'s zero-WebView, zero-DOM, zero-VDOM direct-OS-API architecture across Web, Mobile, Desktop, HarmonyOS, Wearables, MiniApps, QuickApps, and Terminal. Root `euv` re-exports `euv-core` and `euv-macros` only (never `euv-ui`).

## 2. Project Architecture & Standards

### Workspace Crate Boundaries

| Crate             | Path           | Architectural Responsibility                                                                          |
| :---------------- | :------------- | :---------------------------------------------------------------------------------------------------- |
| `euv`             | `src/`         | Umbrella facade crate re-exporting `euv-core` and `euv-macros` (never re-exports `euv-ui`)            |
| `euv-core`        | `core/`        | Core runtime: reactivity, layout, scene tree, fonts, GPU/software/terminal renderers, game/media, OTA |
| `euv-macros`      | `macros/`      | Zero-cost declarative UI, style, reactive, lifecycle, event, and `Props` procedural macros            |
| `euv-ui`          | `ui/`          | Standalone adaptive component library, theme system, responsive shell/chrome policy, router, rich UI  |
| `euv-cli`         | `cli/`         | Multi-target build/dev CLI, layered `euv fmt` formatter, and embedded OTA update server               |
| `euv-docs`        | `docs/`        | Zero-JS static and multi-locale WASM documentation site generator and viewer                          |
| `euv-automation`  | `automation/`  | Headless UI automation, layout anomaly auditor, E2E record/replay, and debug-only AI bridge           |
| `euv-performance` | `performance/` | Reproducible CPU/GPU/allocation/TTFF benchmarks, high-Hz stress matrix, and observability reports     |
| `euv-example`     | `example/`     | Modular cross-platform reference showcase application exercising `euv` and `euv-ui`                   |

### Core Engineering Standards

- **Macros, State & Naming**: Pre-bind every `style!` outside `view!` using keyless one-rule-per-line typed rules with zero semicolons; keep multi-statement closures outside macros; keep proc-macro expansions minimal with zero emitted `use` statements; derive `Props` with `style: Option<Style>` on custom components; mutate reactive state strictly via `.set(...)` / `.set_if_changed(...)`; prefer Lombok accessors over `self.field`; enforce semantic English naming and fresh `///`/`//!` docstrings.
- **UI Design, Themes & Motion**: Never hardcode visual literals in business pages; resolve interactive states through unified theme tokens with WCAG contrast across Light/Dark schemes without hover border mutations; route shell chrome and fullscreen overlays through safe-area policies with zero layout shift; reveal hidden top/bottom navigation chrome automatically on route transitions; use strictly monotonic zero-overshoot overlay transitions with LIFO dismissal and universal scroll chaining.
- **Rendering, 3D/Fluid & Lifecycle**: Thread physical `scale_factor` across text, vector, and canvas rendering; keep hot rendering, layout, and game loops steady-state allocation-free and flicker-free; maintain solid 3D collision without overlapping static world geometry; suspend continuous work to 0% CPU/GPU in background and resume losslessly.
- **Automation, E2E & Observability**: Strip debug automation bridges to zero bytes in release and WASM builds; enforce same-frame captures, secret/pixel redaction, strict unique-locator and occlusion checks, and assertion-preserving locator migrations; emit truthful schema-validated observability reports (never fake zeros for unobservable metrics) meeting high-refresh release budgets.
- **OTA & Layered Tooling**: Maintain dual-track dynamic OTA parity across targets and keep `euv fmt` layered on `crate-cli` with double-run idempotency.

## 3. Verification & Delivery

```sh
cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt && cargo run -p euv-cli -- fmt --check
crate fmt && cargo fmt --all -- --check
cargo clippy -p euv-ui --no-default-features --all-targets -- -D warnings
cargo clippy --all-features --workspace --all-targets -- -D warnings
cargo clippy --manifest-path performance/Cargo.toml --all-targets -- -D warnings
cargo test -p euv-ui --no-default-features
cargo test --all-features --workspace
./scripts/test/e2e-all.sh
```

- Pass all Rust, dependency-order, and pure-English gates in `~/.agents/skills/rust-standards` and `~/.agents/skills/git-standards`.
- Bump `[workspace.package].version`, internal `[workspace.dependencies]` pins in `Cargo.toml`, and client build scripts in `scripts/build/`.
- Deliver via feature branch, hooks-verified English commits, verified CI, and clean squash-merge per `~/.agents/skills/gh-pr-creation-workflow`.
