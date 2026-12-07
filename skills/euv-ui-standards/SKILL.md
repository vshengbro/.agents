---
name: euv-ui-standards
description: "Use when authoring or reviewing euv-ui pages, components, ThemeTokens, style!, view!, hover/contrast, overlays, keyboard clearance, safe area, shell layout, or protocol verification. Excludes CSS and renderer internals."
license: MIT
---

# Euv UI Architecture and Component Standards

Source baseline: `euv` `2e40c5e0e8c6eda202747ced6f68f339177fcee1` / `0.59.1`. Re-check the checkout before relying on versions, counts, cfg gates, or APIs.

## Index

§1 Mandatory Rules · §2 Source-Backed Architecture · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/euv` for workspace macro/state boundaries, `~/.agents/skills/euv-verify-protocol` for protocol validation, and `~/.agents/skills/euv-design-restoration` for 1:1 multimodal restoration. Never introduce CSS class registries, DOM templates, or WebView workarounds.
2. **Correct Crate Boundary**: Root `euv` re-exports `euv-core` and `euv-macros` only (plus wasm support crates on wasm32), never `euv-ui`. Application code imports core/macro types from `euv::*` and components/tokens/hooks from `euv_ui::*`. `ThemeMode`, `Signal`, `Style`, `NodeId`, and `TextSelectMode` come from `euv`; `euv-ui` explicitly re-exports only `euv::TextSelectMode`.
3. **Pure-Component Page Assembly**: Compose business and showcase pages from canonical `euv-ui` primitives (`EuvPageScaffold`, `EuvSection`, `EuvSettingRow`, `EuvStreamingMarkdown`, `EuvDataGrid`, `EuvSceneStudio`, `EuvCard`, `EuvField`, `EuvActionRow`, `EuvHeader`, `EuvStatGrid`) rather than hand-built container boilerplate or hardcoded visual literals.
4. **Live Tokens & Hover-Invariant Paint**: Resolve tokens with `use_live_tokens` / `live_tokens_untracked`; never capture stale mount-time tokens inside `bind_children`. Route interactive states through `ThemePalette::surface(SurfaceRole)` and `interaction_colors(InteractionRole, active, hovered, pressed)`. Across all 34 `(DesignScheme, ThemeMode)` pairs and all 9 interaction roles, hover/press MUST preserve foreground and border bit-exactly and mutate only a WCAG `>= 4.5:1`-safe background tint.
5. **Canonical Chrome, Toolbar & Copy Feedback**: Use `EuvFullscreenButton` and the public toolbar helpers (`resolve_toolbar_header_surface`, `resolve_toolbar_action_surface`, `toolbar_action_button_style`, `mount_toolbar_icon_button`, `mount_toolbar_label_button`) for consistent header/action surfaces. Fullscreen portals use monotonic enter/exit transitions. Copy feedback uses `schedule_copy_feedback_reset` with `COPY_FEEDBACK_RESET_MS = 1800`; cancel pending timers on unmount.
6. **Input, Overlay, Safe-Area & Docs Invariants**: Keep single-line inputs uncompressed with caret panning and focus clearance; size inline pills with `Length::FitContent`; guarantee zero pointer-move RGB drift over translucent portals; isolate `BackdropBlur` below chrome; keep `SafeAreaInsets.bottom` free of `ime.bottom`; lift focused inputs at least 16 dp above the soft keyboard; register overlays on `EuvOverlayStack` and clear subtree hover on close. Native docs use `DocsViewerState::home_route()`, the real `/directory` route, project-scoped sidebars, and `DOCS_BNAV_CATALOG_ROUTE` only as the mobile drawer sentinel.
7. **AI-First Protocol Verification**: Verify UI/interaction invariants through deterministic runtime protocol data (`verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`) with real unit/stress assertions. Screenshots are fail-only diagnostics. Never fabricate zeros: required metrics use `MeasuredValue::measured`; genuinely unavailable live-only metrics use `unobservable` with a non-empty reason.

## 2. Source-Backed Architecture

- **Counts**: 17 schemes × 2 modes = 34 theme pairs; 27 public component modules; 29 example page modules (`common` and `shell` included) but 27 `SHOWCASE_ROUTES` entries. A page module is not automatically a route.
- **Themes**: `DesignScheme::all()` returns 17 variants. `ThemeTokens::resolve(scheme, mode)` copies from the public `THEME_TOKENS_LUT`; `ThemeKey::{new, from_tokens, lut_index, from_lut_index, resolve, resolve_static}` provides compact lookup. `THEME_PALETTE_LUT` is crate-private. `euv-ui` has no `theme-*` Cargo features in 0.59.1; scheme selection is runtime.
- **Macros**: `euv` exports `view!`, `style!`, `var!`, `watch!`, `computed!`, `state!`, `emit!`, `on!`, `#[euv]`, `#[event]`, `#[store]`, `#[component]`, and `#[derive(Props)]`. `style!` is keyless, one typed rule per line, no semicolons; bind styles before `view!`. Reactive row/column styles must state `FlexDirection` explicitly.
- **Components**: Props live in `ui/src/component/<module>/struct.rs` or kit paths such as `layout_kit/scaffold/struct.rs`; behavior lives in sibling `impl.rs` / `fn.rs`. Components mount into the ambient `Context` and return `NodeId`. See [public-api.md](references/public-api.md) for the complete module index and non-component exports.
- **Shell & Overlays**: Distinguish `EuvShellLayoutMode` (`<960` Mobile, `>=960` Desktop) from `Breakpoint` (`<768` Compact, `768..1024` Medium, `>=1024` Expanded). Mount overlay content once and toggle signals. Use node-scoped `SceneTree::cancel_node_transitions(node)`; never blanket-cancel a shared ancestor during route switches.
- **Routes**: Register showcase pages only in `example/src/pages/shell/const.rs::SHOWCASE_ROUTES`; sidebar, command palette, breadcrumbs, and anomaly audits derive from it. `ensure_showcase_routes_registered()` calls `router.route_component(...)`; do not add a second match table.
- **Accessibility & Idle**: Expose `A11yRole`, `a11y_label`, and focusability on interactive controls. Audit existing controls rather than assuming compliance (`EuvSelect` and `EuvCombobox` trigger rows still lack explicit a11y props). Static routes settle to `Idle` with `0.0` presented FPS; measure CPU instead of inventing a percentage.

