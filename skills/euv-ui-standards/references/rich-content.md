# euv-ui 0.53.0 rich content and public component index

> Baseline: euv **0.53.0** / `e53efbb2652b2c88865327645b8037aafa9ebbbb`.
> Every name below is publicly re-exported by `euv_ui`; verify signatures in the cited module before changing call sites.

## 1. Rendering and style boundary

`euv-ui` composes a retained native scene graph. Styles are typed `Style` values resolved from `ThemeTokens`; there is no CSS class registry, stylesheet injection, DOM template layer, browser `class!` macro, or 103-token CSS-variable file set in this source baseline. The token bundle is exactly 23 `ThemePalette` color fields plus 16 `ThemeGeometry` fields, shared by 17 schemes and two modes.

- Layout display modes are `Display::{Flex, Block, Grid, None}`. There are no `inline-flex` / `inline-block` display variants or browser box-decoration rules in `core/src/style/layout_prop/enum.rs`.
- Use typed text properties (`TextAlign`, font size/weight, line height, wrapping) and component-owned layout for wrapping labels and badges. Do not port browser-only inline-box fixes into Rust styles.
- Overlay layers use the nine public `Z_INDEX_*` constants in `ui/src/theme/token/const.rs`: 1, 100, 140, 150, 200, 201, 1000, 1100, 1200. There is no class-registry z-index test; exercise `EuvOverlayStack` and scene tests instead.
- Safe area is runtime `SafeAreaInsets` from `use_window()` or `Context::get_safe_area()`, not a CSS environment-variable contract.

Evidence: `ui/src/lib.rs:1-22`, `ui/src/theme/token/struct.rs:5-156`, `core/src/style/layout_prop/enum.rs:1-13`, `ui/src/theme/token/const.rs:39-64`.

## 2. Twenty public component modules

`ui/src/component/mod.rs` publicly re-exports these 20 modules. The module name is a lookup path, not necessarily a namespace visible to consumers.

| Module | Public entry points / models |
|---|---|
| `button` | `EuvButton`, `EuvButtonVariant`, `EuvButtonSize` |
| `card` | `EuvCard`, `EuvHeader`, `EuvStatCard` |
| `chart` | `EuvEChart`, `EuvChartOption`, `EuvChartSeries`, `EuvChartState`, `EuvChartRenderResult`, hit/legend/slider results, coordinate/series models and enums; rendering and formatting helpers |
| `data_display` | `EuvTag`, `EuvAvatar`, `EuvIcon`, `EuvIconName`, `EuvKbd`, `EuvTypography`, `EuvTypographyVariant`, `EuvEmpty`, `EuvSkeleton`, `EuvSpinner`, `EuvTimelineItem`, `EuvTimeline`, `EuvList`, `EuvTreeNode`, `EuvTree` |
| `display` | `EuvBadge`, `EuvAlert`, `EuvProgress`, `EuvTone`, `EuvVirtualList`, `EuvVirtualListHandle`, `EuvTable` |
| `doc_kit` | `EuvDocTocItem`, `EuvDocToc`, `EuvDocPagerLink`, `EuvDocPager`, `EuvDocSectionGroup`, `EuvDocSectionNav`, `EuvDocMetaBar` |
| `form` | `EuvInput`, `EuvField`, `EuvSwitch`, `EuvCheckbox`, `EuvSegmented` |
| `form_extra` | `EuvLabel`, `EuvForm`, `EuvTextarea`, `EuvNumberInput`, `EuvRadioGroup`, `EuvSlider`, `EuvSelect`, `EuvRating`, `EuvColorPicker`, `EuvTimePicker`, `EuvTagInput` |
| `layout` | `EuvAppShell`, `EuvShellLayoutMode`, `EuvDivider`, `EuvPage`, `EuvActionRow`, `EuvStatGrid` |
| `markdown` | `EuvMarkdown`, `EuvCodeBlock`, `CodeThemePalette`, `CodeLang`, `CodeTokenKind`, `EuvCodeBlockSizeMode`, Markdown AST/block/inline models and parser helpers |
| `media` | `EuvImage`, `EuvSvgView`, `EuvGifPlayer`, `EuvLivePhoto`, `EuvVideoPlayer`, `EuvAudioPlayer`, `EuvPdfViewer`, `EuvHtmlView`, `HtmlLinkCallback` |
| `mermaid` | `EuvMermaid`, `MermaidDiagram` and its 11 diagram payload families, parser/measure/draw helpers |
| `nav_extra` | `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvAccordionItem`, `EuvAccordion`, `EuvToc` |
| `navigation` | `EuvNavItem`, `EuvSidebarNav`, `EuvTabs`, `EuvBottomNav` |
| `overlay` | `EuvModal`, `EuvToast` |
| `overlay_extra` | `EuvDrawer`, `EuvSheet`, `EuvPopover`, `EuvTooltip`, `EuvDropdown`, `EuvNotification`, `EuvLoading`, `EuvWebViewSheet`, `EuvExternalLink`, `EuvExternalOpenCallback` |
| `shadcn_complete` | `EuvChart`, `EuvChartKind`, `EuvCombobox`, `EuvDataTable`, `EuvDatePicker`, `EuvInputGroup`, `EuvItem`, `EuvNativeSelect`, `EuvNavigationMenu`, `EuvResizable`, `EuvSeparator`, `EuvSonner`, `EuvDirection`, `EuvTextDirection`, `EuvTraceSpan`, `EuvTrace`, `EuvAttachment`, `EuvBubble`, `EuvMarker`, `EuvQuestionnaire`, `EuvContextMenu` |
| `shadcn_extra` | `EuvAlertDialog`, `EuvCollapsible`, `EuvToggleGroup`, `EuvInputOtp`, `EuvCommand`, `EuvHoverCard`, `EuvCalendar`, `EuvAspectRatio`, `EuvMenubar`, `EuvCarousel` |
| `surface` | `EuvPageContainer`, `EuvPanel`, `EuvSpace`, `EuvGrid`, `EuvScrollArea`, `EuvSplitter`, `EuvNavbar`, `EuvFooter`, `EuvButtonGroup`, `EuvToggle` |
| `viewport3d` | `EuvViewport3D`, camera/node/material/scene/live-link models, painter/key/node/material/live-link callbacks, projection/grid/readout helpers |

