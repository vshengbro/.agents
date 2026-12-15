# Native Euv & Euv-ui Component, Style, and Token Mapping

Authoritative mapping from visual UI structures, Figma Auto-Layout frames, design tokens, and bespoke graphics to idiomatic native Rust `euv` (`view!`, keyless `style!`, `euv-macros`, `euv-core`) and `euv-ui` components.

> Baseline: `euv` `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.

> **Important Boundary**: `euv` defaults to a zero-WebView, zero-DOM, zero-VDOM native Rust UI engine. Follow this skill for native `euv-ui` token, component, overlay, safe-area, and routing contracts. Never introduce CSS class registries or DOM tag templates. Always add `euv-ui` explicitly (`use euv::*; use euv_ui::*;`) because root `euv` re-exports `euv-core` and `euv-macros` only (never `euv-ui`).

---

## 1. Mandatory Macro & Style Authoring Idioms

### Compile-Time Hard Rules (`euv-macros` + `rust-standards`)
- **Pre-bound keyless `style!` ONLY**: Every `style! { ...}` block MUST live outside `view!` (either as a `let s: Style = style! { ...};` variable, a helper `fn`, or a reactive closure `let s = move || -> Style { ... style! { ...} };`).
- **One public `StyleApply` rule per line, zero semicolons**: Use concrete values such as `Flex::Direction(FlexDirection::Column)`, `Layout::Overflow(Overflow::Hidden)`, `Width::Size(Length::Number(100.0))`, `Space::Padding(Edges::all(8.0))`, `Paint::Background(color)`, and `Text::Size(Length::Number(14.0))`. `key: value` entries, inline `style: { ... }` inside `view!`, loose style props inside `view!`, and semicolons inside `style!` are compile errors.
- **Named component attributes only**: Write `EuvButton { label: "Save" tokens: tokens }` — positional `EuvButton("Save")` is a compile error.
- **Custom components**: Place `#[component]` (or `#[component(lifecycle)]` / `#[component(retention = Freeze)]`) on the `struct` (never on `impl`), derive `Props`, implement inherent `fn render(&self) -> NodeId { ... }`, and accept `style: Option<Style>` merged via `extra_style` inside a pre-bound `style!` block.
- **Closures outside `view!`**: Bind multi-statement event handlers, canvas painters, and reactive closures to `let` bindings or helper functions before `view! { ... }`.
- **Reactive state & accessors**: Mutate `Signal<T>` via `.set(...)`, `.set_if_changed(...)`, `.try_update(...)`, or `.update(...)`; use `try_update` when borrow/disposal failure must be observed and `update` when `false` is the desired fallback. Type-annotate all `let` bindings and closure parameters, and prefer Lombok getters (`tokens.get_palette()`, `palette.get_foreground()`) over direct `self.field` access.

### Idiomatic Native `euv` Restoration Pattern

```rust
use euv::*;
use euv_ui::*;

#[component]
#[derive(Clone, Data, New, Props)]
pub struct MetricTile {
    pub(crate) label: String,
    pub(crate) value: String,
    #[get(type(copy))]
    pub(crate) tokens: ThemeTokens,
    #[new(skip)]
    #[get(type(copy))]
    pub(crate) style: Option<Style>,
}

impl MetricTile {
    pub fn render(&self) -> NodeId {
        let label_text: String = self.get_label().clone();
        let value_text: String = self.get_value().clone();
        let fallback_tokens: ThemeTokens = self.get_tokens();
        let extra_style: Option<Style> = self.get_style();
        let container_style = move || -> Style {
            let live: ThemeTokens = use_live_tokens(fallback_tokens);
            let palette: ThemePalette = live.get_palette();
            let geometry: ThemeGeometry = live.get_geometry();
            style! {
                Flex::Direction(FlexDirection::Column)
                Width::Size(Length::Percent(100.0))
                Space::Padding(Edges::all(SPACE_LG))
                Space::Gap(Length::Number(SPACE_XS))
                Layout::Overflow(Overflow::Hidden)
                Paint::Radius(Length::Number(geometry.get_radius_lg()))
                Paint::Background(palette.get_card())
                Paint::Border(Border::new(geometry.get_border_width(), palette.get_border()))
                Paint::Shadow(geometry.get_shadow_sm())
                extra_style
            }
        };
        let label_style = move || -> Style {
            let palette: ThemePalette = use_live_tokens(fallback_tokens).get_palette();
            style! {
                Width::Size(Length::Percent(100.0))
                Text::Size(Length::Number(12.0))
                Text::Weight(FontWeight::Medium)
                Text::Color(palette.get_muted_foreground())
                Layout::Overflow(Overflow::Hidden)
                Text::Overflow(TextOverflow::Ellipsis)
            }
        };
        let value_style = move || -> Style {
            let palette: ThemePalette = use_live_tokens(fallback_tokens).get_palette();
            style! {
                Width::Size(Length::Percent(100.0))
                Text::Size(Length::Number(24.0))
                Text::Weight(FontWeight::Bold)
                Text::Color(palette.get_card_foreground())
                Layout::Overflow(Overflow::Hidden)
                Text::Overflow(TextOverflow::Ellipsis)
            }
        };
        view! {
            column {
                bind_style: container_style
                text {
                    bind_style: label_style
                    { label_text.as_str() }
                }
                text {
                    bind_style: value_style
                    { value_text.as_str() }
                }
            }
        }
    }
}
```

