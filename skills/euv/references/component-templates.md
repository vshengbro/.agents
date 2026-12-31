# euv-ui 0.73.13 component and route templates

> Baseline: euv-ui **0.73.13** / `f8131536bac6eff5b69c0d9d7957711681d58506`.

All examples use the current Rust component API. Flat modules keep props in `ui/src/component/<module>/struct.rs`; newer kits use nested paths such as `ui/src/component/layout_kit/scaffold/struct.rs` and `ui/src/component/forms_kit/selectors/struct.rs`. Behavior lives in sibling `impl.rs` or `fn.rs`. Component roots mount into the ambient `Context` and return `NodeId`. Import core types/macros from `euv` and components/tokens/hooks from `euv-ui`; see [public-api.md](public-api.md). Examples are illustrative and were not compiled as standalone crates. Focused regression commands are listed in [verification.md](verification.md). The showcase registration recipe is source-checked.

## 1. Macro and composition rules

- Bind styles before `view!`; inline style blocks are compile errors.
- `style!` is keyless and strongly typed: one rule per line, no semicolons.
- **Explicit `FlexDirection` contract**: `mount_row` / `mount_column` enforce direction for the initial style. `bind_style` later replaces the entire `Style`, so reactive styles applied to `row` / `column` must include `Flex::Direction(FlexDirection::Row)` / `Flex::Direction(FlexDirection::Column)`; pre-bound reusable styles should state their intended direction explicitly.
- **Live token reads in reactive builders**: Inside `bind_children` closures, read `live_tokens_untracked(tokens)` rather than capturing mount-time `ThemeTokens` snapshots so dynamic content updates immediately on theme/mode switches.
- Bind multi-statement handlers, painters, and reactive closures before `view!`.
- Custom components use named props: `EuvButton { label: ... tokens: theme_tokens on_click: handler }`.
- Child components and pre-mounted nodes can be placed directly in a parent `view!`; `NodeId` values can also be appended with context/scene APIs.

```rust
let on_save = move |_: &Event| {
    validate();
    save();
};
let save_button: NodeId = view! {
    EuvButton {
        label: "Save".to_string()
        tokens: theme_tokens
        on_click: on_save
    }
};
```

## 2. Buttons

`EuvButton` props: `label: String`, `tokens: ThemeTokens`, optional `variant`, `size`, `disabled`, `fill`, `style: Option<Style>`, and `on_click`.

- Variants: `Primary` (default), `Secondary`, `Destructive`, `Outline`, `Ghost`, `Link`.
- Sizes: `Small`, `Default` (default), `Large`, `Icon`.
- Heights: 30, 36, 44, 36 px respectively.
- Fluent helpers: `primary` is the default; `secondary()`, `destructive()`, `outline()`, `ghost()`, `link()`, `small()`, `large()`, `icon()`, `disabled(bool)`, `fill(bool)`.
- **Horizontal fill & action-row discipline**: `EuvButton::fill(true)` sets equal-flex row sizing plus `min_width` / `min_height`; it does not set `Width::Size(Length::Percent(100.0))` in a column. For a full-width column button, set `Width::Size(Length::Percent(100.0))` or rely on `Flex::AlignItems(AlignItems::Stretch)`. Wrap multi-button groups inside `EuvActionRow` (wrapping row; equal flex only for children without explicit width) and allow at most ONE `Primary` button per action group.
- **Strict hover invariance**: Hovering or pressing any button variant mutates ONLY its background surface tint via `ThemePalette::interaction_colors(...)` — text content, foreground color, font weight, and border remain bit-exact invariant.

```rust
let button: NodeId = view! {
    EuvButton {
        label: "Continue".to_string()
        tokens: theme_tokens
        outline()
        small()
        on_click: on_continue
    }
};
```

Only the six variants and four sizes listed above exist in this baseline.

Evidence: `ui/src/component/button/struct.rs`, `ui/src/component/button/enum.rs`, `ui/src/component/button/impl.rs`.

### `EuvFullscreenButton`

Use the canonical icon-only control instead of recreating chart/diagram/game fullscreen buttons:

