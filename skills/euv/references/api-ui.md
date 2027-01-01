# `euv-ui` public API

Source: `ui/src/` at `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0` (overrides, `Custom(...)` enums, `contain_scroll`, `AiDynamicOp::HttpFetch`, `UiI18nStrings` `Cow<'static, str>`, and `pub(crate) CodeLang` synced to `0.79.0`; detailed symbol catalog originally captured at `20c2fc9169a8c323ad95b8e59e37413ae94c8b3f` / `0.73.27`).
Curated public API, not an exhaustive rustdoc dump. Names/signatures were
checked in source; examples are **not compiled** as standalone crates.

`euv-ui` is a separate crate, not re-exported by `euv`. Add it with
`cargo add euv-ui` and import `euv_ui::*`. Its direct dependencies are `euv`,
`flate2`, `lombok-macros`, `resvg`, `serde`, and `serde_json`. The manifest
declares **no features**: there is no `default` feature block and no `theme-*`
feature set. All 17 schemes are runtime-resolved through `ThemeTokens`.

The private source modules `brand`, `chrome_policy`, `component`, `hook`,
`overlay_stack`, `router`, and `theme` are glob-re-exported at the crate root;
the root also re-exports `euv::TextSelectMode`.

## Component module map

`component` has **31 child source modules**: 30 are publicly re-exported and
`html_preview` is crate-private:

- `ai_dev`, `ai_dynamic`, `button`, `card`, `chart`, `data_display`, `data_kit`,
  `display`, `doc_kit`, `error_boundary`, `form`, `form_extra`, `forms_kit`,
  `fullscreen_btn`, `html_preview` (private), `layout`, `layout_kit`,
  `markdown`, `media`, `mermaid`, `nav_extra`, `navigation`, `overlay`,
  `overlay_extra`, `scene_studio`, `shadcn_complete`, `shadcn_extra`,
  `streaming_md`, `surface`, `viewport3d`, and `vscode_explorer`.

Component descriptors implement `Component` and mount through
`Component::mount(self)`. Most derive `Props` for named attributes such as
`EuvButton { label: ..., tokens: ... }`; positional PascalCase component calls
are rejected. `EuvRouterOutlet` also uses the `#[component]` implementation.

Minimal shape (not compiled):

```rust
use euv::{Component, ThemeMode};
use euv_ui::{DesignScheme, EuvButton, ThemeTokens};

let tokens = ThemeTokens::resolve(DesignScheme::Shadcn, ThemeMode::Light);
let node = Component::mount(EuvButton::new("Save".into(), tokens).outline());
```

Inside `view!`, use named attributes:

```rust
view! {
    EuvButton {
        label: "Save".to_string()
        tokens: tokens
        outline()
    }
}
```

## Core components

- `EuvButton::{new,on_click,variant,size,secondary,outline,ghost,destructive,
  link,small,large,icon,disabled,disabled_signal,loading,loading_signal,fill,resolved_style,resolved_style_with_tokens,
  state_colors,apply_state_paint}`; variants are `EuvButtonVariant` and sizes
  are `EuvButtonSize`.
- Display/data: `EuvCard`, `EuvHeader`, `EuvStatCard`, `EuvTag`, `EuvAvatar`,
  `EuvIcon`, `EuvKbd`, `EuvTypography`, `EuvEmpty`, `EuvSkeleton`,
  `EuvSpinner`, `EuvTimeline`, `EuvList`, `EuvTree`, `EuvBadge`, `EuvAlert`,
  `EuvProgress`, `EuvVirtualList`, `EuvTable`. `EuvTable` exposes its container,
  header row, and data rows as `List`/`ListItem` accessibility nodes and remaps
  its subtree when the ambient theme changes.
- Virtual lists: `EuvVirtualList::with_item_heights(Vec<f32>)` enables
  variable-height rows through `FenwickHeightTree`; `.style(Style)` and
  `.parts(EuvPartStyles)` complete `178/178` widget style/part overrides across
  `euv-ui`, and `.contain_scroll(bool)` blocks boundary overscroll chaining
  (`Interact::StopScroll(Toggle::On)`). `mount_with_handle` returns
  `EuvVirtualListHandle`. `FenwickHeightTree::{uniform,from_heights,set_height,offset_of,total_height,lower_bound,visible_range}`
  provides `O(log N)` height updates and range queries.
  `EuvVirtualListHandle::{root,row_node,patch_row,update_row}` targets
  materialized rows without rebuilding siblings.
