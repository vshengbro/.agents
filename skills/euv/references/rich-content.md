# euv-ui 0.73.13 rich content and public component index

> Baseline: euv **0.73.13** / `f8131536bac6eff5b69c0d9d7957711681d58506`.
> Examples are illustrative and were not compiled as standalone crates. Focused HTML-preview, code-preview, font, layout, render, and anomaly tests are listed in [verification.md](verification.md); source inspection alone is not runtime evidence.
> Component, type, and helper names below are publicly re-exported by `euv_ui`; module rows are source lookup paths. Verify signatures in the cited module before changing call sites.
> See [public-api.md](public-api.md) for non-component exports and [verification.md](verification.md) for runtime gates.

## 1. Rendering and style boundary

`euv-ui` composes a retained native scene graph. Styles are typed `Style` values resolved from `ThemeTokens`; native component styling has no CSS class registry, stylesheet injection, DOM template layer, or browser `class!` macro. The crate-private HTML preview separately applies a bounded CSS subset to preview content. The token bundle is exactly 23 `ThemePalette` color fields plus 16 `ThemeGeometry` fields, shared by 17 schemes and two modes.

- Layout display modes are `Display::{Flex, Block, Grid, None}` and length units include `Length::{Auto, FitContent, Number, Percent, Fraction, ViewportWidth, ViewportHeight}`. Use `Width::Size(Length::FitContent)` with default `Flex::AlignSelf(AlignSelf::Auto)` for compact inline pills that must hug text in columns and vertically center in rows.
- Use typed text properties (`TextAlign`, font size/weight, line height, wrapping) and component-owned layout for wrapping labels and badges. Do not port browser-only inline-box fixes into Rust styles.
- Native `euv-docs` uses `DocsViewerState::home_route()` (`/` when present, otherwise the home/first page), mounts the recursive catalog tree as its sidebar, and exposes a real sidebar-free `/directory` page. Sidebars are hidden on home and `/directory` and project-scoped inside project routes. The current viewer omits mobile bottom navigation; the header directory button opens the scoped drawer directly, and clickable breadcrumbs come from `DocsViewerState::breadcrumb_trail_for_route` plus `EuvAppShell::{breadcrumb_trail,on_breadcrumb_click}`. `DOCS_BNAV_CATALOG_ROUTE` remains a legacy public sentinel but is not mounted by the current viewer. Static HTML and native catalog copy feedback reset after 1800 ms.
- Overlay layers use the nine public `Z_INDEX_*` constants in `ui/src/theme/token/const.rs`: 1, 100, 140, 150, 200, 201, 1000, 1100, 1200. There is no class-registry z-index test; exercise `EuvOverlayStack` and scene tests instead.
- Safe area is runtime `SafeAreaInsets` from `use_window()` or `Context::get_safe_area()`, not a CSS environment-variable contract.

Evidence: `ui/src/lib.rs`, `ui/src/theme/token/struct.rs`, `core/src/style/layout_prop/enum.rs`, `ui/src/theme/token/const.rs`, `docs/src/viewer/impl.rs`, `docs/src/viewer/const.rs`, `docs/src/viewer/fn.rs`, `docs/src/generator/const.rs`.

## 2. Component module inventory

`ui/src/component/mod.rs` declares 30 modules: 29 public component modules and crate-private `html_preview`. Module names are lookup paths, not consumer namespaces; use full public type names such as `EuvKanbanBoard`, `EuvKanbanColumn`, and `EuvKanbanCard`.

