# euv-macros syntax reference

Source: `macros/src/` at `cac868b59e1e540ffd4ca1eb53dd58764ef3571c` / `0.50.0`.
Scope: names and syntax verified from source; code examples below are illustrative and were not compiled as standalone crates.

**Thirteen exported proc-macro definitions, including `Props` derive.** All are re-exported at the `euv` root (`pub use {euv_core::*, euv_macros::*}` in `src/lib.rs`), so `use euv::*` is enough.

| macro | expands to |
|---|---|
| `view! { ... }` | `::euv::NodeId` — retained scene-graph construction |
| `style! { ... }` | `#[must_use] fn name() -> ::euv::Style` or inline `Style` |
| `var! { ... }` | span-preserving typed `const` design tokens |
| `watch!(...)` | `::euv::Effect::new(...)` / global-state watch |
| `computed!(...)` | `::euv::Memo::new(...)` |
| `#[euv]` | target-specific application entry points from an annotated function |
| `#[event]` | struct + `CustomEvent` implementation and emit/on helpers |
| `emit!(value)` | `::euv::EventBus::emit(...)` |
| `on!(Event => \|ev\| { … })` | scope-owned `::euv::EventBus::on::<Event, _>(handler)` → `Effect` |
| `#[store]` | global-state store + `.provide()`, `use_global()`, `get_global()`, `set_global()`, `watch_global()` |
| `state!(...)` | `LocalState` or `GlobalState` construction/lookup |
| `#[component]` | split `impl` into `Lifecycle` + `Component` |
| `#[derive(Props)]` | `ComponentProps` + span-preserving named-prop setters |

The public macro set is the table above; HTML/JSX macros, `Mountable`, and `Style::empty()` are not part of the current API. Use `Component`/`Lifecycle` and `Style::default()`.

## `view!`

`view!` manages the ambient `Context` via `current_context()`, so it takes **no** context argument; `view!(ctx, ...)` is rejected with `ERR_LEGACY_VIEW_CONTEXT`. The body accepts zero, one, or multiple roots: empty input mounts an empty fragment, and multiple roots mount into a fragment. Do not put semicolons between nodes:

```rust
use euv::*;
use euv_ui::{SPACE_LG, SPACE_MD};

let panel_style: Style = style! {
    Width(Length::Percent(100.0))
    Padding(Edges::all(SPACE_LG))
    Gap(SPACE_MD)
};

let root: NodeId = view! {
    column {
        style: panel_style
        text { "Count" }
    }
};
```

Loose style attributes (`width: ...`, `gap: ...`, `font_size: ...`) inside `view!` are compile errors. Only pre-bound `style: my_style` is accepted for styles. Use `column` for vertical flex; `col` is not a current tag alias.

Child forms:

- **element** — `tag { props... children... }`.
- **static string literal** — becomes `ctx.text(::euv::into_text(lit), ::euv::Style::default())`.
- **closure** — `ctx.reactive_text(::euv::Style::default(), closure)`; re-runs on dependency change.
- **other expression** — must implement `::euv::Component`; expands to `::euv::Component::mount(expr)`. An already-mounted `NodeId` implements `Component` as a zero-overhead pass-through, so `{ node }` reattaches that handle.

### Custom components: named props only

```rust
#[derive(Props)]
pub struct DemoBtn {
    pub label: String,
    pub tokens: ThemeTokens,
    #[prop(default = 0)]
    pub clicks: u32,
    #[prop(custom)]
    pub on_click: Option<UiEventHandler>,
}

view! {
    DemoBtn {
        label: "Save"
        tokens: tokens
        on_click: on_save
    }
}
```

Positional `Component(...)` arguments fail with `ERR_COMPONENT_POSITIONAL_ARGS`. `#[prop(...)]` supports `custom` (suppress a generated setter when a hand-written one exists) and `default = <expr>`. `String` fields accept `Into<String>`; generated setters preserve field spans for IDE navigation.

`#[component]` (optionally `#[component(retention = Freeze)]`) turns an `impl MyComponent { fn render(&self) -> NodeId { … } }` block into `impl Lifecycle` + `impl Component`; `Component::mount(self)` runs `on_create` → `render` → `on_mount` and registers the lifecycle observer.

### Tags