- Forms: `EuvInput`, `EuvInputSize`, `EuvField`, `EuvSwitch`, `EuvCheckbox`, `EuvSegmented`,
  `EuvLabel`, `EuvForm`, `EuvTextarea`, `EuvNumberInput`, `EuvRadioGroup`,
  `EuvSlider`, `EuvSelect`, `EuvRating`, `EuvColorPicker`, `EuvTimePicker`,
  `EuvTagInput`. `EuvInput`, `EuvTextarea`, `EuvSearchBar`, `EuvAutocomplete`,
  `EuvMentionInput`, and `EuvInputGroup` share the canonical inline right-side
  trailing slot builders `.trailing(NodeId)`, `.trailing_action(NodeId)`, and
  `.trailing_actions(Vec<NodeId>)` (with matching `#[new(skip)]` +
  `#[prop(custom)]` `view!` props); see [UI Standards](ui-standards.md).
  `EuvInput::password(true)` adds the built-in Show/Hide password control
  without exposing the value in accessibility snapshots. `EuvInput`,
  `EuvTextarea`, `EuvAutocomplete`, `EuvSearchBar`, `EuvMentionInput`, and
  `EuvChatComposer` attach the native right-click Cut/Copy/Paste/Select All
  menu; paste is sanitized for the input mode and Web clipboard reads fall back
  to the process-local cache.
- Layout: `EuvAppShell`, `EuvDivider`, `EuvPage`, `EuvActionRow`,
  `EuvStatGrid`, `EuvPageContainer`, `EuvPanel`, `EuvSpace`, `EuvGrid`,
  `EuvScrollArea` (supports `.contain_scroll(bool)` for opt-in boundary
  overscroll containment), `EuvSplitter`, `EuvNavbar`, `EuvFooter`,
  `EuvButtonGroup`, `EuvToggle`. `EuvAppShell::breadcrumb_trail` binds
  `Signal<Vec<(String, String)>>`, `on_breadcrumb_click` receives the selected
  route, and `show_mobile_menu_button(false)` suppresses the built-in
  hamburger when `mobile_header_actions` supplies the drawer toggle.
- Media: `EuvImage`, `EuvSvgView`, `EuvGifPlayer`, `EuvLivePhoto`,
  `EuvVideoPlayer`, `EuvAudioPlayer`, `EuvPdfViewer`, `EuvHtmlView`.
- Navigation/overlays/isolation: `EuvSidebarNav`, `EuvTabs`, `EuvNavItem`,
  `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvAccordion`, `EuvToc`,
  `EuvModal`, `EuvToast`, `EuvDrawer`, `EuvSheet`, `EuvPopover`,
  `EuvTooltip`, `EuvDropdown`, `EuvNotification`, `EuvLoading`, and
  `EuvErrorBoundary::{new,content,fallback,max_retries,history_limit,reset_key,on_error,render,mount}`.
- `shadcn_complete` and `shadcn_extra` include chart, combobox, data table,
  date picker, command, calendar, carousel, menubar, trace, attachment,
  bubble, marker, questionnaire, and context-menu descriptors. Prefer the
  module map/source for the full list. `EuvCommand` resolves selected,
  hovered, and pressed states through live `OptionItem` interaction colors and
  remaps its framed root when the ambient theme changes.

## VS Code Explorer helpers

`vscode_explorer` is glob-re-exported at the crate root. Public models are
`VscodeExplorerPalette`, `VscodeIconManifestTier`, `VscodeIconTheme`,
`VscodeRasterIcon`, `EuvVscodeExplorerRow`, `VscodeGitStatus`,
`VscodeRasterIconKey`, and `VscodeRasterIconMap`.

Entry points include `VscodeExplorerPalette::{eva_defaults,from_vscode_theme_json,with_surface_bg,color_for_git_status}`,
`VscodeIconTheme::{with_builtin_languages,from_manifest_json,load_language_contributions_from_dir,resolve_folder_icon_path,resolve_file_icon_path}`,
`active_vscode_icon_theme`, `active_vscode_explorer_palette`,
`parse_vscode_git_porcelain`, `rasterize_vscode_svg_icon`, and
`mount_vscode_explorer_rows`. `load_language_contributions_from_dir` is
non-`wasm32`; SVG rasterization returns `None` on `wasm32`.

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
  `compute_chart_min_content_size`. Chart cards clip rounded corners and
  fullscreen content; public telemetry helpers include
  `euv_chart_data_view_build_count`, `euv_chart_lazy_materialize_count`, and
  `euv_chart_paint_build_count`.