| Module | Public entry points / models |
|---|---|
| `ai_dev` | `EuvChatMessage`, `EuvChatThread`, `EuvChatComposer`, `ChatMessageData`, `ChatToolCall`, `ChatAttachment`, `ChatRole`, `ChatToolStatus`, `ChatActionCallback`, `ChatFeedbackCallback`, `ChatFeedbackKind`, `ChatMessageIdCallback`, `ChatSendCallback`, `EuvDiffViewer`, `DiffLine`, `DiffHunk`, `DiffSummary`, `EuvJsonTree`, `EuvLogViewer`, `EuvRichTextToolbar`, `compute_composer_height`, diff/log/JSON helpers |
| `ai_dynamic` | `EuvAiDynamicUi`, `AiDynamicSpec`, `AiDynamicNode`, `AiDynamicOp`, `AiDynamicSource`, `AiDynamicStateMap`, `AiDynamicEvalScope`, `AiDynamicHostEvent`, `AiDynamicParseError`, `AiDynamicHostCallback`, spec/streaming parsers, prompt/schema helpers, expression/template/ops helpers |
| `button` | `EuvButton`, `EuvButtonVariant`, `EuvButtonSize` |
| `card` | `EuvCard`, `EuvHeader`, `EuvStatCard` |
| `chart` | `EuvEChart`, `EuvChartOption`, `EuvChartSeries`, `EuvChartSeriesData`, `EuvChartState`, `EuvChartRenderResult`, hit/legend/slider results, coordinate/series models and enums; rendering and formatting helpers |
| `data_display` | `EuvTag`, `EuvAvatar`, `EuvIcon`, `EuvIconName`, `EuvKbd`, `EuvTypography`, `EuvTypographyVariant`, `EuvEmpty`, `EuvSkeleton`, `EuvSpinner`, `EuvTimelineItem`, `EuvTimeline`, `EuvList`, `EuvTreeNode`, `EuvTree` |
| `data_kit` | `EuvDataGrid`, `EuvDataGridColumn`, `EuvDataGridSort`, `EuvDataGridSortDir`, `EuvKanbanBoard`, `EuvKanbanColumn`, `EuvKanbanCard`, `EuvDescriptions`, `EuvDescriptionItem`, `EuvResult`, `EuvEmptyState`, `EuvTour`, `EuvNotificationCenter`, `EuvPropertyInspector`, `EuvPropertyGroup`, `EuvPropertyField` |
| `display` | `EuvBadge`, `EuvAlert`, `EuvProgress`, `EuvTone`, `EuvVirtualList`, `EuvVirtualListHandle`, `FenwickHeightTree`, `EuvTable` |
| `doc_kit` | `EuvDocTocItem`, `EuvDocToc`, `EuvDocPagerLink`, `EuvDocPager`, `EuvDocSectionGroup`, `EuvDocSectionNav`, `EuvDocMetaBar` |
| `form` | `EuvInput`, `EuvInputSize`, `EuvField`, `EuvSwitch`, `EuvCheckbox`, `EuvSegmented` |
| `form_extra` | `EuvLabel`, `EuvForm`, `EuvTextarea`, `EuvNumberInput`, `EuvRadioGroup`, `EuvSlider`, `EuvSelect`, `EuvRating`, `EuvColorPicker`, `EuvTimePicker`, `EuvTagInput` |
| `forms_kit` | `EuvAutocomplete`, `EuvSearchBar`, `EuvMentionInput`, `EuvMentionCandidate`, `EuvDateRangePicker`, `EuvDateRange`, `EuvCalendarDate`, `EuvRangeSlider`, `EuvFileUpload`, `EuvUploadFileItem`, `EuvMultiSelect`, `EuvRichSelect`, `EuvRichSelectOption`, `EuvCascader`, `EuvCascaderOption`, `EuvTransfer`, `EuvTransferItem`, `EuvFormValidator`, `EuvFormField`, `EuvValidationRule`, `EuvValidationPredicate`, `EuvValidationState` |
| `fullscreen_btn` | `EuvFullscreenButton`, `EuvFullscreenButtonMode`, icon/surface/style/corner helpers, toolbar parity helpers, portal animations, `schedule_copy_feedback_reset`, `COPY_FEEDBACK_RESET_MS` |
| `layout` | `EuvAppShell`, `EuvShellLayoutMode`, `EuvDivider`, `EuvPage`, `EuvActionRow`, `EuvStatGrid`, public shell layout constants |
| `layout_kit` | `EuvPageScaffold`, `EuvSection`, `EuvSettingRow`, `EuvGameViewportFrame`, `EuvStack`, `EuvResponsiveGrid`, `EuvMasonry`, `EuvSplitPane`, `EuvToolbar`, `EuvActionBar`, `EuvBackToTop`, `EuvAnchorNav`, `EuvAffix`, `EuvWatermark` |
| `markdown` | `EuvMarkdown`, `EuvCodeBlock`, `EuvCodeBlockAction`, `CodeBlockActionCallback`, `EuvCodeLanguage`, `CodeThemePalette`, `CodeTokenKind`, `EuvCodeBlockSizeMode`, Markdown AST/block/inline models and parser helpers (`CodeLang` is `pub(crate)` as of `0.78.8`) |
| `media` | `EuvImage`, `EuvSvgView`, `EuvGifPlayer`, `EuvLivePhoto`, `EuvVideoPlayer`, `EuvAudioPlayer`, `EuvPdfViewer`, `EuvHtmlView`, `HtmlLinkCallback` |
| `mermaid` | `EuvMermaid`, `MermaidDiagram` and its 11 diagram payload families, parser/measure/draw helpers |
| `nav_extra` | `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvAccordionItem`, `EuvAccordion`, `EuvToc` |
| `navigation` | `EuvNavItem`, `EuvSidebarNav`, `EuvTabs`, `EuvBottomNav` |
| `overlay` | `EuvModal`, `EuvToast` |
| `overlay_extra` | `EuvDrawer`, `EuvSheet`, `EuvPopover`, `EuvTooltip`, `EuvDropdown`, `EuvNotification`, `EuvLoading`, `EuvWebViewSheet`, `EuvExternalLink`, `EuvExternalOpenCallback` |
| `scene_studio` | `EuvSceneStudio`, `EuvFluidViewport`, `EuvFluidSolverKind`, `EuvRaytraceViewport`, `EuvRaytracePreset`, target-dimension/preset/scene helpers |
| `shadcn_complete` | `EuvChart`, `EuvChartPoint`, `EuvChartKind`, `EuvCombobox`, `EuvDataTable`, `EuvDatePicker`, `EuvInputGroup`, `EuvItem`, `EuvNativeSelect`, `EuvNavigationMenu`, `EuvResizable`, `EuvSeparator`, `EuvSonner`, `EuvDirection`, `EuvTextDirection`, `EuvTraceSpan`, `EuvTrace`, `EuvAttachment`, `EuvBubble`, `EuvMarker`, `EuvQuestionnaire`, `EuvContextMenu` |
| `shadcn_extra` | `EuvAlertDialog`, `EuvCollapsible`, `EuvToggleGroup`, `EuvInputOtp`, `EuvCommand`, `EuvHoverCard`, `EuvCalendar`, `EuvAspectRatio`, `EuvMenubar`, `EuvCarousel` |
| `streaming_md` | `EuvStreamingMarkdown`, `StreamingMarkdownParser`, `StreamingMdBlock`, `StreamingMdInline`, `StreamingMdListItem`, `StreamingParseDelta`, `CitationSource`, `StreamingFootnote`, `HealedMarkdownTail`, math parser/layout/paint helpers, `EuvMathCanvas` |
| `surface` | `EuvPageContainer`, `EuvPanel`, `EuvSpace`, `EuvGrid`, `EuvScrollArea`, `EuvSplitter`, `EuvNavbar`, `EuvFooter`, `EuvButtonGroup`, `EuvToggle` |
| `viewport3d` | `EuvViewport3D`, camera/node/material/scene/live-link models, painter/key/node/material/live-link callbacks, projection/grid/readout helpers |
| `vscode_explorer` | `EuvVscodeExplorerRow`, `VscodeIconTheme`, `VscodeExplorerPalette`, `VscodeGitStatus`, `mount_vscode_explorer_rows`, `rasterize_vscode_svg_icon` (returns `None` on `wasm32`) |