### References

- Public API, component modules, hooks, router, chrome policy, macros: [public-api.md](references/public-api.md)
- Theme and design tokens: [design-tokens.md](references/design-tokens.md)
- Component and route templates: [component-templates.md](references/component-templates.md)
- Cross-platform runtime patterns: [cross-platform-runtime.md](references/cross-platform-runtime.md)
- Rich content and component index: [rich-content.md](references/rich-content.md)
- CLI help, protocol schema, metric gates, baselines, test scope: [verification.md](references/verification.md)

## 3. Verification & Delivery

Run from the euv source workspace:

```sh
cargo check -p euv-ui -p euv-docs -p euv-example
cargo test -p euv-ui --lib
cargo test -p euv-docs
cargo test -p euv-example
cargo run -p euv-cli --bin euv -- verify --suite all \
  --baseline performance/observability/baselines/v1.json \
  --json-out /tmp/euv-verify-ui.json
python3 performance/observability/scripts/validate_verify_protocol.py \
  --baseline performance/observability/baselines/v1.json /tmp/euv-verify-ui.json
```

- Require `verdict == "pass"`, all required suites `pass`, 34 measured theme pairs, zero UI/interaction violations, and no performance/visual baseline regression. Headless CPU must report `idle_cpu_percent`, `gpu_validation_errors`, and `console_errors` as `unobservable`; live-bridge verification is required for those measurements.
- Protocol probes use synthetic verify scenes; they do not traverse `SHOWCASE_ROUTES`. All-route coverage comes from `euv-example` tests: 27 static routes plus injected `/promo-live` at three viewports, a separate 27-route × 4-viewport × Light/Dark anomaly/idle audit, and fullscreen matrices. Do not claim a 34-theme × 27-route runtime sweep unless a test actually performs it.
- Confirm zero `UiAnomalyAuditor` errors, zero hover text/border mutations, zero portal RGB drift, unified fullscreen buttons, single-button game viewports, and zero uncaptured panics. Platform-specific WebView/IME/GPU behavior requires device or live-bridge evidence.
- Complete workspace formatting, clippy, and release verification per `~/.agents/skills/euv` and `~/.agents/skills/euv-verify-protocol`.