### Complete Keyless `StyleApply` Property Reference (`core/src/style/sheet/impl.rs`)

| Category | Public rule | Nested value variants |
|---|---|---|
| Size | `Width`, `Height` | `Size`, `Min`, `Max` wrapping `Length` |
| Ratio | `Aspect` | `Ratio(Ratio::{Square,Wide,Classic,Number,Fraction})` |
| Flex | `Flex` | `Direction`, `Wrap`, `AlignItems`, `AlignSelf`, `JustifyContent`, `Grow(FlexFactor)`, `Shrink(FlexFactor)`, `Basis(Length)` |
| Layout | `Layout` | `Display`, `Position`, `Overflow`, `ZIndex`, `GridColumns`, `Transform` |
| Spacing | `Space` | `Padding(Edges)`, `Margin(Edges)`, `Gap(Length)`, `RowGap(Length)`, `ColumnGap(Length)`, `Inset(Inset)` |
| Paint | `Paint` | `Background`, `Gradient`, `Border`, `FocusRing`, `Radius`, `CornerRadius`, `Shadow`, `Opacity` |
| Typography | `Text` | `Color`, `Size`, `Weight`, `Family`, `Align`, `Overflow`, `Text::LineHeight`, `Text::LetterSpacing`, `Italic`, `Underline`, `Strikethrough`, `Selectable`, `SelectMode`, `SelectionColor` |
| Interaction | `Interact` | `Cursor`, `PointerEvents`, `StopScroll(Toggle)`, `StopEvent(Toggle)` |
| Composition | `Style`, `Option<Style>` | Preset/override rules |

---

## 2. Built-in `view!` Primitives

| Primitive | Purpose & Typical Mapping |
| :-- | :-- |
| `view` | Generic box / container / absolute overlay / divider |
| `column` | Vertical flex stack (`Flex::Direction(FlexDirection::Column)`) |
| `row` | Horizontal flex stack (`Flex::Direction(FlexDirection::Row)`) |
| `grid` | Multi-column CSS-grid-like layout (`Layout::GridColumns(GridTracks::Count(...))`) |
| `scroll` | Scrollable viewport with universal scroll chaining |
| `text` | Native HiDPI shaped text node (set `Width::Size(Length::Percent(100.0))` to wrap cleanly inside cards) |
| `image` | Zero-copy `ImageBuffer` bitmap surface |
| `input` | Native editable text input primitive |
| `canvas` | Retained/immediate vector `DisplayList` surface (`CanvasCaching::RetainedStatic` for static icons/emblems) |
| `portal` | Root-mounted overlay layer (modals, drawers, popovers, fullscreen portals) |
| `fragment` / `slot` / `page_slot` | Grouping and composition slots without extra layout wrappers |

---

## 3. Visual Pattern to `euv-ui` Component Catalog