Evidence: `ui/src/component/mod.rs` and each module's `mod.rs` / `pub use`.

## 3. Markdown, code, and Mermaid

`EuvMarkdown` takes raw `source: String`, `tokens: ThemeTokens`, and optional `style`, `text_select`, `asset_base`, `code_block_size_mode`, `code_blocks_collapsed_by_default`, `code_preview_disabled`, `on_link`, `on_copy`, and `on_toggle_task`. It natively composes headings, rich inline text, GFM tables/lists/tasks, definition lists, footnotes, images, details, math, fenced code, Mermaid, and ECharts blocks.

`EuvCodeBlock` source lives in `ui/src/component/markdown/`, not the display or overlay module. Its sizing variants are `AutoExpand`, `AutoExpandHeight`, `AutoExpandWidth`, and `Fixed`. Toolbar controls include `show_collapse_button(bool)` (default `false`),
`show_fullscreen_button(bool)` (the underlying `Option<bool>` prop defaults to
visible when omitted), `header_actions(Vec<EuvCodeBlockAction>)`, and
`header_action(...)`; action constructors are `EuvCodeBlockAction::{icon,text,icon_text}`. Direct callers that set `collapsed_by_default(true)` must also call `show_collapse_button(true)`; Markdown and Streaming Markdown forward both options automatically. Its `language` prop accepts `EuvCodeLanguage` (`Rust`, `Markdown`, `Html`, `Auto`, `Custom(...)`, etc.); for explicit `Markdown` and `Html` blocks, and for `Auto` when a supplied filename resolves to Markdown (`.md`/`.mdx`/`.markdown`) or HTML (`.htm`/`.html`), `EuvCodeBlock` exposes native `Preview`/`Code` toggling. `default_preview: true` starts in Preview; the builder `.allow_preview(false)` sets `preview_disabled: true`; other languages or unrecognized/missing filenames show no toggle. Parent Markdown uses `code_preview_disabled` and `.allow_code_preview(false)`; nested Markdown previews disable their own code preview to prevent recursion. `collapsed_by_default` mounts only the header until the user expands the block (default `false`). `CodeThemePalette::{from_name, resolve, token_style}` provides Eva Light/Dark Bold syntax colors; `parse_code_fence_info` returns `(language, filename, highlighted_lines)`. `EuvMarkdownQuote`, `EuvMarkdownList`, and `EuvMarkdownDetails` expose `code_blocks_collapsed_by_default` and `code_preview_disabled` for nested fenced blocks.