Evidence: `ui/src/component/mod.rs:1-26` and each module's `mod.rs` / `pub use`.

## 3. Markdown, code, and Mermaid

`EuvMarkdown` takes raw `source: String`, `tokens: ThemeTokens`, and optional `style`, `text_select`, `asset_base`, `code_block_size_mode`, `on_link`, `on_copy`, and `on_toggle_task`. It natively composes headings, rich inline text, GFM tables/lists/tasks, definition lists, footnotes, images, details, math, fenced code, Mermaid, and ECharts blocks.

`EuvCodeBlock` source lives in `ui/src/component/markdown/`, not the display or overlay module. Its sizing variants are `AutoExpand`, `AutoExpandHeight`, `AutoExpandWidth`, and `Fixed`. `CodeThemePalette::{from_name, resolve, token_style}` provides Eva Light/Dark Bold syntax colors; `parse_code_fence_info` returns `(language, filename, highlighted_lines)`.

`EuvMermaid { source, tokens, style, on_copy }` parses and draws native vector diagrams. `MermaidDiagram` has exactly 11 variants: `Flowchart`, `Sequence`, `State`, `Class`, `Er`, `Pie`, `Gantt`, `Timeline`, `Mindmap`, `XyChart`, and `GitGraph`. Public helpers are `parse_mermaid_diagram`, `measure_mermaid_diagram`, and `draw_mermaid_diagram`.

```rust
let markdown: NodeId = view! {
    EuvMarkdown {
        source: "# Release\n\n- [x] Native scene\n- [ ] Device pass".to_string()
        tokens: tokens
    }
};
let mermaid: NodeId = view! {
    EuvMermaid {
        source: "flowchart LR\n  A[Source] --> B[Scene]".to_string()
        tokens: tokens
    }
};
let page: NodeId = view! {
    column {
        { markdown }
        { mermaid }
    }
};
```

The example above was compile-checked against this baseline. Runtime Markdown/Mermaid rendering still requires a scene or device test.

Evidence: `ui/src/component/markdown/struct.rs:131-544`, `ui/src/component/markdown/enum.rs:5-262`, `ui/src/component/markdown/fn.rs:2563,3318`, `ui/src/component/mermaid/struct.rs:401-419`, `ui/src/component/mermaid/enum.rs:171-196`, `ui/src/component/mermaid/fn.rs:42,91,203`.

## 4. Charts

Use the small `EuvChart` for `Bar`, `Line`, or `Area`; use `EuvEChart` for the full declarative ECharts-compatible option model. `EuvEChart` props are `option: EuvChartOption`, optional `option_signal`, `option_loader`, `tokens`, `style`, `interactive` (default true), `on_point_click`, `on_legend_change`, and `on_zoom_change`.

`EuvChartOption::default()` is valid. Its documented fields (crate-private storage with generated accessors) include Cartesian grids/axes, polar/radar/single-axis/calendar/geo coordinates, tooltip, data zoom, visual map, toolbox, dataset, color palette, series, and background. `annotations` belongs to series payloads, not `EuvChartOption`. `EuvChartSeries` pairs `name`, optional `color`, `visible`, and `data: EuvChartSeriesData`; use the concrete series payload structs in `chart/model/struct.rs` rather than untyped tuples.