- `EuvMarkdown`, `EuvCodeBlock`, `EuvCodeBlockAction`, `CodeBlockActionCallback`,
  `parse_markdown_blocks`, `parse_markdown_inlines`,
  `parse_markdown_echart_option`, `markdown_heading_slug`,
  `resolve_markdown_asset_url`, `tokenize_code_line`, `format_latex_math`,
  `EuvMarkdownBlock`, `EuvMarkdownInline`, `CodeThemePalette`, `CodeSpan`,
  `EuvCodeBlockSizeMode`. `EuvMarkdownImage::apply_loaded_image_result` applies
  an asynchronous decode result to a mounted image container, replacing the
  placeholder on success or collapsing it on failure.
- `EuvCodeBlock::default_preview(bool)` starts Markdown/HTML blocks in Preview;
  `.allow_preview(false)` suppresses the toggle. The underlying prop is
  `preview_disabled`; `default_preview` is the matching prop. New toolbar
  controls are `show_collapse_button(bool)` (default `false`),
  `show_fullscreen_button(bool)` (sets the `Option<bool>` prop; omitted/`None`
  defaults to visible),
  `header_actions(Vec<EuvCodeBlockAction>)`, and `header_action(...)`. Construct
  actions with `EuvCodeBlockAction::{icon,text,icon_text}`. Markdown and
  Streaming Markdown forward `code_blocks_collapsed_by_default` to both
  `collapsed_by_default` and `show_collapse_button`; direct `EuvCodeBlock`
  callers must enable the toggle explicitly. `EuvMarkdown`
  exposes `code_preview_disabled` and `.allow_code_preview(bool)` for nested
  fenced blocks. Explicit `EuvCodeLanguage::{Markdown,Html}` enable preview;
  `Auto` also enables preview when its filename resolves through
  `EuvCodeLanguage::from_filename` to Markdown
  (`.md`/`.mdx`/`.markdown`) or HTML (`.htm`/`.html`). Other languages or
  unrecognized/missing filenames do not show Preview/Code buttons.
- `EuvMermaid`, `parse_mermaid_diagram`, `measure_mermaid_diagram`,
  `draw_mermaid_diagram`, `MermaidDiagram`, `MermaidFlowchart`,
  `MermaidSequence`, `MermaidClassDiagram`, `MermaidErDiagram`,
  `MermaidPieChart`, `MermaidGanttChart`, `MermaidTimeline`, `MermaidMindmap`,
  `MermaidXyChart`, and `MermaidGitGraph`. `MermaidDiagram::State` reuses
  `MermaidFlowchart` for `stateDiagram`/`stateDiagram-v2`.

### HTML preview

There is no public standalone `HtmlPreview` component or exported
`HtmlPreviewDocument` type. `ui/src/component/html_preview/` is private, has no
feature gate, and its renderer is reached through `EuvCodeBlock` with explicit
`EuvCodeLanguage::Html` or `Auto` plus an HTML filename (`.htm`/`.html`). The
preview renders a bounded HTML5 subset directly
into the native scene graph: headings, paragraphs, lists, tables, links, code,
basic inline formatting, and a limited set of CSS declarations/selectors.
Scripts, comments, `head`, `style`, and `noscript` content are not rendered;
supported CSS rules extracted from `<style>` elements are applied, but the
stylesheet text itself is not rendered. Buttons, inputs, and images become
preview badges/placeholders rather than a browser DOM. Parser limits are depth
64, 4096 scene nodes, and 256 style rules.

```rust
let preview: NodeId = view! {
    EuvCodeBlock {
        code: "<h1>Native preview</h1><p>No WebView.</p>".to_string()
        language: EuvCodeLanguage::Html
        default_preview: true
        tokens: tokens
    }
};
```

