# EUV UI Design, Interaction, and Production Quality Standards

Source baseline: `euv` `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0` (crate names and 19-rule anomaly gate synced to `0.79.0`; initial standard captured at `20c2fc9169a8c323ad95b8e59e37413ae94c8b3f` / `0.73.27`).

This standard defines the mandatory UI, interaction, overlay, cross-platform consistency, and performance rules for building high-craft applications with `euv` and `euv-ui` (including `euv-showcase`, `euv-docs`, and downstream apps). Following this document lets engineers assemble polished, flicker-free, cross-platform interfaces rapidly without layout regressions.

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

1. **Theme Tokens First & Zero-Blur Crisp Flat Elevation**:
   - Resolve every color, radius, control height, and border from `ThemeTokens` (`live_tokens_untracked` / `use_live_tokens`) across all 34 `(DesignScheme, ThemeMode)` pairs. Never hardcode palette hex colors in business pages.
   - **Zero-Blur Crisp Flat Elevation (MANDATORY)**: NEVER apply blurred/astigmatic box shadows (`Paint::Shadow(...)`, `.set_shadow(Some(...))`, or `DrawCommand::BoxShadow`) to UI cards, buttons, inputs, tabs, tooltips, toasts, menus, popovers, dialogs, drawers, or dock chrome. Express visual elevation exclusively through crisp `1px` `Border::new(geometry.get_border_width(), palette.get_border())` hairline outlines and high-contrast semantic surface fills (`card`, `muted`, `secondary`, `background`) across all 34 theme pairs. `ThemeGeometry::get_shadow_{xs,sm,md,lg}()` resolve to zero-blur transparent (`Shadow::new(0.0, 0.0, 0.0, 0.0, Color::rgba(0, 0, 0, 0))`) for backward API compatibility.
   - Keep `ThemeModePreference::System` live after startup; macOS, Linux, Android, and Web backends propagate real OS/browser appearance changes rather than freezing the initial mode.
   - Guarantee WCAG 2.1 AA contrast (`>= 4.5:1` for text/controls; `>= 3.0:1` for muted indicators) via `ThemePalette::surface(role)` and `readable_foreground_on(bg)`.
2. **Strict Hover, Press, & Desktop Top-Bar Invariance**:
   - Resolve interactive surfaces with `palette.interaction_colors(role, active, hovered, pressed)`.
   - Hover and press states MUST mutate background fill ONLY — foreground ink, border width/color, font weight, and text geometry MUST remain bit-exact invariant.
   - PC / desktop top navigation bar surfaces and controls MUST NOT change background color on hover, click, or double-click (`disable_auto_interactive_tint(true)` + resting background invariance).
   - Translucent portal overlays MUST exhibit zero pointer-move color-shift or flicker.
3. **Spacing, Concentric Geometry, & Control Rhythm**:
   - Follow the 4 px spacing scale (`SPACE_XS = 4`, `SPACE_SM = 8`, `SPACE_MD = 12`, `SPACE_LG = 16`, `SPACE_XL = 20`, `SPACE_2XL = 24`) and equal-inset container padding (`CONTROL_INSET = 4`).
   - Compute nested corner radii concentrically (`ThemeTokens::concentric_radius(outer_radius, inset)`) so inner active pills/items align cleanly inside outer frames.
   - Standardize interactive heights to `control_sm` (30 px), `control_md` (36 px), and `control_lg` (44 px); align sibling toolbar actions to unified `OutlineSurface` styling and consistent spacing from top navigation bars. Remember `Edges::symmetric(vertical, horizontal)` takes vertical first and horizontal second.
   - Unify control corner radii strictly by role: `radius_md` (6 px) for ALL rectangular buttons (`Small`, `Default`, `Large`), inputs, `EuvNumberInput` readouts, tabs, and toggle pills; `ThemeTokens::concentric_radius(radius_md, CONTROL_INSET)` for rectangular buttons nested inside input trailing slots or segmented tracks; `radius_lg` (8 px) for cards/dialogs/segmented tracks/popover menus; and `RADIUS_PILL` strictly for circular `EuvButtonSize::Icon` buttons and compact status/progress pills or badges — never mix `radius_sm` / `radius_md` / `RADIUS_PILL` across sibling rectangular buttons or input readouts.
   - **Border-Radius Parity (MANDATORY)**: Every stroked border MUST strictly match its container surface radius (`fill_rounded_rect(r)` paired with `stroke_rounded_rect(r)` or integrated `FillRoundedRect { radius, border }` — NEVER draw a square `stroke_rect` (`radius = 0`) over a rounded fill); nested containers MUST use concentric radii (`inner = outer - inset`).
   - **Strict Overflow Containment (MANDATORY)**: Every text node, pill, badge, tag, toast, card, modal title, and flex row MUST either wrap inside an auto-sizing (`Height::Auto`, `Width::Min(0.0)`, `Flex::Shrink(1)`) container with CJK kinsoku punctuation handling, OR explicitly clip with `Overflow::Hidden` + `TextOverflow::Ellipsis` — NEVER let text or child controls spill outside their border on narrow viewports (`320–430 dp`).
