# euv-ui 0.50.0 component and route templates

> Baseline: euv-ui **0.50.0** / `cac868b59e1e540ffd4ca1eb53dd58764ef3571c`.

All examples use the current Rust component API. Props live in `ui/src/component/<module>/struct.rs`; behavior lives in the sibling `impl.rs` or `fn.rs`. Component roots mount into the ambient `Context` and return `NodeId`.

## 1. Macro and composition rules

- Bind styles before `view!`; inline style blocks are compile errors.
- `style!` is keyless and strongly typed: one rule per line, no semicolons.
- Bind multi-statement handlers, painters, and reactive closures before `view!`.
- Custom components use named props: `EuvButton { label: ... tokens: theme_tokens on_click: handler }`.
- Child components and pre-mounted nodes can be placed directly in a parent `view!`; `NodeId` values can also be appended with context/scene APIs.

```rust
let on_save = move |_: &UiEvent| {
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

Evidence: `ui/src/component/button/struct.rs:3-41`, `ui/src/component/button/enum.rs:1-31`, `ui/src/component/button/impl.rs:15-198,295-355`.

## 3. Cards, headers, and pages

### `EuvCard`

Props: `title: String`, `subtitle`, `tokens`, `children: Vec<NodeId>`, `style: Option<Style>`. Fluent helpers: `subtitle(...)`, `child(node)`. Empty title/subtitle values do not create empty header nodes. There is no heading-level prop; use `EuvHeader` or an explicit accessible text node when a different heading level is required.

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

### `EuvHeader`

Props: `title`, `subtitle`, `tokens`. It renders a level-1 heading with the page title treatment.

### `EuvPage`

Props: `title`, `subtitle`, `tokens`, optional `style`, and `sections: Vec<NodeId>`. Fluent helpers: `section(node)` and `style(...)`. It composes `EuvHeader` with a 16 px vertical section gap.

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

- `EuvActionRow` accepts pre-mounted children, wraps them, and gives auto-sized controls equal flex basis. Fluent helper: `child(node)`.
- `EuvStatGrid` accepts pre-mounted `EuvStatCard` nodes and reacts to `Breakpoint`: 1 column Compact, up to 2 Medium, up to 3 Expanded. Fluent helper: `card(node)`.

Evidence: `ui/src/component/card/struct.rs:3-48`, `ui/src/component/card/impl.rs:38-200`, `ui/src/component/layout/struct.rs:169-203`, `ui/src/component/layout/impl.rs:3950-4265`.

## 4. Forms

### Input and field

`EuvInput` props:

- `value: Signal<String>`
- `placeholder: String`
- `password`, `disabled`, `borderless`
- `tokens: ThemeTokens`

Its prop surface is limited to the fields listed above; keep validation metadata and callbacks in the owning form logic. Editing updates the bound signal through the framework change event.

`EuvField` props: `label`, `error: String`, `control: NodeId`, `tokens`. Fluent helper: `error(...)`. Mount the control first, then wrap it:

```rust
let name_signal: Signal<String> = Signal::new(String::new());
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
        control: input
        tokens: theme_tokens
        error: validation_error
    }
};
```

### Other verified form components

| Component | Required / notable props |
|---|---|
| `EuvSwitch` | `checked: Signal<bool>`, `label`, `tokens` |
| `EuvCheckbox` | `checked: Signal<bool>`, `label`, `tokens` |
| `EuvSegmented` | `options: Vec<String>`, `selected: Signal<usize>`, `tokens` |
| `EuvLabel` | `text`, `required`, `tokens` |
| `EuvForm` | `fields: Vec<NodeId>`, `tokens` |
| `EuvTextarea` | `value: Signal<String>`, `placeholder`, `tokens`, optional `style` |
| `EuvNumberInput` | `value: Signal<i64>`, `tokens`, optional `min`/`max`/`step` |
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

Evidence: `ui/src/component/form/struct.rs:3-85`, `ui/src/component/form_extra/struct.rs:3-167`, `ui/src/component/shadcn_complete/struct.rs:28-158`, `example/src/pages/forms/fn.rs:13-59,93-110`.

## 5. Display and data components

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
| `EuvTimeline` | `items: Vec<EuvTimelineItem>`, `tokens` |
| `EuvList` | `items: Vec<String>`, `tokens` |
| `EuvTree` | `roots: Vec<EuvTreeNode>`, `tokens`, optional `selected` |
| `EuvTable` | `headers`, `rows`, `tokens`, optional `style` |
| `EuvVirtualList` | `total_items`, `item_height`, `scroll_y: Signal<f32>`, `tokens` |

`EuvTone` variants are `Neutral`, `Primary`, `Success`, `Warning`, and `Destructive`.

Evidence: `ui/src/component/display/struct.rs:3-111`, `ui/src/component/display/enum.rs:1-15`, `ui/src/component/data_display/struct.rs:3-159`.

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
| `EuvScrollArea` | `children`, `tokens`, optional `style` |
| `EuvSplitter` | `ratio_percent`, `primary`, `secondary`, `tokens` |
| `EuvButtonGroup` | `children`, `tokens`, optional `wrap_fill` |

`EuvAppShell` required props are `brand`, `sidebar: NodeId`, `main_content: NodeId`, and `tokens`. Important optional signals/nodes include `route` (the `route_signal` field), `top_bar_actions`, `mobile_header_actions`, `bottom_nav`, `breadcrumb`, `theme`, `page_padding`, `drawer_open`, `layout_mode`, `swipe_routes`, `swipe_routes_enabled`, and chrome auto-hide controls.

Evidence: `ui/src/component/navigation/struct.rs:3-52`, `ui/src/component/nav_extra/struct.rs:3-78`, `ui/src/component/doc_kit/struct.rs:3-120`, `ui/src/component/surface/struct.rs:3-139`, `ui/src/component/layout/struct.rs:3-111`.

## 7. Overlays

| Component | Props |
|---|---|
| `EuvModal` | `open: Signal<bool>`, `title`, `body: NodeId`, `tokens` |
| `EuvDrawer` | `open`, `title`, `body`, `tokens` |
| `EuvSheet` | `open`, `title`, `body`, `tokens` |
| `EuvPopover` | `open`, `trigger: NodeId`, `content: NodeId`, `tokens` |
| `EuvTooltip` | `text`, `trigger`, `tokens`, optional `always_visible` |
| `EuvDropdown` | `label`, `items`, `tokens`, optional controlled `open` and `last_selected` |
| `EuvToast` | `visible: Signal<bool>`, `message`, `tone`, `tokens` |
| `EuvNotification` | `visible`, `title`, `message`, `tone`, `tokens` |
| `EuvLoading` | `active: Signal<bool>`, `label`, `tokens` |
| `EuvAlertDialog` | `open`, `title`, `confirmed: Signal<bool>`, `tokens`, optional copy |
| `EuvCommand` | `items`, `selected: Signal<Option<usize>>`, `tokens`, optional `query`/`placeholder`/`frameless` |

Mount the body once:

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

`EuvModal` and `EuvDrawer` keep their subtrees mounted and toggle `Display` / pointer events internally. Do not wrap their children in a reactive conditional that destroys and recreates the body on every toggle.

Evidence: `ui/src/component/overlay/struct.rs:3-33`, `ui/src/component/overlay/impl.rs:16-122`, `ui/src/component/overlay_extra/struct.rs:3-155`, `ui/src/component/overlay_extra/impl.rs:16-130`, `ui/src/component/shadcn_extra/struct.rs:3-97`.

## 8. New showcase page and route

At this baseline, `example/src/pages/mod.rs` declares 25 page modules while `SHOWCASE_ROUTES` has 23 registered routes. A page directory is not automatically a route.

### 8.1 Page module

Create `example/src/pages/demo/mod.rs`:

```rust
mod r#fn;