- Builders: `EuvFullscreenButton::enter(tokens)`, `exit(tokens)`, and `toggle(fullscreen_sig, tokens)`.
- Modifiers: `fullscreen_sig(...)`, `reactive_mode(bool)`, `hide_when_fullscreen(...)`, `a11y_label(...)`, `a11y_hint(...)`, `on_click(...)`, and generated `style(...)`; call `.mount()` for a `NodeId`.
- `EuvFullscreenButtonMode::{Enter, Exit}` selects the vector icon. `FULLSCREEN_BTN_ICON_SIZE` is `16.0`; the button itself uses `control_sm` (`30.0`) and `radius_sm`.
- Public helpers exported by `ui/src/component/fullscreen_btn/` include `draw_fullscreen_expand_icon`, `draw_fullscreen_collapse_icon`, `draw_fullscreen_icon`, `resolve_fullscreen_button_surface`, `fullscreen_button_default_label`, `fullscreen_button_base_style`, and `resolve_fullscreen_corner_insets`. Toolbar parity helpers are also public: `resolve_toolbar_header_surface`, `resolve_toolbar_action_surface`, `resolve_toolbar_success_icon_color`, `toolbar_action_badge_style`, `toolbar_action_button_style`, `mount_toolbar_icon_button`, `mount_toolbar_icon_button_in_tree`, `mount_toolbar_label_button`, `sync_toolbar_header_theme`, `animate_fullscreen_portal_enter`, and `animate_fullscreen_portal_exit`. Copy feedback uses `schedule_copy_feedback_reset(ctx, timer_slot, on_reset)` with `COPY_FEEDBACK_RESET_MS = 1800`; callers cancel the stored timer on unmount. Both Enter and Exit modes resolve `InteractionRole::OutlineSurface` and preserve foreground/border on hover and press.

```rust
let open: Signal<bool> = Signal::new(false);
let enter: NodeId = EuvFullscreenButton::enter(tokens)
    .fullscreen_sig(open)
    .hide_when_fullscreen(open)
    .mount();
let exit: NodeId = EuvFullscreenButton::exit(tokens)
    .fullscreen_sig(open)
    .mount();
```

Evidence: `ui/src/component/fullscreen_btn/struct.rs`, `ui/src/component/fullscreen_btn/enum.rs`, `ui/src/component/fullscreen_btn/const.rs`, `ui/src/component/fullscreen_btn/fn.rs`, `ui/src/component/fullscreen_btn/impl.rs`, `ui/src/component/markdown/impl.rs`, `docs/src/viewer/fn.rs`, `docs/src/generator/const.rs`.

## 3. Cards, headers, and pages

### `EuvCard`

Props: `title: String`, `subtitle`, `tokens`, `children: Vec<NodeId>`, `style: Option<Style>`. Fluent helpers: `subtitle(...)`, `child(node)`. Empty title/subtitle values do not create empty header nodes. `EuvCard` defaults to `Layout::Overflow(Overflow::Hidden)`; wrapped `text` nodes inside cards/rows MUST set `Width::Size(Length::Percent(100.0))` (or `Width::Min(Length::Number(0.0))` + `Flex::Shrink(FlexFactor::Number(1.0))`) so copy never overflows card bounds.

```rust
let card: NodeId = view! {
    EuvCard {
        title: "Account".to_string()
        subtitle: "Profile and security".to_string()
        tokens: theme_tokens
        style: Some(card_style)
        column {
            style: form_column_style
            { field_node }
        }
    }
};
```

### `EuvHeader` and heading/TOC accent bars

Props: `title`, `subtitle`, `tokens`. It renders a level-1 heading with the page title treatment. Left accent bars beside wrapping `EuvHeader` and Markdown `H1` titles use stretched row/cross-axis alignment so multi-line headings stay covered. `EuvDocToc` and the Docs right TOC instead use centered rows with `Height::Min(30.0)` and a fixed 14 px centered accent bar; do not apply the stretched-heading rule to those TOC rows.

### `EuvPage`

Props: `title`, `subtitle`, `tokens`, optional `style`, and `sections: Vec<NodeId>`. Fluent helpers: `section(node)` and `style(...)`. It composes `EuvHeader` with a 16 px vertical section gap and centers content on PC screens at `SHELL_CONTENT_MAX_WIDTH = 1240.0`.

```rust
let page: NodeId = view! {
    EuvPage {
        title: "Settings".to_string()
        subtitle: "Appearance and runtime".to_string()
        tokens: theme_tokens
        { section_node }
    }
};
```

### `EuvActionRow` and `EuvStatGrid`

