# EUV UI Design, Interaction, and Production Quality Standards

Source baseline: `euv` `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.

This standard defines the mandatory UI, interaction, overlay, cross-platform consistency, and performance rules for building high-craft applications with `euv` and `euv-ui` (including `euv-example`, `euv-docs`, and downstream apps). Following this document lets engineers assemble polished, flicker-free, cross-platform interfaces rapidly without layout regressions.

## 1. Floating Overlay & Dropdown Discipline (Zero Reflow, Zero Collapse Blank)

Every expandable popup attached to a trigger — including `EuvSelect`, `EuvMultiSelect`, `EuvRichSelect`, `EuvCombobox`, `EuvAutocomplete`, `EuvMentionInput`, `EuvDatePicker`, `EuvDateRangePicker`, `EuvDropdown`, `EuvPopover`, `EuvNavigationMenu`, `EuvContextMenu`, and `EuvHoverCard` — MUST obey these invariants:

1. **Top-Layer Portal Only (Never In-Flow)**:
   - Mount the dropdown or popup panel inside a `NodeKind::Portal` (`portal { ... }`) positioned with `Position::Fixed` and driven by `bind_floating_portal_effect`, `mount_floating_portal_backdrop`, and `attach_floating_portal_close_keys`.
   - NEVER mount a dropdown, suggestion list, date-range calendar, or navigation menu panel as an in-flow child (`Position::Relative`) of the trigger wrapper. In-flow dropdowns push sibling controls down on open and cause layout thrash across the page.
2. **Zero Transient Blank Space on Collapse**:
   - NEVER run an opacity/slide exit transition with `hide_on_complete = true` on an in-flow node: while the exit animation runs, the node becomes invisible yet retains its full layout height, leaving a jarring blank gap until the transition finishes.
   - Because floating popups live in `Position::Fixed` top-layer portals, their open/close `slide_fade` transitions (`MOTION_STANDARD_SECS`, `MOTION_EASE_ENTER` / `MOTION_EASE_EXIT`) never occupy sibling layout space at any frame — neither when open, nor mid-close, nor after close.
3. **Viewport Clamping, Flip, & Safe Areas**:
   - Position popups from `tree.node_screen_bounds(trigger)` clamped to `(viewport, safe_area)` with `FLOATING_PORTAL_EDGE_MARGIN` and `FLOATING_PORTAL_GAP`.
   - Automatically flip above the trigger when vertical room below is insufficient (`avail_below < desired_h && avail_above > avail_below`), and cap panel height with internal scrolling (`Overflow::Scroll`) when content exceeds remaining viewport height.
   - Re-anchor on viewport resize or safe-area change, and sync position immediately when mounted with `init_open = true`.
4. **Input & Dismissal Closure**:
   - On close, immediately set `PointerEvents::None` on both the portal and backdrop, clear subtree hover (`clear_subtree_hover`), and cancel prior transitions before starting the exit animation.
   - Support click-outside dismissal via the transparent backdrop portal (`z_index - 1`), `Escape` / `Back` dismissal on trigger and popup, and `EuvOverlayStack::bind_signal` stacking coordination.
   - Keep backdrops and sheets symmetric: half-sheets, drawers, dialogs, and popovers MUST animate both enter AND exit smoothly without snapping.

## 2. Visual System, Tokens, & Hover Invariance

1. **Theme Tokens First**:
   - Resolve every color, radius, control height, border, and shadow from `ThemeTokens` (`live_tokens_untracked` / `use_live_tokens`) across all 34 `(DesignScheme, ThemeMode)` pairs. Never hardcode palette hex colors in business pages.
   - Keep `ThemeModePreference::System` live after startup; macOS, Linux, Android, and Web backends propagate real OS/browser appearance changes rather than freezing the initial mode.
   - Guarantee WCAG 2.1 AA contrast (`>= 4.5:1` for text/controls; `>= 3.0:1` for muted indicators) via `ThemePalette::surface(role)` and `readable_foreground_on(bg)`.
2. **Strict Hover & Press Invariance**:
   - Resolve interactive surfaces with `palette.interaction_colors(role, active, hovered, pressed)`.
   - Hover and press states MUST mutate background fill ONLY — foreground ink, border width/color, font weight, and text geometry MUST remain bit-exact invariant.
   - Translucent portal overlays MUST exhibit zero pointer-move color-shift or flicker.
3. **Spacing, Concentric Geometry, & Control Rhythm**:
   - Follow the 4 px spacing scale (`SPACE_XS = 4`, `SPACE_SM = 8`, `SPACE_MD = 12`, `SPACE_LG = 16`, `SPACE_XL = 20`, `SPACE_2XL = 24`) and equal-inset container padding (`CONTROL_INSET`).
   - Compute nested corner radii concentrically (`concentric_radius(outer_radius, inset)`) so inner active pills/items align cleanly inside outer frames.
   - Standardize interactive heights to `control_sm` (30 px), `control_md` (36 px), and `control_lg` (44 px); align sibling toolbar actions to unified `OutlineSurface` styling and consistent spacing from top navigation bars.
4. **Balanced Grids & Action Rows**:
   - Distribute homogeneous card/button grids evenly with `EuvResponsiveGrid::resolve_balanced_columns` and `Flex::Grow(FlexFactor::One)`, preferring even column counts (`2`, `4`, ...).
   - Avoid single-item orphan wraps; when wrapping leaves a partial final row, stretch its items across `100%` container width for visual balance.
   - Allow at most ONE `Primary` CTA per `EuvActionRow`; pair secondary actions with `Outline` or `Secondary` variants.

## 3. Input, Rich Content, Media, & Documentation UX

1. **Native-Grade Input Ergonomics**:
   - Keep single-line inputs uncompressed with horizontal caret panning and clear range selection highlights.
   - Use `EuvInput::password(true)` for masked secrets and `.trailing(node)` for inline actions; the trailing slot must not overlap text or wrap, and password plaintext must stay out of accessibility snapshots.
   - Support full native keyboard shortcuts (Select All, Copy, Cut, Paste, Undo/Redo, word navigation) and right-click context menus (Copy / Cut / Paste / Select All) consistently across Desktop and Web.
   - Keep chat/composer inputs responsive even while background streams or tool runs are active, and maintain exact spacing above soft keyboards with zero post-focus vertical bounce.
2. **Code Blocks & Technical Surfaces**:
   - `EuvCodeBlock` hides expand/collapse toggles by default (`show_collapse_button = false`); when explicitly enabled, render an icon-only button rather than text labels.
   - Support caller-supplied top-right header actions constructed with `EuvCodeBlockAction::{icon,text,icon_text}` and installed via `.header_actions(...)` / `.header_action(...)`; use `.show_fullscreen_button(false)` when the built-in action is inappropriate, and ensure fullscreen code views scroll long content reliably.
   - Avoid redundant redraws of diagrams, charts, and diff views when data has not changed; never emit striped or flickering artifacts on partial updates.
3. **Media & Lightbox Ergonomics**:
   - Never distort image aspect ratios; scale proportionally to fit narrow viewports without rendering redundant alt/logo caption text beneath images.
   - Do not show intrusive loading buttons over inline images; in image lightbox modals, display only clean zoom/reset/close controls with responsive mouse-wheel zoom steps.
4. **Documentation (`euv-docs`) Consistency**:
   - Render the homepage catalog using `EuvTree` expanded to Level 1 by default.
   - Vertically center right-hand TOC entries with `Height::Min(30.0)`, `AlignItems::Center`, and a fixed 14 px centered accent bar; reserve stretched accent bars for wrapping page/Markdown headings.
   - Make top-bar breadcrumbs clickable across both fresh and cached page navigations.
   - On mobile, open the scoped project directory sidebar drawer directly from the header directory button (matching desktop scope) and omit redundant mobile bottom navigation bars.

## 4. Cross-Platform Fidelity & Motion

1. **Safe Areas & Top Chrome**:
   - Apply real physical safe-area insets only when non-zero; when no physical notch/cutout exists (such as standard mobile web viewports), top navigation bars MUST sit flush against the canvas top edge with zero extra blank margin.
   - Keep navigation bars and input bars permanently visible on Desktop and Web; enable scroll-to-hide chrome strictly on Mobile, and reveal hidden chrome automatically on route transitions.
2. **Unified Page Transitions**:
   - Non-mobile (`Desktop` / `Web`): upward fade-glide (`MOTION_MICRO_SECS`, `MOTION_EASE_ENTER`, `14 px` upward settle, opacity `0 -> 1`).
   - Mobile (`iOS` / `Android` / mobile Web): edge-to-edge horizontal slide (`MOTION_EMPHASIZED_SECS`, `MOTION_EASE_EXIT`).
3. **HiDPI & Metric Parity**:
   - Thread physical `scale_factor` through text shaping, vector paths, and canvas surfaces; use `RasterizedGlyph::advance_px()` for crisp fractional glyph placement across 1x/2x/3x displays.
   - Keep `BackdropBlur` isolated behind navbars and drawers; never apply expensive blurs to scrolling body containers.

## 5. Performance, Verification, & Quality Gates

1. **Zero-Regression Performance Discipline**:
   - Steady-state layout, paint, scroll, and animation loops MUST maintain zero unnecessary heap allocations and avoid re-measuring unchanged subtrees.
   - Move heavy media/audio/model/file work to `ResourceIsolationPool`; deliver completions through `BudgetedEventChannel` within frame budgets and read `CachedResourceSnapshot` without blocking the UI thread.
   - Wrap heavy embedded 2D/3D/canvas views in `DeferredGameScene` with `freeze()` / `resume_clean()` so route transitions never drop frames and idle scenes settle to `0.0` FPS / `~0%` CPU.
   - Back every optimization with real reproducible benchmark & stress-test measurements (`euv-performance` and client stress suites) covering all modules and interaction paths — never rely on visual guesswork or fabricated metrics.
2. **Automated UI Anomaly & E2E Gates**:
   - Every UI change MUST pass all 11 `UiAnomalyRule` checks: edge inset, clipping/overflow, safe-area collision, sibling overlap, contrast, control-height parity, scroll trapping, reactive repaint, display-list z-order, dual scroll regions, and painted-text overlap.
   - For dropdowns and overlays, automated tests MUST verify: (a) sibling bounds before open == sibling bounds while open == sibling bounds during and after close (exact `0.0 px` reflow), (b) popup stays within viewport + safe-area bounds, and (c) Escape + outside-click close cleanly.

## 6. Rapid High-Quality App Assembly Checklist

When building a new screen or application in `euv` + `euv-ui`:

1. **Shell & Routing**: Start from `EuvPage` / `EuvAppShell` (`SHELL_CONTENT_MAX_WIDTH = 1240.0` on desktop), pre-binding all `style!` blocks outside `view!` and binding closures to named local variables before passing as props.
2. **Tokens & Theme**: Provide a single reactive `UiThemeState` via `provide_theme(...)`; read `live_tokens_untracked` / `use_live_tokens` inside every dynamic subtree so Light/Dark and scheme switches repaint instantaneously.
3. **Layout Composition**: Group forms in `EuvCard` (wrapped text with `Width::Size(Length::Percent(100.0))`), multi-button groups in `EuvActionRow`, KPI summaries in `EuvStatGrid`, and card grids in `EuvResponsiveGrid`.
4. **Overlays & Inputs**: Use canonical portal-backed `euv-ui` selectors/pickers/menus (`EuvSelect`, `EuvCombobox`, `EuvAutocomplete`, `EuvDatePicker`, `EuvDateRangePicker`, `EuvPopover`, `EuvDropdown`, `EuvNavigationMenu`) — never hand-roll in-flow collapsible menus.
5. **Verification**: Run unit + E2E tests, `euv verify`, real stress benchmarks, and `rust_pre_commit.py` until exit `0` before committing.