4. **Balanced Equal-Width Card Grids, Tabs, & Action Rows**:
   - Fit all `N` homogeneous cards on 1 row whenever `N <= max_cols`; when `N > max_cols` and `N` is even, split evenly across rows via the largest divisor `c <= max_cols` (`N % c == 0`) with zero half-empty or orphan rows (e.g., `4` at `max_cols = 3` -> `2 + 2`, `6` at `max_cols = 4` -> `3 + 3`) using `EuvResponsiveGrid::resolve_balanced_columns`; avoid single-item orphan wraps, and when wrapping an odd count leaves a partial final row, stretch its items across `100%` container width for visual balance.
   - Every card in a balanced grid MUST set `Flex::Grow(FlexFactor::One)`, `Flex::Basis(Length::Number(0.0))`, and `Width::Min(Length::Number(0.0))` (with `AlignItems::Stretch` / `AlignSelf::Stretch` on the row and `flex_grow = 1.0` on `Auto`-height children) so sibling cards share strictly identical widths (`|w_i - w_j| <= 1.0 px`) and equal row heights regardless of text length; avoid narrow single-button standalone rows.
   - Stretch full-width tab bars and segmented controls (`EuvTabs`, `EuvSegmented`, custom tab strips) across `100%` container width — never cap `EuvSegmented` to arbitrary narrow pixel widths (e.g., `176 px`, `212 px`, `420 px`). For multi-tab horizontal bars on narrow mobile viewports (`320–412 px`), combine `Width::Size(Length::FitContent) + Flex::Grow(FlexFactor::One) + Flex::Shrink(FlexFactor::None)` inside an `Overflow::Scroll` strip so wide viewports stretch tabs edge-to-edge while narrow viewports scroll smoothly with zero `PaintedTextOverlap`.
   - Stretch single-row action button groups across `100%` container width with equal per-button flex shares (`EuvButton::fill(true)` inside `Flex::Grow(One) + Flex::Shrink(One) + Flex::Basis(0.0) + Width::Min(0.0)` cells, or `EuvActionRow`) so sibling buttons split width equally without trailing dead space.
   - **Single-Row Fit Discipline (Never Wrap When It Fits on One Row — MANDATORY)**: Whenever sibling elements in a horizontal row (card headers with title/metadata + trailing switch/badge/action, setting rows, label + control pairs, toolbar actions, compact chip bars) can fit comfortably on a single horizontal line at the active viewport width, KEEP them on ONE row (`FlexWrap::NoWrap` with `Flex::Grow(One) + Flex::Shrink(One) + Flex::Basis(Length::Number(0.0)) + Width::Min(Length::Number(0.0)) + Layout::Overflow(Overflow::Hidden)` on the flexible left cluster and `Flex::Shrink(FlexFactor::None)` on trailing fixed controls). NEVER put `FlexWrap::Wrap` on a row whose flexible left cluster or child text declares `Width::Percent(100.0)` or unbounded `FlexBasis::Auto` (which artificially pushes trailing toggles, switches, badges, or buttons onto an orphan second line despite ample horizontal room). Only wrap onto a second line when content genuinely cannot fit on one row without hiding essential controls.
   - Allow at most ONE `Primary` CTA per `EuvActionRow`; pair secondary actions with `Outline` or `Secondary` variants.