- `EuvActionRow` accepts pre-mounted children, wraps when narrow, and gives auto-sized controls equal flex basis (`Flex::Basis(Length::Number(0.0))`, `Flex::Grow(FlexFactor::Number(1.0))`). Fluent helper: `child(node)`.
- `EuvStatGrid` accepts pre-mounted `EuvStatCard` nodes and reacts to `Breakpoint`: 1 column Compact, up to 2 Medium, up to 3 Expanded. Fluent helper: `card(node)`.

Evidence: `ui/src/component/card/struct.rs`, `ui/src/component/card/impl.rs`, `ui/src/component/layout/struct.rs`, `ui/src/component/layout/impl.rs`.

### Canonical page, data, and studio kits

- `EuvPageScaffold::new(title, tokens)` renders the canonical stretched-heading page treatment with optional `eyebrow`, `badge`, header actions, `max_width` (default `CONTENT_MAX_WIDTH = 960.0`), `gap`, and `children`; `.child(node).mount()` returns `NodeId`.
- `EuvSection::new(title, tokens)` adds subtitle, trailing actions, optional collapse state, and children; `EuvSettingRow::new(title, control, tokens)` pairs setting metadata with a mounted control.
- `EuvDataGrid::new(columns, rows, tokens)` supports typed `EuvDataGridColumn` / `EuvDataGridSort`, search, multi-sort, selection, pagination, and column visibility. Use it instead of `EuvTable` when those interactions are required.
- `EuvSceneStudio::new(title, viewport, tokens)` composes `EuvPageScaffold`, `EuvToolbar`, optional `EuvGameViewportFrame`, `EuvPropertyInspector`, and `EuvDescriptions`; it is a composition shell, not itself the PBR renderer.
- `EuvStreamingMarkdown` takes `content: Signal<String>`, `is_streaming: Signal<bool>`, and `tokens`, with optional `citations`, `thinking_elapsed_ms`, `max_height`, `code_blocks_collapsed_by_default`, `style`, and link/citation/copy callbacks.
- `EuvMarkdown` forwards optional `code_blocks_collapsed_by_default` to fenced blocks; `EuvCodeBlock` accepts typed `EuvCodeLanguage` (e.g. `EuvCodeLanguage::Rust`, `Markdown`, `Html`), exposes `collapsed_by_default`, and supports native `Preview` / `Code` toggling for explicit `Markdown`/`Html` and for `Auto` when the supplied filename resolves through `EuvCodeLanguage::from_filename` to Markdown (`.md`/`.mdx`/`.markdown`) or HTML (`.htm`/`.html`). Use `default_preview: true` to start in Preview, `.allow_preview(false)` or `preview_disabled: true` to suppress the toggle, and `code_preview_disabled` on nested Markdown containers. `show_collapse_button(true)` is required for a direct collapsed block; Markdown/Streaming Markdown set it automatically. Add toolbar actions with `.header_actions(vec![EuvCodeBlockAction::icon(...)])`, `.header_action(EuvCodeBlockAction::text(...))`, or `icon_text(...)`; `.show_fullscreen_button(false)` hides the built-in fullscreen action.
- `EuvChatThread` takes `messages: Signal<Vec<ChatMessageData>>` and `tokens`, with optional `max_height`, `auto_height`, `code_blocks_collapsed_by_default`, empty-state text, `style`, and callbacks. `auto_height(true)` removes the internal vertical scroll container. `ChatMessageData` and `EuvChatMessage` expose `token_usage: String`; `EuvChatMessage` also exposes `code_blocks_collapsed_by_default` and `full_width_bubble(bool)`. `EuvChatComposer` exposes optional `status_text: Option<Signal<String>>` telemetry and keeps Send available during streaming when a draft exists. `on_feedback` receives `(message_id, ChatFeedbackKind)`; token usage appears in the hover action bar for user and assistant messages.

Evidence: `ui/src/component/layout_kit/scaffold/struct.rs`, `ui/src/component/data_kit/datagrid/struct.rs`, `ui/src/component/scene_studio/sandbox/struct.rs`, `ui/src/component/streaming_md/widget/struct.rs`, `ui/src/component/streaming_md/widget/impl.rs`, `ui/src/component/markdown/struct.rs`, `ui/src/component/markdown/impl.rs`, `ui/src/component/ai_dev/chat/struct.rs`, `ui/src/component/ai_dev/chat/impl.rs`.

## 4. Forms

### Input and field

`EuvInput` props:

- `value: Signal<String>`
- `placeholder: String`
- `password`, `disabled`, `borderless`
- `size: EuvInputSize`, optional `style: Option<Style>`
- `trailing: Option<NodeId>` (`EuvInput::trailing(node)` builder)
- `tokens: ThemeTokens`

Its prop surface is limited to the fields listed above; keep validation metadata and callbacks in the owning form logic. Editing updates the bound signal through the framework change event. Single-line `TextOverflow::Clip` inputs preserve natural glyph advances without horizontal compression, maintain focused placeholder clearance, and pan horizontally to keep the caret visible; `EuvTextarea` and `EuvSearchBar` enforce matching horizontal padding and live theme token sync. Text inputs attach the native right-click Cut/Copy/Paste/Select All menu; Web paste uses asynchronous clipboard read with cache fallback and sanitizes newlines/control characters for the target input mode. `password(true)` adds an inline Show/Hide control, keeps plaintext out of accessibility snapshots, and clears a placeholder-valued initial secret. The trailing slot is non-shrinking, centered vertically, and stops event propagation so action clicks do not edit the input.

`EuvField` props: `label`, `error: String`, `error_signal: Option<Signal<Option<String>>>`, `control: NodeId`, `tokens`. Prefer `error_signal` for dynamic validation so error captions show, update, and clear reactively without remounting the field:

```rust
let name_signal: Signal<String> = Signal::new(String::new());
let name_error_signal: Signal<Option<String>> = Signal::new(None);
let input: NodeId = view! {
    EuvInput {
        value: name_signal
        placeholder: "Name".to_string()
        tokens: theme_tokens
    }
};
let field: NodeId = view! {
    EuvField {
        label: "Name".to_string()
        error_signal: name_error_signal
        control: input
        tokens: theme_tokens
    }
};
```

Source-checked builder shape for the trailing slot (not compiled as a standalone crate):

```rust
let go: NodeId = EuvButton::new("Go".to_string(), theme_tokens)
    .size(EuvButtonSize::Small)
    .on_click(on_go)
    .mount();
let endpoint: NodeId = EuvInput::new(endpoint_signal, "Endpoint URL".to_string(), theme_tokens)
    .trailing(go)
    .mount();
```

### Other verified form components

Every interactive form control should provide bg-only hover feedback (`interaction_colors` / `hover_paint`) and explicit `A11yRole` / `a11y_label`; audit existing controls rather than assuming compliance (for example, the current `EuvSelect` and `EuvCombobox` trigger rows lack explicit a11y props). `EuvSelect`, `EuvCombobox`, and `EuvDatePicker` keep their popup at the trigger column width; `EuvNativeSelect` is an inline selector, not a popup menu.

| Component | Required / notable props |
|---|---|
| `EuvSwitch` | `checked: Signal<bool>`, `label`, `tokens` |
| `EuvCheckbox` | `checked: Signal<bool>`, `label`, `tokens` |
| `EuvSegmented` | `options: Vec<String>`, `selected: Signal<usize>`, `tokens` |
| `EuvLabel` | `text`, `required`, `tokens` |
| `EuvForm` | `fields: Vec<NodeId>`, `tokens` |
| `EuvTextarea` | `value: Signal<String>`, `placeholder`, `tokens`, optional `style` |
| `EuvNumberInput` | `value: Signal<i64>`, `tokens`, optional `min`/`max`; `step: i64` defaults to `1` when `<= 0` |
| `EuvRadioGroup` | `options`, `selected: Signal<usize>`, `tokens` |
| `EuvSlider` | `value: Signal<f32>`, `min`, `max`, `tokens` |
| `EuvSelect` | `options`, `selected: Signal<usize>`, `open: Signal<bool>`, `tokens` |
| `EuvRating` | `value: Signal<usize>`, `max_stars`, `tokens` |
| `EuvColorPicker` | `value: Signal<Color>`, `tokens`, optional `presets` |
| `EuvTimePicker` | `value: Signal<(u8, u8)>`, `tokens` |
| `EuvTagInput` | `tags: Signal<Vec<String>>`, `tokens`, optional `placeholder` |
| `EuvInputGroup` | `value: Signal<String>`, `tokens`, optional `prefix`/`placeholder`/`suffix` |
| `EuvCombobox` | `options`, `selected: Signal<usize>`, `open: Signal<bool>`, `tokens`, optional `query`/`placeholder` |
| `EuvNativeSelect` | `options`, `selected: Signal<usize>`, `tokens` |
| `EuvDatePicker` | `month_label`, `selected_day: Signal<u32>`, `open: Signal<bool>`, `tokens` |