### Shell, Layout & Navigation
| Visual Pattern in Mockup / Screenshot / PRD | Authoritative `euv-ui` Component | Key Restoration Notes |
| :-- | :-- | :-- |
| Full app chrome (sidebar + topbar + mobile drawer + bottom nav) | `EuvAppShell` | PC `>= 960px` persistent topbar + sidebar; Mobile `< 960px` topbar + drawer + floating `EuvBottomNav`; supports `auto_hide_chrome_on_scroll`, `brand_logo`, `top_bar_actions`, `breadcrumb`, `breadcrumb_trail`, `on_breadcrumb_click`, `theme`, `route_signal` |
| Page root container & max-width centering | `EuvPage`, `EuvPageContainer` | Responsive padding + `CONTENT_MAX_WIDTH` (`960px`) |
| Page title & subtitle header | `EuvHeader`, `EuvNavbar`, `EuvFooter` | Concise 1–2 word mobile navbar titles with `TextOverflow::Ellipsis` |
| Sidebar route list / bottom capsule nav | `EuvSidebarNav`, `EuvBottomNav`, `EuvNavItem` | Pure percentage-flex active pill on `EuvBottomNav`; auto-scroll active sidebar item into view |
| Multi-route switching with state retention | `EuvRouter`, `EuvRouterOutlet`, `EuvLink` | `PageRetention::Freeze` preserves scroll & state; triggers unconditional chrome reveal on switch |
| Horizontal tabs / segmented pill bar | `EuvTabs`, `EuvSegmented` | Single-line equal-width (`Flex::Basis(Length::Number(0.0))` + `Flex::Grow(FlexFactor::Number(1.0))`) + `TextOverflow::Ellipsis` |
| Breadcrumbs, pagination, steppers, accordion, TOC, menus | `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvAccordion`, `EuvToc`, `EuvNavigationMenu`, `EuvMenubar` | Explicit 4px-grid hover padding & `radius_sm`/`radius_md` corners |
| Documentation chrome (TOC, prev/next pager, section nav, meta) | `EuvDocToc`, `EuvDocPager`, `EuvDocSectionNav`, `EuvDocMetaBar` | Full doc-site layout parity |

### Surfaces, Cards & Structural Containers
| Visual Pattern | Authoritative `euv-ui` Component | Key Restoration Notes |
| :-- | :-- | :-- |
| Elevated surface card / KPI stat card / KPI grid | `EuvCard`, `EuvStatCard`, `EuvStatGrid`, `EuvPanel` | `Layout::Overflow(Overflow::Hidden)` on cards; outer rounded border emitted once after `PopClip` |
| Responsive grid, spacing, divider, aspect ratio, split panes | `EuvGrid`, `EuvSpace`, `EuvDivider`, `EuvSeparator`, `EuvAspectRatio`, `EuvSplitter`, `EuvResizable`, `EuvCollapsible`, `EuvScrollArea` | Never set `Interact::StopScroll(Toggle::from(true))` on ordinary inline `EuvScrollArea` |

### Buttons, Controls & Forms
| Visual Pattern | Authoritative `euv-ui` Component | Key Restoration Notes |
| :-- | :-- | :-- |
| Primary/secondary/outline/ghost/destructive/link/icon buttons | `EuvButton`, `EuvButtonGroup`, `EuvActionRow` | Use `EuvActionRow` for equal-width single-row action bars; `InteractionRole` guarantees contrast across 34 themes |
| Toggles, switches, checkboxes, radios, sliders, ratings | `EuvToggle`, `EuvToggleGroup`, `EuvSwitch`, `EuvCheckbox`, `EuvRadioGroup`, `EuvSlider`, `EuvRating` | Micro-motion `MOTION_MICRO_SECS = 0.22s`; full-pill `RADIUS_PILL` on tracks/thumbs |
| Text inputs, OTP, number steppers, textareas, tag inputs, forms | `EuvForm`, `EuvField`, `EuvLabel`, `EuvInput`, `EuvInputGroup`, `EuvInputOtp`, `EuvTextarea`, `EuvNumberInput`, `EuvTagInput` | Use `EuvField` with reactive `error_signal` for unified label + control + live error caption |
| Dropdowns, selects, searchable comboboxes, date/time/color pickers | `EuvDropdown`, `EuvSelect`, `EuvNativeSelect`, `EuvCombobox`, `EuvDatePicker`, `EuvTimePicker`, `EuvCalendar`, `EuvColorPicker` | Trigger height `geometry.get_control_md()`; popup width matched 1:1 to trigger; register on `EuvOverlayStack` and clear subtree hover on close |