5. **Scrollable Sidebar & Flex Height Chains**:
   - In vertical shells with pinned headers/footers and a scrollable middle list (such as conversation history sidebars), enforce `Height::Size(Length::Percent(100.0)) + Height::Min(Length::Number(0.0)) + Layout::Overflow(Overflow::Hidden)` on EVERY ancestor wrapper and `Flex::Grow(One) + Flex::Shrink(One) + Flex::Basis(Length::Number(0.0)) + Height::Min(Length::Number(0.0)) + Layout::Overflow(Overflow::Scroll)` on the scroll viewport so long lists scroll smoothly while headers and bottom action footers stay pinned.

## 3. Input, Charts, Rich Content, Media, & Documentation UX

1. **Native-Grade Input Ergonomics & Inline Leading/Trailing Slots (MANDATORY)**:
   - Keep single-line inputs uncompressed with horizontal caret panning, `PushClip(content_bounds)` clipping of text/placeholder/selection/preedit/caret, and clear range selection highlights.
   - Mount search/prefix icons inside `EuvInput`'s leading slot (`.leading(node: NodeId) -> Self`, `leading: node` in `view!`) and embed paired action buttons (submit, search, send, run, add, sort, unlock, pair, scan, connect, pull, fetch, browse, validate, reset, clear, reveal, or copy) directly inside the right side of the input frame using the unified canonical builder API on `EuvInput`, `EuvTextarea`, `EuvSearchBar`, `EuvAutocomplete`, `EuvMentionInput`, and `EuvInputGroup`:
     - `.leading(node: NodeId) -> Self` (inline prefix/search icon inside the input frame)
     - `.trailing(node: NodeId) -> Self` (primary inline action mounted first)
     - `.trailing_action(node: NodeId) -> Self` (appends one ordered action)
     - `.trailing_actions(nodes: Vec<NodeId>) -> Self` (sets ordered trailing actions; rendered after `trailing` if both are set)
     - In `view!`, pass `leading: node`, `trailing: node`, `trailing_action: node`, or `trailing_actions: vec![...]` (all fields are `#[new(skip)]` + `#[prop(custom)]`).
   - **Layout, Inset, & Overlap-Prevention Contract**:
     - Outer frame is a single horizontal row (`FlexDirection::Row`, `FlexWrap::NoWrap`, `Overflow::Hidden`) with unified border, `radius_md`, and height (`control_sm` / `control_md` / `control_lg`, or caller `style` height override).
     - Enforce consistent `pad_x` outer inset and `SPACE_SM` (8 px) slot-to-text gap on both leading and trailing slots; the inner editable `NodeKind::Input` is borderless with `flex_grow: 1.0`, `flex_shrink: 1.0`, `flex_basis: 0.0`, `min_width: 0.0`, `height: 100%`, and `SPACE_SM` (8 px) separation before the trailing slot so typed text, placeholder, selection, IME preedit, and caret never overlap leading icons or trailing buttons across any viewport width (`320–1920 px`).
     - Trailing slot row enforces `FlexWrap::NoWrap`, `flex_shrink: 0.0`, `CONTROL_INSET` (4 px) inter-button gap and right inset, `AlignItems::Center` for single-line inputs (`AlignItems::End` with top/bottom/right `CONTROL_INSET` for multiline `EuvTextarea` and multiline `EuvMentionInput`), and `Interact::StopEvent(Toggle::On)`.
     - Every trailing action node is auto-normalized on mount: `flex_grow: 0.0`, `flex_shrink: 0.0`, `flex_basis: Auto`, percentage widths reset to `Auto` (so `EuvButton::fill(true)` cannot crush the input), height (and square `EuvButtonSize::Icon` width) clamped to `(effective_height - 2 * CONTROL_INSET).max(24.0)`, circular `RADIUS_PILL` buttons preserved as circles, and rectangular radii (plus hover radii) synced to `ThemeTokens::concentric_radius(outer_radius, CONTROL_INSET)` across live theme switches.
     - Wrapped `EuvInput` / `EuvTextarea` frames preserve keyboard focus indication by tinting the outer border to `palette.get_ring()` while focused without changing border width (zero layout shift).
   - **Prohibited Pattern & Variant Guidance**:
     - FORBIDDEN: mounting external leading/search icons outside the input frame, placing an input's action button on a separate row directly beneath an input, or placing an input and its action button inside a `FlexWrap::Wrap` row where the button wraps onto a second line on narrow viewports (including `EuvTagInput`, `EuvDataTable`, search/filter bars, and password-gate forms).
     - Omit redundant `ESC` badges inside search/command inputs when the surrounding header or footer already conveys dismissal.
     - Prefer borderless `Primary`, `Secondary`, `Ghost`, or `Destructive` button variants (`small()`) inside bordered input trailing slots (avoid bordered `Outline` buttons inside a bordered input frame to prevent double-border clutter and `EdgeFlushInset` violations).
     - When a trailing button is rendered dynamically inside a `bind_children` wrapper row, size it to `(control_md - 2 * CONTROL_INSET).max(24.0)` height and `ThemeTokens::concentric_radius(radius_md, CONTROL_INSET)` radius so it matches statically mounted slot buttons.
   - Password inputs (`EuvInput::password(true)`) MUST clear placeholder text if accidentally prefilled as the initial value and provide a non-overlapping right-side vector Eye/Eye-Off plaintext reveal toggle (sized concentrically with a `CONTROL_INSET` gap when paired with trailing actions) while keeping accessibility values strictly plaintext-free.
   - Keep `EuvNumberInput` steppers and `EuvSwitch` / `EuvCheckbox` toggle rows strictly `FlexWrap::NoWrap` so stepper controls and labels never wrap onto orphan lines.
   - Support full native keyboard shortcuts (Select All, Copy, Cut, Paste, Undo/Redo, word navigation) and right-click context menus (Copy / Cut / Paste / Select All) consistently across Desktop and Web.
   - Keep chat/composer inputs responsive even while background streams or tool runs are active, and maintain exact spacing above soft keyboards with zero post-focus vertical bounce.