Evidence: `ui/src/component/form/struct.rs`, `ui/src/component/form_extra/struct.rs`, `ui/src/component/shadcn_complete/struct.rs`, `showcase/src/pages/forms/fn.rs`.

`forms_kit` adds `EuvAutocomplete`, `EuvSearchBar`, `EuvMentionInput`, `EuvMentionCandidate`, `EuvDateRangePicker`, `EuvDateRange`, `EuvCalendarDate`, `EuvRangeSlider`, `EuvFileUpload`, `EuvUploadFileItem`, `EuvMultiSelect`, `EuvRichSelect`, `EuvRichSelectOption`, `EuvCascader`, `EuvCascaderOption`, `EuvTransfer`, `EuvTransferItem`, and the validator types `EuvFormValidator`, `EuvFormField`, `EuvValidationRule`, `EuvValidationPredicate`, and `EuvValidationState`. Use `EuvFormField` for validation metadata.

```rust
let validator: EuvFormValidator = EuvFormValidator::new();
let email: Signal<String> = Signal::new(String::new());
let error: Signal<Option<String>> = validator.register_field(
    "email",
    email,
    vec![EuvValidationRule::Required, EuvValidationRule::Email],
);
let state: Option<Signal<EuvValidationState>> = validator.state_signal("email");
let input: NodeId = view! {
    EuvInput {
        value: email
        placeholder: "name@example.com".to_string()
        tokens: theme_tokens
    }
};
let field: NodeId = view! {
    EuvFormField {
        label: "Email".to_string()
        required: true
        error: Some(error)
        validation_state: state
        tokens: theme_tokens
        { input }
    }
};
let _: bool = validator.validate_all();
```

## 5. Display, data, and 3D viewport components

| Component | Required / notable props |
|---|---|
| `EuvBadge` | `label`, `tone: EuvTone`, `tokens` |
| `EuvTag` | `label`, `tone: EuvTone`, `tokens` |
| `EuvAlert` | `title`, `description`, `tone`, `tokens`, optional `style` |
| `EuvProgress` | `value: f32` in `[0,1]`, `tokens`, optional `style` |
| `EuvAvatar` | `initials`, `size`, `tokens` |
| `EuvIcon` | `symbol`, `size`, optional `style`, optional `icon: EuvIconName` |
| `EuvKbd` | `key`, `tokens` |
| `EuvTypography` | `text`, `variant: EuvTypographyVariant`, `tokens` |
| `EuvEmpty` | `title`, `description`, `tokens` |
| `EuvSkeleton` | `tokens`, optional `style` |
| `EuvSpinner` | `size`, `tokens` |
| `EuvTimeline` | `items: Vec<EuvTimelineItem>`, `tokens` (inline dot aligned via explicit `Flex::Direction(FlexDirection::Row)` `timeline_row_style`) |
| `EuvList` | `items: Vec<String>`, `tokens` |
| `EuvTree` | `roots: Vec<EuvTreeNode>`, `tokens`, optional `selected`; `EuvTreeNode::{with_id,node_id}` for stable selection keys and `default_expanded(false)` for initially collapsed branches |
| `EuvTable` | `headers`, `rows`, `tokens`, optional `style`; `List`/`ListItem` a11y for container/header/data rows and live-theme subtree remapping |
| `EuvVirtualList` | `EuvVirtualList::new(total_items, item_height, scroll_y, tokens)`; optional `viewport_height`, `overscan`, `.style(Style)`, `.parts(EuvPartStyles)`, `.contain_scroll(bool)`; `.with_item_heights(Vec<f32>)`; `.mount_with(row_builder)` / `.mount_with_handle(row_builder)` |
| `EuvViewport3D` | Required: `title`, `camera: Signal<EuvViewport3DCameraState>`, `fullscreen: Signal<bool>`, `tokens`; notable optional: `mode`, `debug_view`, `world`, `quality`, `painter`, Studio inspector signals/callbacks |