Markdown images preserve intrinsic aspect ratio with `Height::Auto`, max-width/max-height bounds, and no visible alt caption; alt text is retained as accessibility metadata. `EuvMarkdownImage::apply_loaded_image_result(tree, ctx, (root, lightbox_portal), alt, tokens, loaded)` commits an asynchronous `Option<ImageBuffer>` result, replacing the placeholder or collapsing the container and marking layout/paint dirty. Inline code wraps left-aligned instead of clipping or centering. Loading placeholders expose no button chrome.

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

The Markdown/Mermaid example above is illustrative and was not compiled during this sync. Runtime Markdown/Mermaid rendering still requires a scene or device test.

Evidence: `ui/src/component/markdown/struct.rs`, `ui/src/component/markdown/enum.rs`, `ui/src/component/markdown/fn.rs`, `ui/src/component/mermaid/model/struct.rs`, `ui/src/component/mermaid/model/enum.rs`, `ui/src/component/mermaid/parser/fn.rs`, `ui/src/component/mermaid/widget/fn.rs`.

### Streaming Markdown and AI/dev surfaces

- `EuvStreamingMarkdown` binds `content: Signal<String>`, `is_streaming: Signal<bool>`, and `tokens`; optional fields cover citations, max height, thinking elapsed time, `code_blocks_collapsed_by_default`, and link/citation/copy callbacks. It keeps committed blocks stable while healing and patching only the active tail.
- `StreamingMarkdownParser::push_chunk(...)` returns `StreamingParseDelta`; `heal_streaming_markdown(tail)` returns `HealedMarkdownTail`. Public math helpers include `parse_latex_math`, `measure_math_node`, `layout_math_boxes`, and `paint_math_node`.
- `EuvChatThread` binds `messages: Signal<Vec<ChatMessageData>>` and `tokens`; optional fields include `max_height`, `auto_height`, `code_blocks_collapsed_by_default`, empty-state text, `style`, and callbacks. `auto_height(true)` removes the internal vertical scroll container. `ChatMessageData` and `EuvChatMessage` expose `token_usage: String`; `EuvChatMessage` also exposes `code_blocks_collapsed_by_default` and `full_width_bubble(bool)`. `EuvChatComposer` binds draft/streaming signals, optional `status_text: Option<Signal<String>>` telemetry, and Send/Stop/Attach callbacks; Send remains available during streaming when a non-empty draft exists. `EuvChatMessage` embeds `EuvStreamingMarkdown` for assistant output. `on_feedback` receives `(message_id, ChatFeedbackKind)`, and token usage appears in the hover action bar for both user and assistant messages.
- `EuvDiffViewer`, `EuvJsonTree`, `EuvLogViewer`, and `EuvRichTextToolbar` cover word/line diffs, JSON inspection, virtualized logs, and Markdown formatting actions.