| tag | node |
|---|---|
| `view` / `row` / `column` / `grid` | generic container (`row` = horizontal flex, `column` = vertical flex, `grid` needs `columns`) |
| `scroll` | clipped scroll container |
| `portal` | top-layer overlay container |
| `fragment` | logical grouping, no box |
| `text` | text run |
| `input` | editable text input (`value`, `placeholder`) |
| `image` | bitmap node (requires `source: ImageBuffer`) |
| `canvas` | vector surface (requires `painter: \|bounds: Rect, dl: &mut DisplayList\|`) |
| `slot` | component-level dynamic OTA slot (requires `id: "..."`) |
| `page_slot` | page-level dynamic OTA slot (requires `route: "/..."`) |

### Non-style property keywords

Events: `on_click`, `on_change`, `on_scroll`, `on_pointer_down`,
`on_pointer_move`, `on_pointer_up`, `on_hover`, `on_key`.

Element-specific: `value`/`placeholder` (`input`), `source` (`image`),
`painter` (`canvas`), `id` (`slot`), `route` (`page_slot`),
`hub`/`fallback` (`slot`/`page_slot`), `role`/`a11y_label`/`a11y_hint`.

Only non-style properties remain in `view!`; styles use typed `StyleApply` expressions in `style!`. Unknown property names produce Levenshtein-ranked suggestions against `KNOWN_VIEW_PROPS`. Wrong-tag properties are hard errors, including `ERR_SOURCE_ONLY_ON_IMAGE`, `ERR_CANVAS_MISSING_PAINTER`, `ERR_INPUT_PROP_ONLY_ON_INPUT`, and `ERR_ID_ONLY_ON_SLOT`.

HTML tag names are rejected with mapping hints: `div`/`section`/`header`/`ul`/`form` → `column`, `row`, `view`, or `grid`; `span`/`p`/`h1`/`label`/`code` → `text`; `button`/`a` → `EuvButton { label: … }` or `view { on_click: ... }`; `img` → `image { source: ... }`.

## State, events and tokens

```rust
let count: LocalState<i32> = state!(42);
let global: GlobalState<Banner> = state!(global Banner);
let initialized: GlobalState<Banner> = state!(global Banner = Banner::default());
let _subscription: Effect = on!(PulseEvent => move |event: &PulseEvent| {
    let _: bool = count.set(count.get_untracked() + 1);
});
emit!(PulseEvent { source: "save".into(), seq: 1 });

var! {
    const ACCENT_HEX: u32 = 0x2563EB;
    pub const SPACING_BASE: f32 = 8.0;
}
```

`state!(init)` creates `LocalState`; `state!(global Type)` looks up `GlobalState`; `state!(global Type = init)` lazily initializes it. `#[event]` marks a `CustomEvent`; `#[store]` adds global-state store helpers. `var!` generates typed constants; shipped `euv-ui` tokens in `ui/src/theme/token/const.rs` are ordinary `pub const` items, not macro output.

## `style!`

Named blocks generate `#[must_use] fn <name>(...) -> Style`; an inline block is an expression. Every rule is a **typed `StyleApply` expression** (`Width(...)`, `Padding(...)`, `AlignItems::Center`, `Background(palette.get_card())`), one per line with **zero semicolons**. `key: value` entries, trailing `;`, and two rules on one line are compile errors.

```rust
use euv::*;
use euv_ui::SPACE_SM;

style! {
    c_action_row(width: Length) {
        Width(width)
        FlexWrap(FlexWrap::Wrap)
        AlignItems::Center
        Gap(SPACE_SM)
    }
}
```

Rules map onto `Style` builder methods; `border` takes `(f32, Color)`. Inline styles also obey the same one-rule-per-line/no-semicolon grammar.

## `watch!` and `computed!`

```rust
let doubled: Memo<i32> = computed!((counter) -> i32 => move |value: i32| value * 2);
let auto: Memo<i32> = computed!(move || counter.get() * 2);
let _effect: Effect = watch!((counter) => move |value: i32| { let _ = value; });
let _auto: Effect = watch!(move || { let _ = counter.get(); });
```

Explicit forms call `Effect::new`/`Memo::new` around signal reads; shorthand forms forward the closure directly. Empty explicit tuples fail with `ERR_WATCH_EMPTY_SIGNALS` / `ERR_COMPUTED_EMPTY_SIGNALS`.

## `#[euv]`

`#[euv]` annotates a root function and generates the appropriate native desktop/TUI/CLI, wasm/MiniApp/QuickApp, Android/WearOS, iOS/iPadOS, HarmonyOS, and wearable entry points. Optional attributes include `title`, `width`, `height`, `render`, `headless`, and `fullscreen`. Verify generated target entry points with the compiler for the intended target; this reference does not assert an exhaustive generated-symbol list.