2. **Chart, Diagram, & Canvas Containment (Zero Card Overflow)**:
   - Every chart, diagram, QR code, vision thumbnail, and custom canvas surface (`EuvChart`, `EuvEChart`, `EuvMermaid`, topology graphs, 2D/3D viewports, and inline analytics widgets) MUST wrap all draw commands (base series, axes, labels, legends, hover tooltips) inside `PushClip(bounds)` / `PopClip`, guard degenerate bounds (`width < 4.0 || height < 4.0`), stride dense axis labels to fit available slot width, and constrain its outer container with `Width::Min(0.0) + Width::Max(Percent(100.0)) + Flex::Shrink(One) + Overflow::Hidden` plus a bounded `Overflow::Scroll` inner viewport for wide diagrams/tables so dense visualizations NEVER overflow outer cards horizontally or vertically on any viewport (`320–1920 px`).
3. **Code Blocks & Technical Surfaces**:
   - `EuvCodeBlock` hides expand/collapse toggles by default (`show_collapse_button = false`); when explicitly enabled, render an icon-only button rather than text labels.
   - Support caller-supplied top-right header actions constructed with `EuvCodeBlockAction::{icon,text,icon_text}` and installed via `.header_actions(...)` / `.header_action(...)`; use `.show_fullscreen_button(false)` when the built-in action is inappropriate, and ensure fullscreen code views scroll long content reliably.
   - Avoid redundant redraws of diagrams, charts, and diff views when data has not changed; never emit striped or flickering artifacts on partial updates.
4. **Media & Lightbox Ergonomics**:
   - Never distort image aspect ratios; scale proportionally to fit narrow viewports without rendering redundant alt/logo caption text beneath images.
   - Do not show intrusive loading buttons over inline images; in image lightbox modals, display only clean zoom/reset/close controls with responsive mouse-wheel zoom steps.
5. **Documentation (`euv-docs`) Consistency & Fault Isolation**:
   - Render the home page directory using a tree directory (`EuvTree`, default Level-1 expanded) instead of card grids.
   - Do NOT render redundant search blocks below Contact/footer when top-bar search already exists.
   - Vertically center right-hand TOC entries with `Height::Min(30.0)`, `AlignItems::Center`, and a fixed 14 px centered accent bar; reserve stretched accent bars for wrapping page/Markdown headings.
   - Make top-bar breadcrumbs clickable across both fresh and cached page navigations.
   - On mobile, open the scoped project directory sidebar drawer directly from the header directory button (matching desktop scope) and omit redundant mobile bottom navigation bars.
   - Wrap router outlets, sidebars, and Markdown bodies in `EuvErrorBoundary` (keyed by route revision on navigation) so a fault in one article or route never unmounts surrounding chrome.
   - Embed password-gate unlock and directory-filter clear buttons inside the input's inline trailing slot (`password: true` for password gates).