pub use r#fn::*;

use super::*;
```

Create `example/src/pages/demo/fn.rs`:

```rust
use super::*;

pub(crate) fn mount_demo_page(state: &ShowcaseState, theme_tokens: ThemeTokens) -> NodeId {
    let route: Signal<String> = state.get_route();
    let on_open_forms = move |_: &UiEvent| {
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

1. Add `mod demo;` to `example/src/pages/mod.rs`.
2. Add a `ROUTE_DEMO` path constant to `example/src/state/const.rs`.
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

Evidence: `example/src/pages/mod.rs:1-35`, `example/src/pages/overview/mod.rs:1-8`, `example/src/pages/shell/struct.rs:38-62`, `example/src/pages/shell/const.rs:74-282`, `example/src/pages/shell/fn.rs:3-22,469-506`, `example/src/state/impl.rs:3717-3731`.

## 9. Landing / hero page

`ROUTE_OVERVIEW` is `/`. `mount_overview_page` is the current hero example: `EuvPage` contains a hero region with brand image, badges, headline, description, `EuvActionRow`, KPI strip, directory cards, and highlight cards. Follow that composition; do not introduce a separate hero component or assume another route is the landing page.

Evidence: `example/src/state/const.rs:1-2`, `example/src/pages/overview/fn.rs:296,505-634`.

## 10. Validation status

Component names and props above were checked against the pinned source. The exact `view!` examples were compiled in a scratch harness against this baseline; platform runtime behavior still requires device verification.