### Overlays, Feedback & Navigation Portals
| Visual Pattern | Authoritative `euv-ui` Component | Key Restoration Notes |
| :-- | :-- | :-- |
| Centered dialog / destructive confirmation / command palette | `EuvModal`, `EuvAlertDialog`, `EuvCommand` | Register in `EuvOverlayStack` (LIFO Back/Escape); use `EuvCommand::frameless(true)` inside `EuvModal`; never set `Interact::StopScroll(Toggle::from(true))` on `EuvCommand` |
| Side slide-over drawer / mobile bottom sheet / in-app WebView sheet | `EuvDrawer`, `EuvSheet`, `EuvWebViewSheet`, `EuvExternalLink` | Monotonic zero-overshoot `EaseOutQuint`/`EaseOutCubic`, reactive `SafeAreaInsets`, compact single-row `EuvWebViewSheet` header (no redundant protocol badge), interactive drag grabber |
| Anchored popover, hover card, tooltip, right-click menu | `EuvPopover`, `EuvHoverCard`, `EuvTooltip`, `EuvContextMenu` | `Z_INDEX_TOOLTIP (140)` / `Z_INDEX_FLOATING (150)`; register interactive open-signal overlays on `EuvOverlayStack` (tooltip is a non-blocking portal without a stack entry); clear subtree hover on close |
| Toasts, banners, alerts, progress, loading skeletons, empty states | `EuvToast`, `EuvSonner`, `EuvNotification`, `EuvAlert`, `EuvProgress`, `EuvSkeleton`, `EuvSpinner`, `EuvLoading`, `EuvEmpty` | Semantic `EuvTone` colors with guaranteed readable foreground |

### Data Display, Rich Content, Media, AI Chat & 3D
| Visual Pattern | Authoritative `euv-ui` Component | Key Restoration Notes |
| :-- | :-- | :-- |
| Typography, badges, tags, avatars, vector icons, keycaps | `EuvTypography`, `EuvBadge`, `EuvTag`, `EuvAvatar`, `EuvIcon` (`EuvIconName`), `EuvKbd` | Prefer native vector `EuvIcon` (`Copy`, `Check`, `Maximize`, `Minimize`, `Close`, `Search`, `Sun`, `Moon`, `Palette`, `Menu`, `Play`, `Pause`, `Refresh`, `Trash`, `ChevronDown`, `ChevronUp`, `ChevronRight`, `ArrowLeft`, `ArrowRight`) |
| Lists, trees, timelines, tables, data tables, virtualized lists, carousels | `EuvList`, `EuvItem`, `EuvTree`, `EuvTimeline`, `EuvTable`, `EuvDataTable`, `EuvVirtualList`, `EuvCarousel` | `EuvTimeline` aligns dots inline via `Flex::Direction(FlexDirection::Row)`; use `EuvVirtualList` for large datasets (>100 rows) |
| Markdown, syntax-highlighted code blocks, Mermaid diagrams | `EuvMarkdown` (`EuvMarkdownTable`), `EuvCodeBlock` (`EuvCodeLanguage`), `EuvMermaid` | GFM/math/alerts; stretched `H1` accents and centered TOC rows; aspect-ratio-preserving images without visible captions; `EuvCodeBlockSizeMode::AutoExpand` + `TextOverflow::Clip` + `Markdown`/`Html` (or filename-inferred `Auto`) `Preview`/`Code` toggle (`default_preview`, `.allow_preview`); optional collapse/fullscreen controls and `EuvCodeBlockAction` header actions; 11 vector Mermaid families + 2D scroll + fullscreen |
| JSON-driven AI interface | `EuvAiDynamicUi`, `AiDynamicSpec`, `AiDynamicNode`, `AiDynamicOp` | Static, signal-backed, or raw JSON; progressive partial JSON requires `EuvAiDynamicUi::streaming_mode(true)`; bounded parser/evaluator; native widgets and isolated reactive state |
| Charts & dashboards (20+ ECharts series or lightweight chart) | `EuvEChart` (`EuvChartOption`), `EuvChart` | Broad ECharts-compatible option model (`Line`, `Bar`, `Pie`, `Scatter`, `Radar`, `Candlestick`, `Heatmap`, `Treemap`, `Sunburst`, `Sankey`, `Gauge`, `Graph`, `GeoMap`, etc.) with zero top clipping, DataZoom, and fullscreen |
| Video, audio, PDF, AI chat bubbles/traces/attachments | `EuvVideoPlayer`, `EuvAudioPlayer`, `EuvPdfViewer`, `EuvBubble`, `EuvAttachment`, `EuvTrace`, `EuvMarker`, `EuvQuestionnaire` | Media playback freezes to 0% CPU/GPU on `SystemEvent::Background` |
| Interactive 3D viewport / Blender / glTF / shader studio | `EuvViewport3D` (`EuvViewport3DMode::Game`/`Studio`, `World3D`, `Renderer3D`) | Camera sync, collapsible Studio inspector rail, global monotonic mesh revisions, full GPU shader parity across Metal/GLES3/D3D11/WebGL2, edge-to-edge fullscreen |

