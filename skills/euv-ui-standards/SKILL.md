---
name: euv-ui-standards
description: "Use when authoring or reviewing euv-ui pages, components, ThemeTokens, keyless style!, view!, hover/contrast parity, overlays, soft-keyboard clearance, safe area, or shell layout. Excludes CSS registries and renderer internals."
license: MIT
---

# Euv UI Architecture and Component Standards

Source baseline: `euv` `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`. Re-check the checkout before relying on versions, counts, cfg gates, or APIs.

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Global Skill Interlocks**: Apply `~/.agents/skills/rust-standards` before editing any `.rs` or `Cargo.toml` file, `~/.agents/skills/euv` for workspace macro/state boundaries, `~/.agents/skills/euv-verify-protocol` to validate every UI/interaction/visual change via deterministic protocol data, and `~/.agents/skills/euv-design-restoration` for 1:1 multimodal design restoration. Never introduce legacy CSS registries, DOM templates, or WebView workarounds.
2. **Pure-Component Page Assembly**: Compose business and showcase pages strictly from canonical `euv-ui` primitives (`EuvPageScaffold`, `EuvSection`, `EuvSettingRow`, `EuvStreamingMarkdown`, `EuvDataGrid`, `EuvSceneStudio`, `EuvCard`, `EuvField`, `EuvActionRow`, `EuvHeader`, `EuvStatGrid`) rather than hand-built container boilerplate or hardcoded visual literals.
3. **Strict Hover-Invariant Text & Borders Across 34 Themes**: Resolve live tokens via `use_live_tokens` / `live_tokens_untracked` (never capture stale mount-time tokens inside `bind_children`) and route all interactive states through `ThemePalette::surface(SurfaceRole)` and `interaction_colors(InteractionRole, active, hovered, pressed)`. Hovering or pressing ANY interactive control MUST keep foreground text color (`hover.fg == idle.fg`, `pressed.fg == idle.fg`) and border width/color (`hover.border == idle.border`, `pressed.border == idle.border`) bit-exact, applying ONLY a WCAG `>= 4.5:1`-preserving background tint (never translucent accent halos around cards).
4. **Uniform Fullscreen, Toolbar Parity, Smooth Transitions & Auto-Reset Copy Feedback**: Standardize every fullscreen toggle (`EuvFullscreenButton`), sibling toolbar button, and header bar across charts, code blocks, Mermaid diagrams, tables, studios, showcase pages, and docs topbars on the canonical fullscreen surface/style helpers and unified header surfaces. Every fullscreen portal MUST animate enter/exit smoothly with monotonic opacity and scale transitions and immediately disable pointer interception on exit. Every copy control MUST display transient copied confirmation and automatically restore its resting icon/label via cross-platform timeout scheduling (canceling timers on unmount). Keep game viewports (`/game`, `/game3d`, `/water`, and individual studio viewport frames) strictly single-button.
5. **Input Fidelity, Inline Pill Alignment & Adaptive Layout Discipline**: Single-line clipped inputs MUST preserve natural glyph spacing without horizontal compression, maintain placeholder-to-caret clearance when focused, and pan horizontally to follow the caret. Inline pills (badges, tags, keyboard hints, markers, external links, inline code) MUST use content-hugging width (`Length::FitContent`) instead of `AlignSelf::Start` so they never stretch inside columns while staying strictly vertically centered alongside sibling controls in flex rows. Horizontal split panes and adaptive layout containers MUST size naturally to content height; data-grid toolbar actions (Clear, Mark all read) MUST use bordered `Outline` buttons and selection checkboxes MUST render centered vector checkmarks.
6. **Zero Overlay Flicker, Blur Isolation, Docs Navigation & Clean Chrome**: Moving the pointer across ANY translucent portal overlay (Markdown image lightbox, modal, drawer, sheet, fullscreen chart/diagram) MUST produce `0` RGB color drift and zero flicker. Isolate `BackdropBlur` strictly below navbars and drawers, reveal hidden top/bottom chrome automatically on route transitions, and enforce crisp unclipped luminous-light app icons across all targets. Native `euv-docs` navigation MUST derive the canonical home route, use the recursive catalog tree as the sidebar source, and open the mobile catalog through its dedicated drawer sentinel rather than inventing a `/directory` route.
7. **AI-First Protocol Verification**: Verify every UI and interaction invariant through deterministic runtime protocol data (`verify_protocol`, `display_snapshot`, `event_trace`, `runtime_telemetry`, `panic_forensics`) with real unit/stress assertions; treat screenshots strictly as fail-only auxiliary evidence.

## 2. Project Architecture & Standards

### Typed Tokens, Declarative Macros & Component Composition