- `EuvTone` variants are `Neutral`, `Primary`, `Success`, `Warning`, and `Destructive`.
- **Inline pill sizing & DataGrid/SplitPane contracts**: Compact inline pills (`EuvBadge`, `EuvTag`, `EuvKbd`, `EuvMarker`, `EuvExternalLink`, `EuvButton(Link)`, and Markdown inline pills) set `Width::Size(Length::FitContent)` with default `Flex::AlignSelf(AlignSelf::Auto)`, so they hug their text inside `Flex::AlignItems(AlignItems::Stretch)` columns while vertically centering alongside sibling controls inside `Flex::AlignItems(AlignItems::Center)` rows (DataGrid toolbars, Kanban headers, NotificationCenter unread headers). `EuvDataGrid` Clear and `EuvNotificationCenter` Mark all read use bordered `Outline` buttons; DataGrid row checkboxes render centered vector `EuvIconName::Check` glyphs. Horizontal `EuvSplitPane` adapts naturally to content height unless an explicit `Style` height override is given.
- `EuvViewport3D::new(tokens)` supplies Game-mode defaults; the minimal `view!` surface is `title`, `camera`, `fullscreen`, and `tokens`. With `world` supplied, `render_viewport3d_world_frame` builds `DirectGpuScenePass::PbrScene` and falls back to `Renderer3D` on headless/software backends. `World3D` owns shared copy-on-write mesh/BVH state; use its nine `get_*` / `get_mut_*` / `set_*` accessors rather than adding revision-cache props to the viewport (see `rich-content.md` §6). `Game` mode renders an unobstructed viewport with a single fullscreen toggle button; `Studio` mode adds a collapsible Scene/Animation/Materials/Camera/Live-Link inspector rail.

Evidence: `ui/src/component/display/struct.rs`, `ui/src/component/display/enum.rs`, `ui/src/component/data_display/struct.rs`, `ui/src/component/data_display/impl.rs`, `ui/src/component/viewport3d/enum.rs`, `ui/src/component/viewport3d/struct.rs`, `ui/src/component/viewport3d/impl.rs`, `ui/src/component/viewport3d/fn.rs`, `core/src/game/engine3d/world/struct.rs`, `core/src/game/engine3d/world/impl.rs`.

## 6. Navigation, shell, and site components

| Component | Required / notable props |
|---|---|
| `EuvNavItem` | `path`, `label`, optional `section` |
| `EuvSidebarNav` | `items: Vec<EuvNavItem>`, `active_route: Signal<String>`, `tokens` |
| `EuvBottomNav` | `items`, `active_route`, `tokens` |
| `EuvTabs` | `labels`, `active: Signal<usize>`, `tokens` |
| `EuvNavbar` | `brand`, `actions: Vec<NodeId>`, `tokens` |
| `EuvBreadcrumb` | `segments`, `tokens`, optional `active` |
| `EuvPagination` | `current: Signal<usize>`, `total_pages`, `tokens` |
| `EuvSteps` | `labels`, `active: Signal<usize>`, `tokens` |
| `EuvAccordion` | `items: Vec<EuvAccordionItem>`, `open_index: Signal<Option<usize>>`, `tokens` |
| `EuvToc` | `headings`, `active: Signal<usize>`, `tokens` |
| `EuvDocToc` | `items: Vec<EuvDocTocItem>`, `active_slug`, `tokens`, optional `title`/`on_select` |
| `EuvDocPager` | `prev`/`next: Option<EuvDocPagerLink>`, `active_route`, `tokens` |
| `EuvDocSectionNav` | `groups: Vec<EuvDocSectionGroup>`, `active_route`, `tokens` |
| `EuvPageContainer` | `children`, `tokens`, optional `style` |
| `EuvPanel` | `title`, `children`, `tokens` |
| `EuvGrid` | `children`, optional `style` |
| `EuvScrollArea` | `children`, `tokens`, optional `style`, `parts`, `contain_scroll` |
| `EuvSplitter` | `ratio_percent`, `primary`, `secondary`, `tokens` |
| `EuvButtonGroup` | `children`, `tokens`, optional `wrap_fill` |

`EuvAppShell` required props are `brand`, `sidebar: NodeId`, `main_content: NodeId`, and `tokens`. Important optional signals/nodes include `route_signal`, `top_bar_actions`, `mobile_header_actions`, `bottom_nav`, `breadcrumb`, `breadcrumb_trail`, `on_breadcrumb_click`, `theme`, `page_padding`, `drawer_open`, `layout_mode`, `swipe_routes`, `swipe_routes_enabled`, and chrome auto-hide controls. Use `show_mobile_menu_button(false)` when `mobile_header_actions` already supplies the drawer toggle.