6. **Error Boundaries & In-App Release Updater Surfaces**:
   - Wrap every top-level route outlet and high-risk dynamic subtree (plugins, Markdown previews, tool outputs, custom canvases) in `EuvErrorBoundary` so surrounding navigation and sibling controls stay live on fault. Use `EuvTone::Success` for `panic=unwind` isolation badges and `EuvTone::Warning` for `panic=abort` typed-fault-channel mode.
   - Present app update status inside a dedicated Settings card using `EuvDescriptions` metadata (current version, target, latest version, hot-update WASM version), semantic `EuvBadge` phase/verification tags, WCAG-checked status text (`readable_foreground_with` on `palette.get_card()`), reactive `use_live_tokens` inside dynamic `bind_children`, `EuvProgress` during `Downloading` / `Verifying`, and an `EuvActionRow` containing at most ONE `Primary` CTA (demote "Check for Updates" to `Outline` while "Install Now" is ready).
   - Surface active downloads in the top bar with a compact `RADIUS_PILL` pill (`Height::Number(28.0)`, `Width::Size(Length::FitContent)`, `Flex::Shrink(FlexFactor::None)`, `Edges::symmetric(0.0, SPACE_SM)`) that stays `Display::None` outside `Downloading` / `Verifying` and navigates straight to Settings updates on click.

## 4. Cross-Platform Fidelity & Motion

1. **Safe Areas, Top Chrome, & Overlay Headers**:
   - Apply real physical safe-area insets only when non-zero; when no physical notch/cutout exists (such as standard mobile web viewports), top navigation bars MUST sit flush against the canvas top edge with zero extra blank margin.
   - Keep navigation bars and input bars permanently visible on Desktop and Web; enable scroll-to-hide chrome strictly on Mobile, reveal hidden chrome automatically on route transitions, and NEVER mutate scrollable content height on scroll-triggered chrome hiding (prevents 60 Hz layout oscillation).
   - Fullscreen and floating overlay top bars MUST group left and right controls inside ONE shared `Position::Absolute` flex `row` (`JustifyContent::SpaceBetween`, explicit `Space::Gap`, and `Flex::Shrink(FlexFactor::One) + Width::Min(Length::Number(0.0)) + Layout::Overflow(Overflow::Hidden) + Text::Overflow(TextOverflow::Ellipsis)` on flexible chips/labels) — NEVER mount two independent `Position::Absolute` left/right siblings that can overlap on narrow viewports.
2. **Unified Page, Tab, Sheet, & Overlay Transitions**:
   - Non-mobile (`Desktop` / `Web`) route transitions: upward fade-glide (`MOTION_MICRO_SECS`, `MOTION_EASE_ENTER`, `14 px` upward settle, opacity `0 -> 1`).
   - Mobile (`iOS` / `Android` / mobile Web) route transitions: edge-to-edge horizontal slide (`MOTION_EMPHASIZED_SECS`, `MOTION_EASE_EXIT`) ensuring `Display::Flex` before starting the transition.
   - Tab switches (`EuvTabs`, `EuvSegmented`, Settings/Swarm/Analytics tabs): trigger a crisp content enter transition ONLY when the active tab actually changes (`prev_tab != next_tab`); initial mounts MUST start settled (`y = 0, opacity = 1.0`) to prevent first-frame hit-test or layout drift.
   - Modals, drawers, bottom/half sheets, and popovers: animate both enter AND exit symmetrically with `hide_on_complete = true` on exit, target the dialog card surface (never the full-screen wrapper), preserve Y-axis offsets on drawer snap-back, and honor `reduced_motion` (`0 ms` immediate snap). Keep urgent safety approval gates and sticky banners at full `opacity = 1.0` without initial-frame fade-in so WCAG contrast and sticky coordinates remain invariant from frame 1.
3. **HiDPI & Metric Parity**:
   - Thread physical `scale_factor` through text shaping, vector paths, and canvas surfaces; use `RasterizedGlyph::advance_px()` for crisp fractional glyph placement across 1x/2x/3x displays.
   - Keep `BackdropBlur` isolated behind navbars and drawers; never apply expensive blurs to scrolling body containers.