Evidence: `ui/src/component/streaming_md/widget/struct.rs`, `ui/src/component/streaming_md/widget/impl.rs`, `ui/src/component/streaming_md/parser/struct.rs`, `ui/src/component/streaming_md/healer/fn.rs`, `ui/src/component/streaming_md/math_layout/fn.rs`, `ui/src/component/ai_dev/chat/struct.rs`, `ui/src/component/ai_dev/chat/impl.rs`.

### HTML code preview

`html_preview` is a crate-private source module, not a public component. Its
`HtmlPreviewDocument`, tokenizer, CSS subset, and renderer are reached through
`EuvCodeBlock` with explicit `EuvCodeLanguage::Html` or `Auto` plus an HTML
filename (`.htm`/`.html`). It renders headings, paragraphs, lists, tables, links,
code, basic inline formatting, and limited CSS into the native scene graph.
Scripts/comments/head/style/noscript content is not rendered; supported CSS rules
extracted from `<style>` elements are applied while the stylesheet text itself is
omitted. Interactive HTML controls and images are represented as preview
badges/placeholders. Limits
are 64 nesting levels, 4096 scene nodes, and 256 style rules. Use `EuvHtmlView`
only for the separate parsed `HtmlDocument` media component.

### AI Dynamic UI

`EuvAiDynamicUi::new(source, tokens)` mounts `AiDynamicSpec` JSON into native
widgets. `AiDynamicSource::{Spec,SpecSignal,JsonSignal}` selects static,
reactive, or raw JSON input. Progressive partial-JSON auto-closing and the live
streaming badge for `JsonSignal` require the explicit `.streaming_mode(true)`
builder flag (or `streaming_mode: true` in `view!`); the default is `false`.
Public helpers include `parse_ai_dynamic_spec`, `parse_streaming_ai_dynamic_spec`,
`ai_dynamic_ui_prompt_contract`, `ai_dynamic_ui_json_schema`,
`eval_ai_dynamic_expr`, `eval_ai_dynamic_bool`,
`interpolate_ai_dynamic_template`, and `execute_ai_dynamic_ops`.
`eval_ai_dynamic_expr` and `eval_ai_dynamic_bool` take `&AiDynamicStateMap` and
`&AiDynamicEvalScope`. `AiDynamicHostCallback` consumes `AiDynamicHostEvent`
by value; its variants are `EmitAction`, `OpenWebView`, `CloseWebView`, and
`CopyText`. `parse_ai_dynamic_spec` returns
`Result<AiDynamicSpec, AiDynamicParseError>`.
Supporting public models are `AiDynamicTone`, `AiDynamicButtonVariant`,
`AiDynamicTextStyle`, `AiDynamicChartKind`, `AiDynamicAlign`,
`AiDynamicTabPane`, `AiDynamicKeyValue`, `AiDynamicChartDatum`,
`AiDynamicFileNode`, and `AiDynamicToastState`; see
[public-api.md](public-api.md#2-thirty-component-modules) and
[api-ui.md](api-ui.md#kit-entry-points) for the complete `ai_dynamic` inventory.
`AI_DYNAMIC_MAX_DEPTH = 16`, `AI_DYNAMIC_MAX_NODES = 512`, and
`AI_DYNAMIC_MAX_OPS_PER_HANDLER = 64` bound untrusted specifications; the module
also exports the expression-depth, repeat-item, grid-column, schema, default,
and prompt constants.

## 4. Charts

Use the small `EuvChart` for `Bar`, `Line`, or `Area`; use `EuvEChart` for the full declarative ECharts-compatible option model. `EuvEChart` props are `option: EuvChartOption`, optional `option_signal`, `option_loader`, `tokens`, `style`, `interactive` (default true), `on_point_click`, `on_legend_change`, and `on_zoom_change`.

`EuvChartOption::default()` is valid. Its documented fields (crate-private storage with generated accessors) include Cartesian grids/axes, polar/radar/single-axis/calendar/geo coordinates, tooltip, data zoom, visual map, toolbox, dataset, color palette, series, and background. `annotations` belongs to series payloads, not `EuvChartOption`. `EuvChartSeries` pairs `name`, optional `color`, `visible`, and `data: EuvChartSeriesData`; use the concrete series payload structs in `chart/model/struct.rs` rather than untyped tuples.

Public low-level entry points:

- `render_echart_to_display_list(option, state, bounds, tokens, display_list) -> EuvChartRenderResult`
- `render_echart_in_viewport(option, state, bounds, visible_viewport, tokens, display_list) -> EuvChartRenderResult`
- `format_chart_number(value, unit_suffix)` and `format_chart_time(value, span)`
- `euv_chart_data_view_build_count`, `euv_chart_lazy_materialize_count`, and `euv_chart_paint_build_count` for lazy-materialization/paint telemetry

`EuvEChart` cards use rounded clipping and contained fullscreen portals; axis labels, toolbox icons, and chart content must remain inside card bounds on mobile and desktop.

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

The chart example above is illustrative and was not compiled during this sync. Interactive ECharts behavior is covered by `ui/tests/chart` and `ui/tests/chart_layout`; focused regressions include `echart_hidpi_hover_updates_display_list_digest_and_preserves_rounded_card_corners`, `all_echarts_families_have_zero_top_text_or_icon_clipping_on_mobile_and_desktop`, and `echart_viewport_clip_and_narrow_card_containment_never_overflow`. Do not infer hit-testing or viewport behavior from source inspection alone.

Evidence: `ui/src/component/chart/widget/struct.rs`, `ui/src/component/chart/model/struct.rs`, `ui/src/component/chart/model/enum.rs`, `ui/src/component/chart/engine/fn.rs`, `ui/src/component/chart/scale/fn.rs`, `ui/src/component/shadcn_complete/enum.rs`.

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

Evidence: `ui/src/component/media/struct.rs`, `ui/src/component/media/impl.rs`, `ui/src/component/media/fn.rs`.

## 6. Viewport3D

`EuvViewport3D::new(tokens)` is the builder entry point. Fluent methods include `mode`, `game`, `studio`, `show_inspector`, `painter`, `on_key_input`, `on_select_node`, `on_material_change`, and `on_live_link_toggle`.

- Modes: `EuvViewport3DMode::{Game, Studio}`.
- Navigation: `EuvViewport3DNavigationMode::{Orbit, Pan, Fly}`.
- Inspector tabs: `Scene`, `Animation`, `Materials`, `Camera`, `LiveLink`.
- Live-link status: `Disconnected`, `Connecting`, `Connected`, `Syncing`, `Error`.
- `EuvViewport3DCameraState` supports orbit/pan/zoom/key navigation, camera presets, and `to_camera3d`.
- `EuvViewport3DSceneSummary::from_imported_scene(&ImportedScene3D)` and `from_world(&World3D)` build Studio inspector summaries.
- A custom painter replaces the built-in grid / `Renderer3D` pass; a supplied `World3D` and optional quality signal select the direct 3D rendering path.

### Shared `World3D` state accessors

`World3D` stores its mesh library, static BVH, dynamic BVH, and mesh-local BVH cache behind `Arc`; cloning a world shares those allocations until mutation. The nine public accessors cover the first three stores:

| Store | Immutable | Mutable (copy-on-write) | Replace |
|---|---|---|---|
| Mesh library | `get_mesh_library() -> &Vec<MeshLodChain>` | `get_mut_mesh_library() -> &mut Vec<MeshLodChain>` | `set_mesh_library(Vec<MeshLodChain>) -> &mut Self` |
| Static BVH | `get_bvh() -> &Bvh3D` | `get_mut_bvh() -> &mut Bvh3D` | `set_bvh(Bvh3D) -> &mut Self` |
| Dynamic BVH | `get_dynamic_bvh() -> &Bvh3D` | `get_mut_dynamic_bvh() -> &mut Bvh3D` | `set_dynamic_bvh(Bvh3D) -> &mut Self` |

These methods are infallible. Mutable accessors call `Arc::make_mut`, cloning only when the allocation is shared; setters install a newly allocated `Arc` and return the world for chaining. `mesh_local_bvhs` remains internal with no public accessor. UI code should use `register_mesh`, normal world mutation, and `ensure_bvh` rather than replacing acceleration structures arbitrarily; `EuvViewport3DSceneSummary::from_world` reads meshes through `get_mesh_library()`.

Evidence: `core/src/game/engine3d/world/struct.rs`, `core/src/game/engine3d/world/impl.rs`, `ui/src/component/viewport3d/impl.rs`.

`EuvViewport3D::new(tokens)` initializes Game-mode defaults. The minimal component surface is `title`, `camera`, `fullscreen`, and `tokens`; `mode`, `debug_view`, inspector state, scene summary, world, quality, painter, and callbacks are configurable props. Do not treat builder-initialized signals as externally required fields.

Evidence: `ui/src/component/viewport3d/struct.rs`, `ui/src/component/viewport3d/enum.rs`, `ui/src/component/viewport3d/impl.rs`, `ui/src/component/viewport3d/fn.rs`, `ui/src/component/viewport3d/type.rs`, `core/src/game/engine3d/world/struct.rs`, `core/src/game/engine3d/world/impl.rs`.

## 7. Validation status

Public exports, prop names, enum variants, and helper signatures were checked against the pinned `0.73.13` source. Relevant suites include `ui/tests/{chart,chart_layout,theme,components,fullscreen_btn,forms_kit,round2_forms,layout_data_kit,html_preview,markdown_fixes,mermaid_layout,scene_studio,streaming_md,viewport3d,webview_sheet}`. Exercise the eight HTML-preview tests, code-preview toggle test, mixed CJK/English Markdown test, `input_trailing_slot_renders_inline_without_text_overlap_or_wrap`, `password_input_clears_placeholder_initial_value_and_toggles_plaintext_without_overlap`, and `round4_tooltip_portal_zero_reflow_hovercard_escape_and_live_theme_hover_styles`. No media playback, ECharts interaction, 3D/GPU rendering, or physical-device behavior is proven by source inspection; run the cited tests and protocol suites for runtime evidence. Native Markdown/Mermaid/catalog copy feedback auto-resets after 1800 ms, and `/directory` is a real native docs route.