Evidence: `ui/src/component/navigation/struct.rs`, `ui/src/component/nav_extra/struct.rs`, `ui/src/component/doc_kit/struct.rs`, `ui/src/component/surface/struct.rs`, `ui/src/component/layout/struct.rs`.

## 7. Overlays and WebView hyperlinks

| Component | Props |
|---|---|
| `EuvModal` | `open: Signal<bool>`, `title`, `body: NodeId`, `tokens` |
| `EuvDrawer` | `open`, `title`, `body`, `tokens` |
| `EuvSheet` | `open`, `title`, `body`, `tokens` |
| `EuvWebViewSheet` | `open: Signal<bool>`, `url: Signal<String>`, `title`, `tokens` |
| `EuvExternalLink` | `label`, `url`, `tokens`, optional `on_open` |
| `EuvPopover` | `open`, `trigger: NodeId`, `content: NodeId`, `tokens` |
| `EuvHoverCard` | `trigger_label`, `title`, `tokens`, optional controlled `open` / `description` |
| `EuvTooltip` | `text`, `trigger`, `tokens`, optional `always_visible` |
| `EuvDropdown` | `label`, `items`, `tokens`, optional controlled `open` and `last_selected` |
| `EuvToast` | `visible: Signal<bool>`, `message`, `tone`, `tokens` |
| `EuvNotification` | `visible`, `title`, `message`, `tone`, `tokens` |
| `EuvLoading` | `active: Signal<bool>`, `label`, `tokens` |
| `EuvAlertDialog` | `open`, `title`, `confirmed: Signal<bool>`, `tokens`, optional copy |
| `EuvCommand` | `items`, `selected: Signal<Option<usize>>`, `tokens`, optional `query`/`placeholder`/`frameless`; selected/hover/pressed `OptionItem` colors and live-theme root remapping |

Overlay invariants:

- Mount the overlay body once; `EuvModal`, `EuvDrawer`, `EuvSheet`, and `EuvWebViewSheet` keep subtrees mounted and toggle `Display` / `PointerEvents` internally with symmetric open/close transitions.
- **`EuvWebViewSheet` compact single-row header**: Render the address pill and three action icon buttons vertically centered on one row with no repeated `HTTPS` / `HTTP` / `WEB` protocol badge. The core `App` frame loop forwards the active sheet bounds and opacity to `sync_webview_sheet_frame(bounds, opacity)`; native bridge opening is deferred until the slide-up settles so Frame-0 native dispatches remain `0`.
- Register interactive overlays that own an open signal (popovers, hover cards, select/combobox/datepicker menus, dropdowns, context menus, navigation menus, sheets, modals, and fullscreen portals) on `EuvOverlayStack`, using each component's actual layer: `Z_INDEX_FLOATING` for select/combobox/datepicker/hover-card, `Z_INDEX_DRAWER - 10` for popover/dropdown/context-menu, `Z_INDEX_DRAWER` for drawer/sheet/WebView sheet, `Z_INDEX_MODAL` for modal/alert/loading, and `Z_INDEX_FULLSCREEN` for fullscreen. Floating popups clamp to viewport/safe-area bounds, remap live theme colors, and close on Escape/Back or outside click. `EuvTooltip` uses a non-blocking `Z_INDEX_TOOLTIP` floating portal without an `EuvOverlayStack` entry. Call `tree.clear_subtree_hover(...)` on close.
- Use `EuvCommand::frameless(true)` inside `EuvModal`, and never set `Interact::StopScroll(Toggle::from(true))` on `EuvCommand` or inline scrollables.

```rust
let body: NodeId = view! { text { "Changes are saved locally." } };
let modal: NodeId = view! {
    EuvModal {
        open: open_signal
        title: "Saved".to_string()
        body: body
        tokens: theme_tokens
    }
};
```

Evidence: `ui/src/component/overlay/struct.rs`, `ui/src/component/overlay/impl.rs`, `ui/src/component/overlay_extra/struct.rs`, `ui/src/component/overlay_extra/impl.rs`, `ui/src/component/shadcn_extra/struct.rs`.

## 8. New showcase page and route