4. **Mobile Soft-Keyboard Avoidance & Scrollable Popover Pickers**:
   - Universal soft-keyboard avoidance MUST guarantee every static or dynamically created input stays visible above the active soft keyboard: hide occluding bottom composers while another input holds focus, enforce an exact `SPACE_LG` (16 px) bottom composer-to-keyboard gap with zero double-padding, and NEVER re-open a dismissed soft keyboard on passive layout or rect-update frames.
   - Model, mode, and command pickers MUST use a scrollable floating popover list (`Overflow::Scroll` + `Interact::StopScroll(Toggle::On)` + capped `max_height` + click-outside and `Escape` dismissal, following §1 portal discipline) instead of single-click cycling.

## 5. Performance, Verification, & Quality Gates

1. **Zero-Regression Performance Discipline**:
   - Steady-state layout, paint, scroll, and animation loops MUST maintain zero unnecessary heap allocations and avoid re-measuring unchanged subtrees.
   - Move heavy media/audio/model/file work to `ResourceIsolationPool`; deliver completions through `BudgetedEventChannel` within frame budgets and read `CachedResourceSnapshot` without blocking the UI thread.
   - Wrap heavy embedded 2D/3D/canvas views in `DeferredGameScene` with `freeze()` / `resume_clean()` so route transitions never drop frames and idle scenes settle to `0.0` FPS / `~0%` CPU.
   - Store `WeakSceneHandle` (`ctx.get_scene().downgrade()`) instead of strong `SceneHandle` or `Context` clones inside retained `SceneTree` event handlers and `on_cleanup` closures (paired with deterministic `App::drop` teardown) to prevent `Rc` reference cycles and retained file descriptors across mount/unmount cycles.
   - Back every optimization with real reproducible benchmark & stress-test measurements (`euv-benchmarks` and client stress suites) covering all modules and interaction paths — never rely on visual guesswork or fabricated metrics.
2. **Automated UI Anomaly & E2E Gates**:
   - Every UI change MUST pass all 19 `UiAnomalyRule` checks: edge inset, clipping/overflow, safe-area collision, sibling overlap, contrast, control-height parity, scroll trapping, reactive repaint, display-list z-order, dual scroll regions, `PaintedTextOverlap`, `ViewportHorizontalOverflow`, `RowControlAlignmentDrift`, `TextNativeBoxOverflow`, `IdleLayoutJitter`, `ExcessiveBlankVoid`, `StaleGhostPixels`, `OrphanInputActionButton`, and `InteriorBlankVoid` (including zero-size interactive targets and sibling displacement checks).
   - For dropdowns and overlays, automated tests MUST verify: (a) sibling bounds before open == sibling bounds while open == sibling bounds during and after close (exact `0.0 px` reflow), (b) popup stays within viewport + safe-area bounds, and (c) Escape + outside-click close cleanly.

## 6. Rapid High-Quality App Assembly Checklist

When building a new screen or application in `euv` + `euv-ui`:

1. **Shell & Routing**: Start from `EuvPage` / `EuvAppShell` (`SHELL_CONTENT_MAX_WIDTH = 1240.0` on desktop), pre-binding all `style!` blocks outside `view!` and binding closures to named local variables before passing as props.
2. **Tokens & Theme**: Provide a single reactive `UiThemeState` via `provide_theme(...)`; read `live_tokens_untracked` / `use_live_tokens` inside every dynamic subtree so Light/Dark and scheme switches repaint instantaneously.
3. **Layout Composition**: Group forms in `EuvCard` (wrapped text with `Width::Size(Length::Percent(100.0))`), multi-button groups in `EuvActionRow`, KPI summaries in `EuvStatGrid`, and card grids in `EuvResponsiveGrid`.
4. **Overlays & Inputs**: Use canonical portal-backed `euv-ui` selectors/pickers/menus (`EuvSelect`, `EuvCombobox`, `EuvAutocomplete`, `EuvDatePicker`, `EuvDateRangePicker`, `EuvPopover`, `EuvDropdown`, `EuvNavigationMenu`) — never hand-roll in-flow collapsible menus.
5. **Verification**: Run unit + E2E tests, `euv verify`, real stress benchmarks, and `rust_pre_commit.py` until exit `0` before committing.
