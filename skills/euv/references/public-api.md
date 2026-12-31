# euv-ui 0.73.13 public API index

> Baseline: `euv` `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.
> Examples are illustrative and were not compiled as standalone crates. Focused regression commands are listed in [verification.md](verification.md).
> Root export evidence: `ui/src/lib.rs`, `ui/src/component/mod.rs`, and each module's `mod.rs` / `pub use`. Generated getter/setter/builder methods come from `Getter`, `Data`, `New`, and `Props` derives and are additional to the top-level names below.

## 1. Crate and import boundary

```rust
use euv::*;       // core types, runtime, and procedural macros
use euv_ui::*;    // components, themes, hooks, router, chrome policy, overlays, brand
```

- Root `euv` (`src/lib.rs`) exports `euv_binding::*`, `euv_core::*`, `euv_macros::*`, and `euv_reactive::*`; on wasm32 it also exports `console_error_panic_hook`, `js_sys`, `wasm_bindgen`, `wasm_bindgen_futures`, and `web_sys`. It never exports `euv-ui`.
- Root `euv-ui` glob-re-exports items from its private source modules `brand`, `chrome_policy`, `component`, `hook`, `overlay_stack`, `router`, and `theme`, plus `euv::TextSelectMode`. Those source module names are not public namespace paths; consume the re-exported items from the `euv_ui` root.
- Core types such as `ThemeMode`, `Signal`, `Style`, `NodeId`, `Context`, `SceneTree`, `SafeAreaInsets`, `Breakpoint`, and `PageRetention` are imported from `euv`, not `euv-ui`.
- `euv-ui` has no `theme-*` Cargo features (only `default = []` and `guest-wasm = ["euv/guest-wasm"]` at `0.78.8`). All 17 schemes are runtime `DesignScheme` variants.

Minimal theme/component shape:

```rust
let tokens: ThemeTokens = ThemeTokens::resolve(DesignScheme::Shadcn, ThemeMode::Light);
let palette: ThemePalette = tokens.get_palette();
let geometry: ThemeGeometry = tokens.get_geometry();
let button: NodeId = view! {
    EuvButton {
        label: "Continue".to_string()
        tokens: tokens
        on_click: on_continue
    }
};
```

## 2. Thirty component modules

`ui/src/component/mod.rs` declares 30 modules: 29 public component modules and the crate-private `html_preview` module. Module names are source lookup paths, not public namespaces. The component tree contains 174 public `Props` structs; the router adds `EuvLink`, for 175 public `Props` derives in `ui/src/**`.

| Module | Public entry points / models |
|---|---|
| `ai_dev` | `EuvChatMessage`, `EuvChatThread`, `EuvChatComposer`, `ChatMessageData`, `ChatToolCall`, `ChatAttachment`, `ChatRole`, `ChatToolStatus`, `ChatActionCallback`, `ChatFeedbackCallback`, `ChatFeedbackKind`, `ChatMessageIdCallback`, `ChatSendCallback`, `EuvDiffViewer`, `DiffLine`, `DiffHunk`, `DiffSummary`, `EuvJsonTree`, `EuvLogViewer`, `EuvRichTextToolbar`, `LogEntry`, `LogLevel`, `JsonFlatRow`, `compute_composer_height`, diff/log/JSON helpers |
| `ai_dynamic` | `EuvAiDynamicUi`, `AiDynamicSpec`, `AiDynamicNode`, `AiDynamicOp`, `AiDynamicSource`, `AiDynamicStateMap`, `AiDynamicEvalScope`, `AiDynamicHostEvent`, `AiDynamicParseError`, `AiDynamicHostCallback`, `parse_ai_dynamic_spec`, `parse_streaming_ai_dynamic_spec`, `ai_dynamic_ui_prompt_contract`, `ai_dynamic_ui_json_schema`, `eval_ai_dynamic_expr`, `eval_ai_dynamic_bool`, `interpolate_ai_dynamic_template`, `execute_ai_dynamic_ops` |
| `button` | `EuvButton`, `EuvButtonVariant`, `EuvButtonSize` |
| `card` | `EuvCard`, `EuvHeader`, `EuvStatCard` |
| `chart` | `EuvEChart`, `EuvChartOption`, `EuvChartSeries`, `EuvChartSeriesData`, `EuvChartState`, `EuvChartRenderResult`, Cartesian/polar/radar/single-axis/calendar/geo models, series payloads, hit/legend/slider results, rendering/formatting helpers, `euv_chart_data_view_build_count`, `euv_chart_lazy_materialize_count`, `euv_chart_paint_build_count` |
| `data_display` | `EuvTag`, `EuvAvatar`, `EuvIcon`, `EuvIconName`, `EuvKbd`, `EuvTypography`, `EuvTypographyVariant`, `EuvEmpty`, `EuvSkeleton`, `EuvSpinner`, `EuvTimelineItem`, `EuvTimeline`, `EuvList`, `EuvTreeNode`, `EuvTree` |
| `data_kit` | `EuvDataGrid`, `EuvDataGridColumn`, `EuvDataGridSort`, `EuvDataGridSortDir`, `EuvKanbanBoard`, `EuvKanbanColumn`, `EuvKanbanCard`, `EuvKanbanPriority`, `EuvDescriptions`, `EuvDescriptionItem`, `EuvResult`, `EuvResultStatus`, `EuvEmptyState`, `EuvTour`, `EuvTourStep`, `EuvNotificationCenter`, `EuvNotificationEntry`, `EuvPropertyInspector`, `EuvPropertyGroup`, `EuvPropertyField` |
| `display` | `EuvBadge`, `EuvAlert`, `EuvProgress`, `EuvTone`, `EuvVirtualList`, `EuvVirtualListHandle`, `FenwickHeightTree`, `EuvTable` |
| `doc_kit` | `EuvDocTocItem`, `EuvDocToc`, `EuvDocPagerLink`, `EuvDocPager`, `EuvDocSectionGroup`, `EuvDocSectionNav`, `EuvDocMetaBar` |
| `form` | `EuvInput`, `EuvInputSize`, `EuvField`, `EuvSwitch`, `EuvCheckbox`, `EuvSegmented`, public switch/checkbox size constants |
| `form_extra` | `EuvLabel`, `EuvForm`, `EuvTextarea`, `EuvNumberInput`, `EuvRadioGroup`, `EuvSlider`, `EuvSelect`, `EuvRating`, `EuvColorPicker`, `EuvTimePicker`, `EuvTagInput` |
| `forms_kit` | `EuvAutocomplete`, `EuvSearchBar`, `EuvMentionInput`, `EuvMentionCandidate`, `EuvDateRangePicker`, `EuvDateRange`, `EuvCalendarDate`, `EuvDateRangePreset`, `EuvRangeSlider`, `EuvFileUpload`, `EuvUploadFileItem`, `EuvUploadStatus`, `EuvMultiSelect`, `EuvRichSelect`, `EuvRichSelectOption`, `EuvCascader`, `EuvCascaderOption`, `EuvTransfer`, `EuvTransferItem`, `EuvFormValidator`, `EuvFormField`, `EuvValidationRule`, `EuvValidationPredicate`, `EuvValidationState` |
| `fullscreen_btn` | `EuvFullscreenButton`, `EuvFullscreenButtonMode`, fullscreen icon/surface/style/corner helpers, toolbar surface/style/mount helpers, `schedule_copy_feedback_reset`, `COPY_FEEDBACK_RESET_MS` |
| `layout` | `EuvAppShell`, `EuvShellLayoutMode`, `EuvDivider`, `EuvPage`, `EuvActionRow`, `EuvStatGrid`, shell/layout/docs width constants, FPS-bucket helpers |
| `layout_kit` | `EuvPageScaffold`, `EuvSection`, `EuvSettingRow`, `EuvGameViewportFrame`, `EuvStack`, `EuvResponsiveGrid`, `EuvMasonry`, `EuvSplitPane`, `EuvSplitOrientation`, `EuvToolbar`, `EuvActionBar`, `EuvBackToTop`, `EuvAnchorNav`, `EuvAnchorItem`, `EuvAnchorSelectCallback`, `EuvAffix`, `EuvWatermark` |
| `markdown` | `EuvMarkdown`, `EuvCodeBlock`, `EuvCodeBlockAction`, `CodeBlockActionCallback`, `EuvCodeLanguage`, `CodeThemePalette`, `CodeTokenKind`, `CodeSpan`, `EuvCodeBlockSizeMode`, block components `EuvMarkdownHeading`, `EuvMarkdownParagraph`, `EuvMarkdownQuote`, `EuvMarkdownList`, `EuvMarkdownListItem`, `EuvMarkdownTable`, `EuvMarkdownDefList`, `EuvMarkdownDefItem`, `EuvMarkdownFootnotes`, `EuvMarkdownFootnote`, `EuvMarkdownDivider`, `EuvMarkdownImage`, `EuvMarkdownDetails`, `EuvMarkdownMath`, `EuvMarkdownInlineCode`, AST/block/inline models, parser/tokenizer/asset/math helpers (`CodeLang` is `pub(crate)` as of `0.78.8`) |
| `media` | `EuvImage`, `EuvSvgView`, `EuvGifPlayer`, `EuvLivePhoto`, `EuvVideoPlayer`, `EuvAudioPlayer`, `EuvPdfViewer`, `EuvHtmlView`, `HtmlLinkCallback`, SVG paint/dimension helpers |
| `mermaid` | `EuvMermaid`, `MermaidDiagram` and 11 payload families (`Flowchart`, `Sequence`, `State` via `MermaidFlowchart`, `Class`, `Er`, `Pie`, `Gantt`, `Timeline`, `Mindmap`, `XyChart`, `GitGraph`), parser/measure/draw/scale helpers |
| `nav_extra` | `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvAccordionItem`, `EuvAccordion`, `EuvToc` |
| `navigation` | `EuvNavItem`, `EuvSidebarNav`, `EuvTabs`, `EuvBottomNav` |
| `overlay` | `EuvModal`, `EuvToast` |
| `overlay_extra` | `EuvDrawer`, `EuvSheet`, `EuvPopover`, `EuvTooltip`, `EuvDropdown`, `EuvNotification`, `EuvLoading`, `EuvWebViewSheet`, `EuvExternalLink`, `EuvExternalOpenCallback` |
| `scene_studio` | `EuvSceneStudio`, `EuvFluidViewport`, `EuvFluidSolverKind`, `EuvRaytraceViewport`, `EuvRaytracePreset`, target-dimension/preset/scene/HUD helpers |
| `shadcn_complete` | `EuvChart`, `EuvChartPoint`, `EuvChartKind`, `EuvCombobox`, `EuvDataTable`, `EuvDatePicker`, `EuvInputGroup`, `EuvItem`, `EuvNativeSelect`, `EuvNavigationMenu`, `EuvResizable`, `EuvSeparator`, `EuvSonner`, `EuvDirection`, `EuvTextDirection`, `EuvTraceSpan`, `EuvTrace`, `EuvAttachment`, `EuvBubble`, `EuvMarker`, `EuvQuestionnaire`, `EuvContextMenu` |
| `shadcn_extra` | `EuvAlertDialog`, `EuvCollapsible`, `EuvToggleGroup`, `EuvInputOtp`, `EuvCommand`, `EuvHoverCard`, `EuvCalendar`, `EuvAspectRatio`, `EuvMenubar`, `EuvCarousel` |
| `streaming_md` | `EuvStreamingMarkdown`, `StreamingMarkdownParser`, `StreamingMdBlock`, `StreamingMdInline`, `StreamingMdListItem`, `StreamingMdBlockKind`, `StreamingParseDelta`, `CitationSource`, `StreamingFootnote`, `HealedMarkdownTail`, math parser/layout/paint types and helpers, `EuvMathCanvas` |
| `surface` | `EuvPageContainer`, `EuvPanel`, `EuvSpace`, `EuvGrid`, `EuvScrollArea`, `EuvSplitter`, `EuvNavbar`, `EuvFooter`, `EuvButtonGroup`, `EuvToggle` |
| `viewport3d` | `EuvViewport3D`, camera/node/material/scene/live-link/animation/frame models, painter/key/node/material/live-link callbacks, projection/grid/readout/world-render helpers |
| `vscode_explorer` | `EuvVscodeExplorerRow`, `VscodeIconTheme`, `VscodeExplorerPalette`, `VscodeGitStatus`, `mount_vscode_explorer_rows`, `rasterize_vscode_svg_icon` (returns `None` on `wasm32`) |

`html_preview` is intentionally absent from the public table: its module and
`HtmlPreviewDocument` type are crate-private. HTML preview is exposed through
`EuvCodeBlock` (`EuvCodeLanguage::Html`, `default_preview`, `.allow_preview`).
`EuvAiDynamicUi` is the public JSON-driven UI entry point. The same module also
exports `AiDynamicTone`, `AiDynamicButtonVariant`, `AiDynamicTextStyle`,
`AiDynamicChartKind`, `AiDynamicAlign`, `AiDynamicTabPane`,
`AiDynamicKeyValue`, `AiDynamicChartDatum`, `AiDynamicFileNode`,
`AiDynamicToastState`, and `AiDynamicEvalScope`, plus the `AI_DYNAMIC_*`
schema/budget/default/prompt constants. `AiDynamicHostCallback` consumes
`AiDynamicHostEvent` by value; `eval_ai_dynamic_expr` and
`eval_ai_dynamic_bool` take `&AiDynamicStateMap` and `&AiDynamicEvalScope`.

`EuvCodeBlock` adds `show_collapse_button`, `show_fullscreen_button`, `header_actions`, and `header_action`; construct actions with `EuvCodeBlockAction::{icon,text,icon_text}`. The collapse toggle is hidden by default, while Markdown/Streaming Markdown enable it when their collapsed-by-default option is set. `EuvTreeNode::{with_id,node_id}` supplies stable selection keys and `EuvTree::default_expanded(false)` starts branches collapsed. `EuvChatMessage::full_width_bubble(true)` stretches message cards to container width. `EuvAppShell::{breadcrumb_trail,on_breadcrumb_click,show_mobile_menu_button}` supports clickable desktop breadcrumbs and custom mobile drawer controls. `EuvInput::trailing(NodeId)` adds an inline action slot and `password(true)` enables the built-in Show/Hide control. `EuvMarkdownImage::apply_loaded_image_result` commits asynchronous image decode results. Chart telemetry helpers are `euv_chart_data_view_build_count`, `euv_chart_lazy_materialize_count`, and `euv_chart_paint_build_count`.

`EuvVirtualList::with_item_heights(Vec<f32>) -> Self` installs variable-height indexing and sets `total_items` from the supplied heights; `.style(Style)`, `.parts(EuvPartStyles)`, and `.contain_scroll(bool)` configure overrides (`178/178` widget coverage) and opt-in overscroll containment (shared with `EuvScrollArea::contain_scroll`). `FenwickHeightTree` provides `uniform`, `from_heights`, `set_height`, `offset_of`, `total_height`, `lower_bound`, and `visible_range`; mount the list with `mount_with` or `mount_with_handle`.

## 3. Theme exports

Types: `DesignScheme`, `ThemeKey`, `ThemeTokens`, `ThemePalette`, `ThemeGeometry`, `SurfaceRole`, `SurfaceColors`, `InteractionRole`.

Public constants include `SPACE_XS` through `SPACE_2XL`, `RADIUS_PILL`, `CONTROL_INSET`, `NAV_SIDEBAR_WIDTH`, `CONTENT_MAX_WIDTH`, `MOBILE_HEADER_HEIGHT`, all nine `Z_INDEX_*` layers, `CONTRAST_MIN_TEXT`, `CONTRAST_MIN_MUTED`, `THEME_CANONICAL_GEOMETRY_METRICS`, motion durations/easings, theme/icon/dropdown/segmented transition constants, all `SCHEME_NAME_*` identifiers, and public `THEME_TOKENS_LUT`.

Public functions: `concentric_radius`, `relative_luminance`, `contrast_ratio`, `blend_over`, `use_reduced_motion`, `is_reduced_motion`, `set_reduced_motion`, `motion_duration`, `theme_surface_transition`, `theme_icon_transition`, `segmented_pill_transition`, `theme_dropdown_enter_transition`, `start_theme_surface_transition`, `start_theme_icon_transition`, `start_theme_dropdown_enter_transition`, and `cancel_theme_transition`.

`ThemeMode` itself is an `euv` core type. `THEME_PALETTE_LUT` is `pub(crate)` and must not be named by consumers.

## 4. Hooks and fullscreen context

Public hook types: `UiThemeState`, `I18nCatalog`, `GestureRecognizer`, `GestureKind`, `TAP_MAX_DISPLACEMENT_PX`, `TAP_MAX_PATH_LENGTH_PX`, `SWIPE_MIN_DISTANCE_PX`.

`I18nCatalog::{new,insert,translate}` manages reactive locale lookup; generated accessors expose `get_locale`, `get_fallback_locale`, `get_tables`, and `get_mut_tables`. `GestureRecognizer::{default,begin,update,end}` classifies `GestureKind::{Tap,SwipeLeft,SwipeRight,SwipeUp,SwipeDown,Drag}` and exposes generated state getters.

Public hook functions:

- Theme: `use_theme`, `provide_theme`, `clear_provided_theme`, `active_theme_state`, `use_live_tokens`, `live_tokens_untracked`, `mark_theme_owned`, `remap_subtree_theme_in_place`, `remap_subtree_theme_excluding`, `remap_theme_color`.
- Runtime: `use_breakpoint`, `use_viewport_size`, `use_router`, `use_gesture`, `use_gesture_events`, `use_window`, `use_i18n`.
- Fullscreen/chrome: `use_fullscreen_active`, `bind_fullscreen_context`, `is_fullscreen_active`, `is_fullscreen_portal_visible`, `enter_fullscreen_for_portal`, `enter_fullscreen`, `exit_fullscreen`, `sync_external_fullscreen_exit`, `reset_fullscreen_state`, `request_shell_chrome_reveal`, `use_shell_chrome_reveal_epoch`.

`use_router` returns the core `Router`; the richer retained-page API is `EuvRouter` below.

## 5. Router exports

Public types: `EuvRouter`, `EuvRouterOutlet`, `EuvRouteMatch`, `EuvRouteDef`, `EuvRouteBuilderFn`, `EuvResolvedRoute`, `EuvRouteLifecycleEntry`, `EuvLink`, and `DOUBLE_BACK_EXIT_PROMPT`.

`EuvRouter` methods: `new`, `prewarm_page_resources`, `retained_layer`, `retained_layer_reuse_count`, `retained_layer_prewarm_count`, `with_default_retention`, `route`, `route_with_retention`, `route_component`, `with_dynamic_hub`, `push`, `replace`, `back`, `forward`, `handle_system_back`, `resolve_with_policy`, `resolve`, and `outlet`.

`EuvRouterOutlet` methods: `with_theme`, `with_double_back_exit`, `with_exit_prompt`, `with_route_order`, and `with_page_padding`.

```rust
let router: EuvRouter = EuvRouter::new("/").route("/", "Home", |_: &EuvRouteMatch| {
    view! { text { "Home" } }
});
let outlet: NodeId = router
    .outlet(|_: &EuvRouteMatch| view! { text { "Fallback" } })
    .with_theme(UiThemeState::new(DesignScheme::Shadcn, ThemeMode::Light))
    .with_page_padding(Signal::new(Edges::all(SPACE_MD)))
    .with_route_order(vec!["/".to_string()])
    .with_double_back_exit(true)
    .mount();
```

## 6. Overlay stack exports

Types: `EuvOverlayStack`, `OverlayStackEntry`.

Methods: `active_count_signal`, `push`, `remove`, `dismiss_top`, `dismiss_all`, `dismiss_fullscreen`, `has_fullscreen`, `active_count`, `active_labels`, `clear`, and `bind_signal`.

## 7. Chrome policy exports

Types: `ShellViewportMetrics`, `NavDockPresentation`, `ResolvedChromeLayout`, `FullscreenSafeLayout`, `EuvChromeLayoutPolicy`, `NavDockOrientation`, `NavDockPlacement`, `ChromePosture`.

Functions: `compute_side_rail_vertical_bounds`, `compute_side_rail_signal_clearance`, `resolve_nav_dock_presentation(viewport: Size, safe_area: SafeAreaInsets)`, and `resolve_fullscreen_safe_layout(viewport: Size, safe_area: SafeAreaInsets)`; `EuvChromeLayoutPolicy::{resolve,resolve_for_platform}` accepts `&ShellViewportMetrics`, with the latter also taking `PlatformKind` for Web-specific top-inset behavior.

Public constants: `CHROME_SIDE_SAFE_RAIL_MIN_WIDTH`, `CHROME_SIDE_SAFE_RAIL_ASYMMETRY_MIN`, `CHROME_SIDE_SAFE_RAIL_MIN_HEIGHT`, `CHROME_SIDE_RAIL_SIGNAL_CLEARANCE_PORTRAIT`, `CHROME_SIDE_RAIL_CAMERA_CLEARANCE`, `CHROME_SIDE_RAIL_EDGE_INSET`, `CHROME_SIDE_RAIL_BOTTOM_CORNER_GAP`, `CHROME_TOP_SAFE_HEADER_MIN_HEIGHT`, `CHROME_TOP_SAFE_HEADER_MIN_WIDTH`, `CHROME_TOP_SAFE_RIGHT_AVOIDANCE`, `CHROME_TOP_SAFE_LEFT_CORNER_PAD`, `CHROME_LANDSCAPE_CORNER_H_PAD`, `CHROME_SPLIT_CORNER_H_PAD`, `CHROME_SPLIT_CORNER_MIN_H_PAD`, `CHROME_LANDSCAPE_CORNER_TOP_PAD`, `CHROME_LANDSCAPE_DRAWER_TOP_PAD`, `CHROME_WATCH_VIEWPORT_MAX`, `CHROME_WATCH_DOCK_HEIGHT`, `CHROME_FULLSCREEN_CORNER_V_MIN`, and `CHROME_FULLSCREEN_CORNER_H_MIN`.

## 8. Brand exports

`EUV_BRAND_LOGO_URL`, `EUV_BRAND_LOGO_SIZE`, `EUV_BRAND_LOGO_DATA_URI`, `euv_brand_logo_image_ref`, `euv_brand_logo_image`, `euv_brand_logo_image_for_scale`, and `draw_euv_brand_logo`.

## 9. Procedural macros

`euv` exports 13 macro entry points:

| Macro | Form / purpose |
|---|---|
| `view!` | `view! { EuvButton { ... } }`; named component props only; no inline style blocks |
| `style!` | keyless public `StyleApply` values (`Flex::Direction(FlexDirection::Row)`, `Width::Size(...)`, `Space::Padding(...)`, `Paint::Background(...)`, `Text::Size(Length::Number(...))`), one per line, no semicolons |
| `var!` | typed `const` declarations |
| `watch!` | reactive effects from signals or global state |
| `computed!` | memoized derived signals |
| `state!` | local state or typed global state |
| `emit!` / `on!` | typed custom-event dispatch/subscription |
| `#[euv]` | cross-platform application entry point |
| `#[event]` | typed custom event struct |
| `#[store]` | typed app-wide global state store |
| `#[component]` | struct attribute generating `Lifecycle` (unless `lifecycle` is set) + `Component` |
| `#[derive(Props)]` | named-prop component construction and fluent setters |

## 10. Showcase route registry

`showcase/src/pages/mod.rs` declares 27 page modules when `shell` is included and shared `common` is excluded (28 module declarations total); `showcase/src/pages/shell/const.rs` registers 26 routes in `SHOWCASE_ROUTES`.

| Path | Mount function |
|---|---|
| `/` | `mount_overview_page` |
| `/themes` | `mount_themes_page` |
| `/settings` | `mount_settings_page` |
| `/forms` | `mount_forms_page` |
| `/controls` | `mount_controls_page` |
| `/data` | `mount_data_page` |
| `/display` | `mount_display_page` |
| `/overlays` | `mount_overlays_page` |
| `/lab` | `mount_lab_page` |
| `/kit-gallery` | `mount_kit_gallery_page` |
| `/markdown` | `mount_markdown_page` |
| `/ai-studio` | `mount_ai_studio_page` |
| `/mermaid` | `mount_mermaid_page` |
| `/charts` | `mount_charts_page` |
| `/media` | `mount_media_page` |
| `/reactive` | `mount_reactive_page` |
| `/render` | `mount_render_page` |
| `/window` | `mount_window_page` |
| `/system` | `mount_system_page` |
| `/dynamic` | `mount_dynamic_page` |
| `/automation` | `mount_automation_page` |
| `/game` | `mount_game_page` |
| `/game3d` | `mount_game3d_page` |
| `/blender` | `mount_blender_studio_page` |
| `/water` | `mount_water_page` |
| `/stress` | `mount_stress_page` |

`ROUTE_DYNAMIC_PANEL` and `ROUTE_PROMO_LIVE` are additional dynamic routes, not entries in the static 26-route array. The fullscreen parity suite covers 8 routes: `/game`, `/game3d`, `/water`, `/charts`, `/mermaid`, `/markdown`, `/data`, and `/blender`.

## 11. Validation status

Names, module counts, route counts, macro entry points, and signatures above were checked against the pinned source. Examples are illustrative and were not compiled as standalone crates. Run the commands in [verification.md](verification.md); source inspection alone does not prove rendering, GPU, WebView, IME, or device behavior.