At this baseline, `showcase/src/pages/mod.rs` declares 27 page modules (including `shell`, excluding shared `common`; 28 module declarations total) while `SHOWCASE_ROUTES` has **26** registered routes (including `/blender`, `/ai-studio`, and `/kit-gallery`). A page directory is not automatically a route. The complete path/mount table is in [public-api.md](public-api.md#10-showcase-route-registry).

### 8.1 Page module

Create `showcase/src/pages/demo/mod.rs`:

```rust
mod r#fn;

pub use r#fn::*;

use super::*;
```

Create `showcase/src/pages/demo/fn.rs`:

```rust
use super::*;

pub(crate) fn mount_demo_page(state: &ShowcaseState, theme_tokens: ThemeTokens) -> NodeId {
    let route: Signal<String> = state.get_route();
    let on_open_forms = move |_: &Event| {
        let _: bool = route.set_if_changed(ROUTE_FORMS.to_string());
    };
    let action: NodeId = view! {
        EuvButton {
            label: "Open forms".to_string()
            tokens: theme_tokens
            on_click: on_open_forms
        }
    };
    view! {
        EuvPage {
            title: "Demo".to_string()
            subtitle: "A source-backed page recipe".to_string()
            tokens: theme_tokens
            EuvCard {
                title: "Actions".to_string()
                tokens: theme_tokens
                EuvActionRow {
                    { action }
                }
            }
        }
    }
}
```

### 8.2 Register once

1. Add `mod demo;` to `showcase/src/pages/mod.rs`.
2. Add and export a `ROUTE_DEMO` path constant in the owning page module (or shared state constants when shared).
3. Add one `ShowcaseRouteSpec` to `SHOWCASE_ROUTES` and update its array length.
4. Keep `mount: mount_demo_page`; no separate match arm or navigation list is needed.

```rust
ShowcaseRouteSpec {
    path: ROUTE_DEMO,
    label: "Demo",
    title: "Demo",
    section: NAV_SEC_COMPONENTS,
    tag: "DM",
    summary: "Demonstrates the current page recipe",
    mount: mount_demo_page,
}
```

`ensure_showcase_routes_registered()` calls `router.route_component(...)` for every spec. `mount_route_by_name()` finds the spec's mount function. Sidebar items, command-palette entries, and breadcrumbs are derived from the same table.

Evidence: `showcase/src/pages/mod.rs`, `showcase/src/pages/overview/mod.rs`, `showcase/src/pages/shell/struct.rs`, `showcase/src/pages/shell/const.rs`, `showcase/src/pages/shell/fn.rs`, `showcase/src/state/impl.rs`.

## 9. Landing / hero page

`ROUTE_OVERVIEW` is `/`. `mount_overview_page` is the current hero example: `EuvPage` contains a hero region with the cached HD brand logo, badges, headline, description, `EuvActionRow`, KPI strip, directory cards, and highlight cards. Follow that composition; do not introduce a separate hero component or assume another route is the landing page.

Evidence: `showcase/src/state/const.rs`, `showcase/src/pages/overview/fn.rs`.

## 10. Validation status

Component names, props, and invariants above were checked against the pinned `0.73.13` source (`f8131536bac6eff5b69c0d9d7957711681d58506`). Source counts are 30 component modules (29 public plus private `html_preview`), 27 showcase page modules (including `shell`, excluding shared `common`; 28 module declarations total), and 26 `SHOWCASE_ROUTES` entries; the fullscreen parity suite covers 8 routes. The illustrative templates themselves remain uncompiled. Relevant suites include `ui/tests/{theme,components,chrome_policy,fullscreen_btn,forms_kit,round2_forms,layout_data_kit,html_preview,markdown_fixes,streaming_md,scene_studio,webview_sheet,viewport3d}` and `showcase/tests/showcase/{components,e2e,fullscreen_parity,redesign,platform}`. Focused new-API checks include `input_trailing_slot_renders_inline_without_text_overlap_or_wrap`, `password_input_clears_placeholder_initial_value_and_toggles_plaintext_without_overlap`, `round4_tooltip_portal_zero_reflow_hovercard_escape_and_live_theme_hover_styles`, and `all_echarts_families_have_zero_top_text_or_icon_clipping_on_mobile_and_desktop`. Platform-specific WebView/IME/GPU behavior still requires device or live-bridge verification; source inspection alone is not a runtime pass. Native Markdown, Mermaid, chat/log, and docs catalog copy feedback use the public 1800 ms reset helper; static HTML uses the same 1800 ms delay.