- **Keyless `style!` & Explicit Flex Direction**: Pre-bind every `Style` outside `view!` using keyless one-rule-per-line typed rules with zero semicolons. `row` / `column` mounting enforces direction for the initial style; because `bind_style` replaces the whole style later, reactive row/column styles must declare `FlexDirection::Row` / `FlexDirection::Column` explicitly.
- **Core & Studio Components**: Keep props in flat `ui/src/component/<module>/struct.rs` files or nested kit paths such as `layout_kit/scaffold/struct.rs` and `forms_kit/selectors/struct.rs`; keep behavior in sibling `impl.rs` / `fn.rs`, returning `NodeId` mounted into the ambient `SceneTree`. Use `EuvButton::fill(true)` for equal-flex horizontal action rows; for full-width buttons in a `column`, set `Width(Length::Percent(100.0))` or rely on `AlignItems::Stretch`. Wrap multi-action groups in `EuvActionRow` (at most one `Primary` button), stretch left accent bars beside wrapping titles (`AlignItems::Stretch` on row + `AlignSelf::Stretch` + `MinHeight`), keep `EuvWebViewSheet` headers compact on one row without a repeated protocol badge, and defer native WebView opening until the slide-up settles (`webview_frame0_native_dispatches == 0`). Use `EuvViewport3D` for hardware PBR and `EuvSceneStudio` for viewport/inspector/telemetry composition; shared copy-on-write mesh/BVH state belongs to `World3D` / core and is exposed through its accessors, not viewport props.
- **Single Route Table**: Register showcase pages exclusively in `SHOWCASE_ROUTES` (`example/src/pages/shell/const.rs`) so sidebar navigation, command palette, breadcrumbs, and anomaly audits stay synchronized from one source of truth.

### Shell, Safe Area, Overlays & Interaction Invariants

- **Responsive Shell & Safe Area**: Distinguish `EuvAppShell` layout modes (`EuvShellLayoutMode`) from `Breakpoint`, keep topbar theme/mode/settings controls synchronized live and across `PageRetention::Freeze`, and keep `SafeAreaInsets.bottom` strictly free of `ime.bottom`. Hide the floating mobile bottom dock when the soft keyboard is visible and apply temporary scroll clearance lifting focused inputs `>= 16dp` above the keyboard top, re-clamping cleanly on hide with zero trailing void.
- **Overlays, Transitions & Scroll**: Mount overlay content once and toggle `Signal<bool>`, register every modal, drawer, sheet, picker, popover, and fullscreen portal on `EuvOverlayStack`, and call `tree.clear_subtree_hover(...)` on close. Use `SceneTree::cancel_node_transitions(node)` for chrome/ancestor nodes whose descendant transitions must survive; do not blanket-cancel a shared subtree during route switches or lifecycle pauses. Router wrapper teardown may intentionally cancel that wrapper's subtree. Never set `StopScrollPropagation(true)` on inline scrollables; enforce continuous smooth scrolling, `0.0000px` scrollbar grab stability, and monotonic zero-overshoot transitions.
- **Accessibility & Idle Power**: Expose bg-only hover plus `A11yRole` and `a11y_label` on every interactive control (`focusable: true` + `on_pointer_leave` + `on_pointer_cancel` on interactive keypads), and settle static routes cleanly to `Idle` with no continuous frame loop (`0.0` FPS; measure near-zero CPU rather than claiming an unmeasured exact percentage).

### References

- Verification protocol & non-regression gates: `~/.agents/skills/euv-verify-protocol`
- Theme and design tokens: [design-tokens.md](references/design-tokens.md)
- Component and route templates: [component-templates.md](references/component-templates.md)
- Cross-platform runtime patterns: [cross-platform-runtime.md](references/cross-platform-runtime.md)
- Rich content and public component index: [rich-content.md](references/rich-content.md)

## 3. Verification & Delivery

```sh
cargo check -p euv-ui -p euv-docs -p euv-example
cargo test -p euv-ui --lib theme::
cargo test -p euv-ui --lib components::
cargo test -p euv-ui --lib chrome_policy::
cargo test -p euv-docs && cargo test -p euv-example
cargo run -p euv-cli -- verify --suite ui --json-out /tmp/euv-verify-ui.json
cargo run -p euv-cli -- verify --suite interaction --json-out /tmp/euv-verify-interaction.json
python3 performance/observability/scripts/validate_verify_protocol.py --baseline performance/observability/baselines/v1.json /tmp/euv-verify-ui.json
```

- Confirm zero `UiAnomalyAuditor` errors, zero hover text/border mutations across all 34 theme pairs, zero translucent overlay pointer-move RGB drift, uniform fullscreen buttons, single-button game viewports, and zero uncaptured panics across all 27 `SHOWCASE_ROUTES` entries at compact and desktop viewport sizes in Light and Dark modes.
- Complete full workspace formatting, clippy, and protocol verification per `~/.agents/skills/euv` and `~/.agents/skills/euv-verify-protocol`.