Run the eight `ui/tests/html_preview/` cases and the separate code-preview toggle test before changing the preview policy. Public controls are the `default_preview` prop,
`EuvCodeBlock::allow_preview(false)`, and the parent Markdown
`allow_code_preview(false)` builder backed by `code_preview_disabled`; nested
Markdown previews suppress their own code preview to prevent recursion. See
[Rich Content](rich-content.md#3-markdown-code-and-mermaid).
Source evidence: `ui/src/component/mod.rs`,
`ui/src/component/html_preview/{const,fn}.rs`, and
`ui/src/component/markdown/{const,fn,impl,struct}.rs`.

- Documentation: `EuvDocToc`, `EuvDocTocItem`, `EuvDocPager`,
  `EuvDocPagerLink`, `EuvDocSectionNav`, `EuvDocSectionGroup`,
  `EuvDocMetaBar`.

## Kit entry points

Lombok `New` generates field-based constructors; `Props` generates
`ComponentProps::init_props()` plus fluent named-prop setters, not a field-based
`new(...)` constructor. Consult the corresponding `struct.rs` for exact
arguments or use the named setters.

- AI dev: `EuvChatMessage`, `EuvChatThread`, `EuvChatComposer`,
  `ChatMessageData`, `ChatToolCall`, `ChatAttachment`, `ChatRole`,
  `ChatToolStatus`, `ChatActionCallback`, `ChatFeedbackCallback`,
  `ChatFeedbackKind`, `ChatMessageIdCallback`, `ChatSendCallback`,
  `EuvDiffViewer`, `EuvJsonTree`, `EuvLogViewer`, `EuvRichTextToolbar`;
  helpers include `compute_composer_height`, `compute_word_diff`,
  `compute_line_diff`, `flatten_json_tree`, `filter_log_entries`, and
  `apply_markdown_format`. `EuvChatMessage::full_width_bubble(true)`
  stretches message cards to container width; the composer keeps Send visible
  during streaming when a non-empty draft exists. Feedback callbacks receive
  `(message_id, ChatFeedbackKind)`; token usage is rendered in the hover action
  bar for user and assistant messages.
- AI dynamic UI: `EuvAiDynamicUi`, `AiDynamicSpec`, `AiDynamicNode`,
  `AiDynamicOp`, `AiDynamicSource`, `AiDynamicStateMap`, `AiDynamicEvalScope`,
  `AiDynamicHostEvent`, `AiDynamicParseError`, `AiDynamicHostCallback`,
  `parse_ai_dynamic_spec`, `parse_streaming_ai_dynamic_spec`,
  `ai_dynamic_ui_prompt_contract`, `ai_dynamic_ui_json_schema`,
  `eval_ai_dynamic_expr`, `eval_ai_dynamic_bool`,
  `interpolate_ai_dynamic_template`, and `execute_ai_dynamic_ops`.
  Supporting public models are `AiDynamicTone`, `AiDynamicButtonVariant`,
  `AiDynamicTextStyle`, `AiDynamicChartKind`, `AiDynamicAlign`,
  `AiDynamicTabPane`, `AiDynamicKeyValue`, `AiDynamicChartDatum`,
  `AiDynamicFileNode`, and `AiDynamicToastState`; the module also exports its
  `AI_DYNAMIC_*` schema, budget, default, and prompt constants.
  `AiDynamicOp::HttpFetch` (and `AiDynamicHostEvent::HttpFetch`, sandbox-gated
  by `allow_host_actions`) executes async HTTP(S) requests through
  `HttpFetchClient` into `state[target_key]` / `error_key` / `loading_key`.
  Lazy `Tabs` and `Collapsible` partitions enforce `AI_DYNAMIC_MAX_NODES = 512`
  per partition and `AI_DYNAMIC_MAX_TOTAL_PARTITIONED_NODES = 4096` total.
  `AiDynamicHostCallback` consumes `AiDynamicHostEvent` by value.
  `EuvAiDynamicUi::new(source, tokens)` mounts static, signal-backed, or
  raw JSON specifications with isolated reactive state. Progressive
  partial-JSON auto-closing and the live streaming badge for
  `AiDynamicSource::JsonSignal` require the explicit `.streaming_mode(true)`
  builder flag (or `streaming_mode: true` in `view!`); the default is `false`.
  In `0.78.8`, `Custom(...)` variants also cover 13 additional visual/style
  enums (`LogLevel`, `AiDynamicTone`, `AiDynamicButtonVariant`,
  `AiDynamicTextStyle`, `AiDynamicChartKind`, `EuvChartSymbol`,
  `ChartToolboxIcon`, `EuvDateRangePreset`, `MermaidNodeShape`,
  `MermaidEdgeStyle`, `EuvRaytracePreset`, `EuvChartKind`, `VscodeGitStatus`),
  and internal tokenizer `CodeLang` is narrowed to `pub(crate)`.
  In `0.79.0`, `UiI18nStrings` stores all 52 chrome string fields as
  `Cow<'static, str>` with `const fn default_english()` for zero-allocation
  default and borrowed locale tables, and `EuvPartStyles` uses a 64-bit
  presence bitmask for O(1) part lookup.
  Source: `ui/src/component/ai_dynamic/{mod,struct,enum,type,fn}.rs`.
- Data kit: `EuvKanbanBoard`, `EuvKanbanColumn`, `EuvKanbanCard`,
  `EuvDataGrid`, `EuvDataGridColumn`, `EuvDataGridSort`, `EuvDescriptions`,
  `EuvResult`, `EuvEmptyState`, `EuvTour`, `EuvNotificationCenter`,
  `EuvPropertyInspector`. `EuvDataGrid` exposes `filter`,
  `sorts`, `selected_rows`, `page`, `hidden_columns`, `page_size`,
  `selectable`, and `searchable` setters.
- Forms kit: `EuvAutocomplete`, `EuvSearchBar`, `EuvMentionInput`,
  `EuvDateRangePicker`, `EuvRangeSlider`, `EuvFileUpload`, `EuvMultiSelect`,
  `EuvRichSelect`, `EuvCascader`, `EuvTransfer`, `EuvFormValidator`,
  `EuvFormField`; validator methods include `validate_field`, `validate_all`,
  `error_signal`, `state_signal`, `clear_errors`, and `is_valid`.
- Layout kit: `EuvToolbar`, `EuvActionBar`, `EuvAnchorNav`, `EuvAffix`,
  `EuvBackToTop`, `EuvWatermark`, `EuvStack`, `EuvResponsiveGrid`, `EuvMasonry`,
  `EuvSplitPane`, `EuvPageScaffold`, `EuvSection`, `EuvSettingRow`,
  `EuvGameViewportFrame`. `EuvStack::{vertical,horizontal}` takes tokens;
  responsive grids expose compact/medium/expanded column setters plus `resolve_balanced_columns(item_count, max_cols)` and `partition_balanced_rows(item_count, max_cols)`. Rendering prefers even columns, borrows a cell to avoid a singleton final row where possible, and stretches remaining partial final rows.
- Scene studio: `EuvSceneStudio`, `EuvFluidViewport`, `EuvRaytraceViewport`,
  `EuvFluidSolverKind`, `EuvRaytracePreset`, `build_raytrace_preset_scene`,
  `compute_fluid_target_dims`, and `compute_raytrace_target_dims`.
- Streaming Markdown: `EuvStreamingMarkdown`, `StreamingMarkdownParser`,
  `StreamingMdBlock`, `StreamingMdInline`, `CitationSource`,
  `StreamingFootnote`, `heal_streaming_markdown`, `parse_latex_math`,
  `measure_math_node`, `layout_math_boxes`, `paint_math_node`, and
  `EuvMathCanvas`. The widget supports `citations`, `max_height`, and
  `thinking_elapsed_ms`.
- Fullscreen: `EuvFullscreenButton::{enter,exit,toggle}`,
  `EuvFullscreenButtonMode`, `draw_fullscreen_icon`,
  `resolve_fullscreen_button_surface`, and
  `resolve_fullscreen_corner_insets`. Toolbar helpers are
  `resolve_toolbar_header_surface`, `resolve_toolbar_action_surface`,
  `toolbar_action_button_style`, `mount_toolbar_icon_button`, and
  `mount_toolbar_label_button`; copy feedback uses
  `schedule_copy_feedback_reset` with `COPY_FEEDBACK_RESET_MS = 1_800`.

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

## Hooks, fullscreen, routing, overlays and themes

- Runtime hooks: `use_theme`, `use_i18n`, `use_breakpoint`,
  `use_viewport_size`, `use_router`, `use_gesture`, `use_gesture_events`,
  `use_window`. `use_router` returns the core `Router`, not `EuvRouter`.
- I18n/gesture models: `I18nCatalog::{new,insert,translate}` and
  `GestureRecognizer::{default,begin,update,end}`; `GestureKind` variants are
  `Tap`, `SwipeLeft`, `SwipeRight`, `SwipeUp`, `SwipeDown`, and `Drag`.
- Theme/fullscreen context: `UiThemeState`, `provide_theme`,
  `clear_provided_theme`, `active_theme_state`, `use_live_tokens`,
  `live_tokens_untracked`, `remap_theme_color`, `mark_theme_owned`,
  `remap_subtree_theme_in_place`, `remap_subtree_theme_excluding`,
  `use_fullscreen_active`, `is_fullscreen_active`, `enter_fullscreen`,
  `exit_fullscreen`, `reset_fullscreen_state`, and
  `request_shell_chrome_reveal`. `provide_theme` automatically binds the
  touch-selection toolbar to the provider memo, including providers installed
  before mounting; `clear_provided_theme` detaches that effect, and
  `live_tokens_untracked` re-establishes the binding when needed.
- `EuvRouter::{new,prewarm_page_resources,retained_layer,
  retained_layer_reuse_count,retained_layer_prewarm_count,
  with_default_retention,route,route_with_retention,route_component,
  with_dynamic_hub,push,replace,back,forward,handle_system_back,
  resolve_with_policy,resolve,outlet}`. Route models are `EuvRouteDef`,
  `EuvRouteMatch`, `EuvRouteBuilderFn`, `EuvResolvedRoute`, and
  `EuvRouteLifecycleEntry`, plus `EuvRouterOutlet` and `EuvLink`.
- `EuvRouterOutlet` supports `with_theme`, `with_double_back_exit`,
  `with_exit_prompt`, `with_route_order`, and `with_page_padding`.
- `EuvOverlayStack::{active_count_signal,push,remove,dismiss_top,dismiss_all,
  dismiss_fullscreen,has_fullscreen,active_count,active_labels,clear,
  bind_signal}` manages the app-owned portal layer. Dropdowns, popovers,
  hover cards, context menus, navigation menus, and tooltips use floating
  portals with viewport/safe-area clamping and live theme remapping.
- `DesignScheme::all() -> [Self; 17]`; 17 schemes × Light/Dark produce 34
  token sets in `THEME_TOKENS_LUT: OnceLock<[ThemeTokens; 34]>`.
  `ThemeTokens::resolve(scheme, mode)`, `ThemeTokens::key()`,
  `ThemeKey::resolve()`, and `card_style()` are the main entry points;
  `ThemeTokens::resolve_static` is crate-private.
- Chrome policy: `EuvChromeLayoutPolicy::{resolve,resolve_for_platform}`,
  `ResolvedChromeLayout`, `ChromePosture`, `NavDockOrientation`,
  `NavDockPlacement`, `ShellViewportMetrics`, `NavDockPresentation`, and
  `FullscreenSafeLayout`. `resolve_for_platform` keeps Web top chrome flush
  when no physical top inset exists while preserving side cutout clearance.

See [Theme](theme.md) for the scheme/token contract and [Pitfalls](pitfalls.md)
for known source/help inconsistencies.

## Reactive controls and responsive layout

- `EuvButton::loading(bool)` defaults to false. `disabled_signal` and `loading_signal` take a `Signal<bool>` each and override the corresponding static flag. Either state suppresses activation. Bind a pending request using `button.loading_signal(pending)`.
- `EuvHeader` and `EuvStatCard` accept `.style(value)` for `Into<Option<Style>>`. `game_viewport_frame_style(tokens, height_px)` returns the inline viewport frame `Style`.
- `EuvResponsiveGrid::resolve_balanced_columns(5, 4)` returns 3. `partition_balanced_rows(5, 4)` gives `[[0, 1, 2], [3, 4]]`. The column count is at least one; empty input returns no rows.
- Tree selection uses `EuvTreeNode::with_id(...)` / `node_id()` and falls back to the label when no id is set; `EuvTree::default_expanded(false)` starts branches collapsed. `EuvIconName` includes `ChevronDown`, `ChevronUp`, and `ChevronRight`.
- Configure code selection with `EuvDiffViewer::{text_select,selectable}` or `EuvMarkdown::{code_text_select,code_selectable}`. Diff lines default to `TextSelectMode::None`; Markdown code defaults to `SelectAndCopy`. `StreamingMdInline` supports `Underline`, `Highlight`, `Kbd`, `Sup` and `Sub` with string payloads. Handle `StreamingMdBlockKind::Html { source }` and `Details { summary, body, is_open }` in block renderers.
- `ThemeTokens::touch_selection_toolbar_theme()` yields a `TouchSelectionToolbarTheme`; `sync_touch_selection_theme(&scene)` installs it for a `SceneHandle`.
- `EuvScrollArea`, `EuvFooter`, `EuvToggle`, `EuvAppShell` scroll observers, input context menus, and retained widget event handlers store `WeakSceneHandle` (`SceneHandle::downgrade()`) rather than strong `SceneHandle` or `Context` clones so dropping a `SceneHandle` or `App` breaks `Rc` cycles cleanly.
