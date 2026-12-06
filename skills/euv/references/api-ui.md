# euv-ui public API

Source: `ui/src/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Curated public API, not an exhaustive rustdoc dump. Names/signatures were
checked in source; examples are **not compiled** as standalone crates.

`euv-ui` is a separate crate, not re-exported by `euv`. Add it with
`cargo add euv-ui` and import `euv_ui::*`. Direct dependencies are `euv` and
`lombok-macros`; `default = []` plus 17 `theme-*` features select the
compile-time default through `active_feature_scheme()`. All 17 schemes remain
runtime-resolvable.

The private source modules `brand`, `chrome_policy`, `component`, `hook`,
`overlay_stack`, `router`, and `theme` are glob-re-exported at the crate root;
the root also re-exports `euv::TextSelectMode`.

## Component module map

`component` has **27 child source modules**: the original 20 (`button`, `card`,
`chart`, `data_display`, `display`, `doc_kit`, `form`, `form_extra`, `layout`,
`markdown`, `media`, `mermaid`, `nav_extra`, `navigation`, `overlay`,
`overlay_extra`, `shadcn_complete`, `shadcn_extra`, `surface`, `viewport3d`)
plus seven modules added through v0.57.0:

- `ai_dev`: chat, diff, JSON tree, log viewer, rich-text toolbar.
- `data_kit`: Kanban board, data grid, feedback/result/tour/notification,
  property inspector.
- `forms_kit`: autocomplete/search/mention, date/range/upload pickers,
  multi/rich/cascader/transfer selectors, validation.
- `layout_kit`: toolbar/action bar/anchor/affix/watermark, stack/responsive
  grid/masonry/split pane, page scaffold/section/setting row/game frame.
- `scene_studio`: fluid viewport, raytrace viewport, scene studio sandbox.
- `streaming_md`: streaming Markdown parser/healer, LaTeX math layout,
  citations and streaming widget.
- `fullscreen_btn`: icon-only fullscreen control and surface policy.

Component descriptors implement `Component` and mount through
`Component::mount(...)`. Most derive `Props` for named attributes such as
`EuvButton { label: ..., tokens: ... }`; positional PascalCase component calls
are rejected. `EuvRouterOutlet` is hand-written.

## Core components

- `EuvButton::{new,on_click,variant,size,secondary,outline,ghost,destructive,
  link,small,large,icon,disabled,resolved_style}`; variants are
  `EuvButtonVariant` and sizes are `EuvButtonSize`.
- `EuvCard`, `EuvHeader`, `EuvStatCard`, `EuvTag`, `EuvAvatar`, `EuvIcon`,
  `EuvKbd`, `EuvTypography`, `EuvEmpty`, `EuvSkeleton`, `EuvSpinner`,
  `EuvTimeline`, `EuvList`, `EuvTree`.
- `EuvBadge`, `EuvAlert`, `EuvProgress`, `EuvVirtualList`, `EuvTable`.
- `EuvInput`, `EuvField`, `EuvSwitch`, `EuvCheckbox`, `EuvSegmented`,
  `EuvLabel`, `EuvForm`, `EuvTextarea`, `EuvNumberInput`, `EuvRadioGroup`,
  `EuvSlider`, `EuvSelect`, `EuvRating`, `EuvColorPicker`, `EuvTimePicker`,
  `EuvTagInput`.
- `EuvAppShell`, `EuvDivider`, `EuvPage`, `EuvActionRow`, `EuvStatGrid`.
- `EuvImage`, `EuvSvgView`, `EuvGifPlayer`, `EuvLivePhoto`, `EuvVideoPlayer`,
  `EuvAudioPlayer`, `EuvPdfViewer`, `EuvHtmlView`.
- Navigation/overlays/surfaces: `EuvSidebarNav`, `EuvTabs`, `EuvNavItem`,
  `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvAccordion`, `EuvToc`,
  `EuvModal`, `EuvToast`, `EuvDrawer`, `EuvSheet`, `EuvPopover`,
  `EuvTooltip`, `EuvDropdown`, `EuvNotification`, `EuvLoading`,
  `EuvPageContainer`, `EuvPanel`, `EuvSpace`, `EuvGrid`, `EuvScrollArea`,
  `EuvSplitter`, `EuvNavbar`, `EuvFooter`, `EuvButtonGroup`, `EuvToggle`.
- The `shadcn_complete` and `shadcn_extra` modules include chart, combobox,
  data table, date picker, command, calendar, carousel, menubar, trace and
  chat-related descriptors. Prefer the module map/source for the full list.

## Charts, Markdown, Mermaid and documentation

- `EuvEChart` is the native chart component. `EuvChartOption` is the root
  configuration model; public entry points include `new`, `from_signal`,
  `option`, `option_signal`, `option_loader`, `tokens`, `interactive`,
  `on_point_click`, `on_legend_change`, and `on_zoom_change`.
- `EuvChartOption` builders include `title`, `legend`, `add_grid`, `x_axis`,
  `y_axis`, `polar`, `radar`, `single_axis`, `calendar`, `geo`, `tooltip`,
  `data_zoom`, `visual_map`, `toolbox`, `dataset`, `color_palette`,
  `add_series`, and `background`.
- Public series types include `EuvChartSeries`, `EuvChartLineSeries`,
  `EuvChartBarSeries`, `EuvChartPieSeries`, `EuvChartScatterSeries`,
  `EuvChartCandlestickSeries`, `EuvChartHeatmapSeries`,
  `EuvChartSankeySeries`, `EuvChartGraphSeries`, and
  `EuvChartGeoMapSeries`; additional gauge/radial types are also exported.
- Drawing/query helpers: `render_echart_to_display_list`,
  `render_echart_in_viewport`, `hit_test_chart`, `EuvChartState`,
  `compute_chart_min_content_size`.
- `EuvMarkdown`, `EuvCodeBlock`, `parse_markdown_blocks`,
  `parse_markdown_inlines`, `parse_markdown_echart_option`,
  `markdown_heading_slug`, `resolve_markdown_asset_url`, `tokenize_code_line`,
  `format_latex_math`, `EuvMarkdownBlock`, `EuvMarkdownInline`,
  `CodeThemePalette`, `CodeSpan`, `EuvCodeBlockSizeMode`.
- `EuvMermaid`, `parse_mermaid_diagram`, `measure_mermaid_diagram`,
  `draw_mermaid_diagram`, `MermaidDiagram`, `MermaidFlowchart`,
  `MermaidSequence`, `MermaidClassDiagram`, `MermaidErDiagram`,
  `MermaidGanttChart`, and `MermaidGitGraph`.
- `EuvDocToc`, `EuvDocTocItem`, `EuvDocPager`, `EuvDocPagerLink`,
  `EuvDocSectionNav`, `EuvDocSectionGroup`, `EuvDocMetaBar`.

## New kit entry points

Constructors for these descriptors are generated from their public fields by
Lombok `New`/`Props`; consult the corresponding `struct.rs` for exact arguments
or use the named setters below.

- AI dev: `EuvChatMessage`, `EuvChatThread`, `EuvChatComposer`,
  `ChatMessageData`, `ChatToolCall`, `ChatAttachment`, `EuvDiffViewer`,
  `EuvJsonTree`, `EuvLogViewer`, `EuvRichTextToolbar`; helpers include
  `compute_word_diff`, `compute_line_diff`, `flatten_json_tree`,
  `filter_log_entries`, and `apply_markdown_format`.
- Data kit: `EuvKanbanBoard`, `EuvKanbanColumn`, `EuvKanbanCard`,
  `EuvDataGrid`, `EuvDataGridColumn`, `EuvDataGridSort`,
  `EuvDescriptions`, `EuvResult`, `EuvEmptyState`, `EuvTour`,
  `EuvNotificationCenter`, `EuvPropertyInspector`.
  `EuvDataGrid` exposes `filter`, `sorts`, `selected_rows`, `page`,
  `hidden_columns`, `page_size`, `selectable`, and `searchable` setters.
- Forms kit: `EuvAutocomplete`, `EuvSearchBar`, `EuvMentionInput`,
  `EuvDateRangePicker`, `EuvRangeSlider`, `EuvFileUpload`,
  `EuvMultiSelect`, `EuvRichSelect`, `EuvCascader`, `EuvTransfer`,
  `EuvFormValidator`, `EuvFormField`; validator methods include
  `validate_field`, `validate_all`, `error_signal`, `state_signal`,
  `clear_errors`, and `is_valid`.
- Layout kit: `EuvToolbar`, `EuvActionBar`, `EuvAnchorNav`, `EuvAffix`,
  `EuvWatermark`, `EuvStack`, `EuvResponsiveGrid`, `EuvMasonry`,
  `EuvSplitPane`, `EuvPageScaffold`, `EuvSection`, `EuvSettingRow`,
  `EuvGameViewportFrame`. `EuvStack::{vertical,horizontal}` takes tokens;
  responsive grids expose compact/medium/expanded column setters.
- Scene studio: `EuvSceneStudio`, `EuvFluidViewport`, `EuvRaytraceViewport`,
  `EuvFluidSolverKind`, `EuvRaytracePreset`,
  `build_raytrace_preset_scene`, `compute_fluid_target_dims`, and
  `compute_raytrace_target_dims`.
- Streaming Markdown: `EuvStreamingMarkdown`, `StreamingMarkdownParser`,
  `StreamingMdBlock`, `StreamingMdInline`, `CitationSource`,
  `StreamingFootnote`, `heal_streaming_markdown`, `parse_latex_math`,
  `measure_math_node`, `layout_math_boxes`, `paint_math_node`, and
  `EuvMathCanvas`. The widget supports `citations`, `max_height`, and
  `thinking_elapsed_ms`.
- Fullscreen: `EuvFullscreenButton::{enter,exit,toggle}`,
  `EuvFullscreenButtonMode`, `draw_fullscreen_icon`,
  `resolve_fullscreen_button_surface`, and `resolve_fullscreen_corner_insets`.

## 3D viewport

`EuvViewport3D::new(tokens)` creates the reusable viewport. Builders include
`game`, `studio`, `mode`, `show_inspector`, `painter`, `on_key_input`,
`on_select_node`, `on_material_change`, and `on_live_link_toggle`.
Public types include `EuvViewport3DCameraState`,
`EuvViewport3DMode::{Game,Studio}`, `EuvViewport3DInspectorTab`,
`EuvViewport3DNavigationMode`, `EuvViewport3DLiveLinkStatus`, and
`EuvViewport3DDebugView`. Helpers include `project_world_point_to_viewport`,
`draw_viewport3d_studio_grid`, `format_viewport3d_camera_readout`, and
`viewport3d_status_label`.

## Hooks, routing, overlays and themes

- Hooks: `use_theme`, `use_i18n`, `use_breakpoint`, `use_viewport_size`,
  `use_router`, `use_gesture`, `use_gesture_events`, `use_window`.
  `use_router` returns the core `Router`, not `EuvRouter`.
- `EuvRouter::{new,route,with_dynamic_hub,push,replace,back,forward,
  handle_system_back,resolve,outlet}`; route models are `EuvRouteDef`,
  `EuvRouteMatch`, `EuvRouteBuilderFn`, `EuvResolvedRoute`,
  `EuvRouteLifecycleEntry`, plus `EuvRouterOutlet` and `EuvLink`.
- `EuvOverlayStack::{push,remove,dismiss_top,dismiss_all,active_count,
  active_labels,clear,bind_signal}` manages the app-owned portal layer.
- `DesignScheme::all() -> [Self; 17]`; 17 schemes × Light/Dark produce 34
  token sets in `THEME_TOKENS_LUT: OnceLock<[ThemeTokens; 34]>`.
  `ThemeTokens::resolve(scheme, mode)` and `card_style()` are the main entry
  points; `ThemeKey` provides direct LUT indexing.
- Chrome policy: `EuvChromeLayoutPolicy::resolve`, `ResolvedChromeLayout`,
  `ChromePosture`, `NavDockOrientation`, `NavDockPlacement`, and
  `ShellViewportMetrics`.

See [Theme](theme.md) for the scheme/token contract.