Public low-level entry points:

- `render_echart_to_display_list(option, state, bounds, tokens, display_list) -> EuvChartRenderResult`
- `render_echart_in_viewport(option, state, bounds, visible_viewport, tokens, display_list) -> EuvChartRenderResult`
- `format_chart_number(value, unit_suffix)` and `format_chart_time(value, span)`

```rust
let chart: NodeId = view! {
    EuvChart {
        title: "Weekly builds".to_string()
        kind: EuvChartKind::Bar
        data: vec![
            EuvChartPoint::new("Mon".to_string(), 12.0),
            EuvChartPoint::new("Tue".to_string(), 18.0),
        ]
        tokens: tokens
    }
};
```

The example above was compile-checked. Interactive ECharts behavior is covered by `ui/tests/chart`; do not infer hit-testing or viewport behavior from compilation alone.

Evidence: `ui/src/component/chart/widget/struct.rs:3-45`, `ui/src/component/chart/model/struct.rs:1203-1270`, `ui/src/component/chart/model/enum.rs:245-321`, `ui/src/component/chart/engine/fn.rs:17-45`, `ui/src/component/shadcn_complete/enum.rs:1-11`.

## 5. Media and documents

| Component | Construction / key props |
|---|---|
| `EuvImage` | `EuvImage::new(asset, tokens)`; `.with_fit(MediaFit::{Contain,Cover,Fill,ScaleDown})`; props `asset`, `fit`, `caption`, `tokens`, `style` |
| `EuvSvgView` | `EuvSvgView::new(document, label, tokens)`; `document: SvgDocument`, `label`, `tokens`, `style` |
| `EuvGifPlayer` | `EuvGifPlayer::new(state, tokens)`; `state: Signal<GifAnimation>` |
| `EuvLivePhoto` | `EuvLivePhoto::new(state, tokens)`; `state: Signal<LivePhotoAsset>` |
| `EuvVideoPlayer` | `EuvVideoPlayer::new(state, tokens)`; `state: Signal<VideoTrack>` |
| `EuvAudioPlayer` | `EuvAudioPlayer::new(state, tokens)`; `state: Signal<AudioTrack>` |
| `EuvPdfViewer` | `EuvPdfViewer::new(state, tokens)`; `state: Signal<PdfDocument>` |
| `EuvHtmlView` | `EuvHtmlView::new(document, tokens)`; `.on_link(...)`; `document: HtmlDocument`, optional `on_link: HtmlLinkCallback`, `tokens` |

`resolve_svg_physical_dimensions(bounds, scale_factor)` is public; keep the physical scale factor when sizing SVG output. Media controls own playback state; the page supplies reactive decoded asset/document state and theme tokens.

Evidence: `ui/src/component/media/struct.rs:3-113`, `ui/src/component/media/impl.rs:16,158,319,489,794,1046,1288,1575`, `ui/src/component/media/fn.rs:115`.

## 6. Viewport3D

`EuvViewport3D::new(tokens)` is the builder entry point. Fluent methods include `mode`, `game`, `studio`, `show_inspector`, `painter`, `on_key_input`, `on_select_node`, `on_material_change`, and `on_live_link_toggle`.

- Modes: `EuvViewport3DMode::{Game, Studio}`.
- Navigation: `EuvViewport3DNavigationMode::{Orbit, Pan, Fly}`.
- Inspector tabs: `Scene`, `Materials`, `Camera`, `LiveLink`.
- Live-link status: `Disconnected`, `Connecting`, `Connected`, `Syncing`, `Error`.
- `EuvViewport3DCameraState` supports orbit/pan/zoom/key navigation, camera presets, `to_camera3d`, `from_imported_scene`, and `from_world`.
- A custom painter replaces the built-in grid / `Renderer3D` pass; a supplied `World3D` and optional quality signal select the direct 3D rendering path.

Mount through the full props surface in `viewport3d/struct.rs`; required reactive fields include `camera`, `fullscreen`, `inspector_open`, `active_tab`, `selected_node`, and `selected_material`, in addition to `title`, `mode`, `show_inspector`, and `tokens`.

Evidence: `ui/src/component/viewport3d/struct.rs:5-283`, `ui/src/component/viewport3d/enum.rs:1-51`, `ui/src/component/viewport3d/impl.rs:416-590`.

## 7. Validation status

Public exports, prop names, enum variants, and helper signatures were checked against the pinned source. `cargo check -p euv-ui -p euv-example`, seven `theme::` tests, and 21 `chrome_policy::` tests passed. The Markdown/Mermaid and small-chart snippets were compile-checked. No media playback, ECharts interaction, 3D/GPU rendering, or physical-device behavior was exercised.