---

## 4. Theme Tokens & 1:1 Brand Override Recipe

### Standard Multi-Scheme Resolution (17 Schemes x 2 Modes)
- Schemes: `Shadcn`, `Cupertino`, `Material`, `Fluent`, `AntDesign`, `Bootstrap`, `DaisyUi`, `Geist`, `HeroUi`, `Linear`, `Mantine`, `Monochrome`, `Notion`, `Park`, `Radix`, `Stripe`, `Supabase`.
- Initialize once at app root:
  ```rust
  let theme_state: UiThemeState = use_theme(DesignScheme::Shadcn, ThemeMode::Light);
  provide_theme(theme_state.clone());
  ```
- Read reactively inside style closures with `let live: ThemeTokens = use_live_tokens(fallback_tokens);` (and `live_tokens_untracked(fallback_tokens)` inside `bind_children` and handlers).
- Pair backgrounds and foregrounds via `live.get_palette().surface(SurfaceRole::Card)` or `live.get_palette().interaction_colors(InteractionRole::OutlineSurface, active, hovered, pressed)` so text contrast stays `>= 4.5:1` across all 34 themes and hover/press mutates background tint only (`hover.fg == idle.fg`, `pressed.fg == idle.fg`, `hover.border == idle.border`, `pressed.border == idle.border`).

### Exact 1:1 Brand Mockup Override Pattern
When restoring an external design mockup or screenshot with specific brand colors, corner radii, or control heights that differ from the 17 built-in presets:
1. Start from the closest `DesignScheme` baseline (`ThemeTokens::resolve(scheme, mode)`).
2. Construct a dedicated helper `fn resolve_brand_tokens(mode: ThemeMode) -> ThemeTokens` that overrides the exact `ThemePalette` fields (`background`, `foreground`, `card`, `card_foreground`, `primary`, `primary_foreground`, `secondary`, `muted`, `muted_foreground`, `accent`, `border`, `ring`, `overlay`, semantic statuses) and `ThemeGeometry` fields (`radius_sm`..`radius_xl`, `control_sm`..`control_lg`, `font_body`/`heading`/`title`, `shadow_xs`..`shadow_lg`) for BOTH `ThemeMode::Light` and `ThemeMode::Dark`.
3. Verify every paired text/surface contrast using `UiAnomalyAuditor::wcag_contrast_ratio(fg, bg)` or `ThemePalette::readable_foreground_on(bg)`.
4. Never scatter raw `Color::rgb(...)` literals across 20 widgets — centralize all brand literals inside the single brand token module so theme switching, hover states, and 1:1 calibration remain maintainable.

---

## 5. Bespoke Vector Graphics, Custom Layouts & 3D Scenes

When a screenshot, mockup, or video contains elements outside standard form/card components (custom logos, bespoke gauges, curved glass cards, decorative vector waves, custom sparklines, or 3D product hero scenes):
- **Vector Art & Custom Icons**: Use `canvas` with `DisplayList` primitives (rounded rects, bezier/polyline paths, arcs, gradients, strokes) and `CanvasCaching::RetainedStatic` when static. Multiply stroke/raster geometry cleanly by physical `scale_factor` so lines stay razor-sharp at `1x`, `2x`, and `3x` DPR.
- **Interactive / Animated Visuals**: Drive canvas/shader/3D parameters from reactive signals or deterministic `dt` frame stepping with zero heap allocations per frame, and freeze completely when `App::is_background_frozen()` is true.
- **Embedded 3D**: Mount `EuvViewport3D` backed by `World3D` + `Renderer3D`, exposing a single crisp Fullscreen toggle button with `resolve_fullscreen_safe_layout(viewport, safe_area)` clearance.
