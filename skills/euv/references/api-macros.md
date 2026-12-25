# euv-macros syntax reference

Source baseline: `macros/src/` at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.

Scope: names, grammar, generated contracts, and target gates checked against the macro implementations and `macros/tests/expansion/`. Code examples are illustrative and were not compiled as standalone crates. Run `cargo test -p euv-macros --test expansion` for expansion coverage.

**Thirteen exported procedural-macro definitions, including the `Props` derive.** The root `euv` crate's `src/lib.rs` re-exports `euv_core::*` and `euv_macros::*`, so `use euv::*;` is sufficient. Runtime-facing expansions emit fully qualified `::euv::...` paths; the consuming crate must depend on the `euv` facade, not only on `euv-core`.

| macro | expands to |
|---|---|
| `view! { ... }` | `::euv::NodeId` — retained scene-graph construction |
| `style! { ...}` | `#[must_use] fn name(...) -> ::euv::Style` or an inline `Style` expression |
| `var! { ... }` | span-preserving typed `const` design tokens |
| `watch!(...)` | `::euv::Effect::new(...)` or `GlobalState::watch` |
| `computed!(...)` | `::euv::Memo::new(...)` |
| `#[euv]` | target-specific application entry points from an annotated function |
| `#[event]` | struct + `CustomEvent` implementation and inherent `emit`/`on` helpers |
| `emit!(value)` | `::euv::EventBus::emit(...)` |
| `on!(Event => \|ev\| { … })` | scope-owned `::euv::EventBus::on::<Event, _>(handler)` → `Effect` |
| `#[store]` | global-state store + `.provide()`, `use_global()`, `get_global()`, `set_global()`, `watch_global()` |
| `state!(...)` | `LocalState` or `GlobalState` construction/lookup |
| `#[component]` | annotate `struct` to generate `Lifecycle` (unless `lifecycle` is set) + `Component` delegating `render` to `Self::render` |
| `#[derive(Props)]` | `ComponentProps` + span-preserving named-prop setters |

## `view!`

`view!` manages the ambient `Context` via `current_context()` and takes **no** context argument. `view!(ctx, ...)` and `view!(in ctx, ...)` are rejected with `ERR_LEGACY_VIEW_CONTEXT`. Use `with_context(ctx, || view! { ... })` when binding an explicit context.

The body accepts zero, one, or multiple roots. Empty input mounts an empty fragment; multiple roots mount into a fragment. Separate properties and child nodes with newlines, without semicolons.

```rust
use euv::*;
use euv_ui::{SPACE_LG, SPACE_MD};

let panel_style: Style = style! {
    Width::Size(Length::Percent(100.0))
    Space::Padding(Edges::all(SPACE_LG))
    Space::Gap(Length::Number(SPACE_MD))
};

let root: NodeId = view! {
    column {
        style: panel_style
        text { "Count" }
    }
};
```

Loose style attributes such as `width: ...`, `gap: ...`, and `font_size: ...` inside `view!` are compile errors. Inline style blocks, `style! { ...}`, and `Style::...` builder chains in the `style:` position are also rejected. Pre-bind a `Style` value or call a `style!`-generated function and pass `style: my_style`. Use `column` for vertical flex; the old `col` alias is rejected.

### Child forms

- **element** — `tag { props... children... }`.
- **static string literal** — becomes `::euv::mount_plain_text_str(lit)`, or `mount_text_str` when a style is supplied.
- **closure inside `text`** — becomes reactive text through `TextNodeContent`/`mount_reactive_text`; it re-runs when a dependency read by the closure changes.
- **other bare expression** — must implement `::euv::Component`; expands to `Component::mount(expr)`. An already-mounted `NodeId` implements `Component` as a pass-through, so `{ node }` reattaches that handle.
- **spread** — `..nodes` splices an iterable of `NodeId` values into the current parent or component children block.

### Control flow

```rust
view! {
    column {
        for label in labels.iter() {
            text { { label.as_str() } }
        }
        if let Some(detail) = detail {
            text { { detail.as_str() } }
        } else {
            text { "No details" }
        }
        match mode {
            Mode::Compact => row { text { "Compact" } },
            _ => column { text { "Expanded" } },
        }
    }
}
```

`for` accepts a Rust pattern and iterable; `if` supports boolean conditions and `if let`; `match` supports guards. These blocks are ordinary Rust control flow evaluated when the enclosing builder runs. They mount retained nodes but do **not** themselves subscribe to signals. Use `bind_children:`/`bind_children_keyed` or a reactive `text` closure when changes must rebuild structure or text.

### Struct components and named props

```rust
#[derive(Props)]
pub struct DemoBtn {
    pub label: String,
    #[prop(default = 0)]
    pub clicks: u32,
    pub on_click: Option<EventHandler>,
}

view! {
    DemoBtn {
        label: "Save"
        on_click: on_save
    }
}
```

- PascalCase struct/type components use named attributes. Positional arguments such as `DemoBtn("Save")` fail with `ERR_COMPONENT_POSITIONAL_ARGS`.
- Lowercase component-function paths are expanded as ordinary function calls and may take constructor arguments.
- `#[derive(Props)]` accepts only structs with named fields. Every field is initialized with `Default::default()` unless `#[prop(default = expr)]` supplies another initializer.
- `#[prop(custom)]` suppresses the generated setter when a hand-written setter exists. `#[prop(default = expr)]` changes only initialization; it does not suppress the setter.
- Generated `String` setters accept `Into<String>`. Generated `Option<Style>` setters accept either `Style` or `Option<Style>` through `Into<Option<Style>>`.
- Generated setters preserve field spans for IDE navigation.
- Nested children map to component builder methods: `.child(...)` by default, with special mappings for `EuvPage` → `.section`, `EuvForm` → `.field`, `EuvNavbar` → `.action`, and `EuvStatGrid` → `.card`.

### Tags

| tag | node |
|---|---|
| `view` / `row` / `column` / `grid` | generic container (`row` = horizontal flex, `column` = vertical flex, `grid` uses `GridColumns`) |
| `scroll` | clipped scroll container |
| `portal` | top-layer overlay container |
| `fragment` | logical grouping, no box |
| `text` | text run |
| `input` | editable text input |
| `image` | bitmap node; requires `source: ImageBuffer` |
| `canvas` | vector surface; requires `painter: \|bounds: Rect, dl: &mut DisplayList\|`; optional `caching: CanvasCaching` |
| `slot` | component-level dynamic OTA slot; requires `id: "..."` |
| `page_slot` | page-level dynamic OTA slot; requires `route: "/..."` |

### Non-style property keywords

Common reactive/structure props: `style`, `bind_style`, `bind_children`, `node_ref`, `focusable`.

Events: `on_click`, `on_change`, `on_scroll`, `on_pointer_down`, `on_pointer_move`, `on_pointer_up`, `on_pointer_enter`, `on_pointer_leave`, `on_hover`, `on_key`, `on_focus`, `on_blur`.

Element-specific: `value`/`placeholder`/`password`/`multiline`/`disabled`/`caret` (`input`), `source` (`image`), `painter`/`caching` (`canvas`), `id` (`slot`), `route` (`page_slot`), `hub`/`fallback` (`slot`/`page_slot`), and `role`/`a11y_label`/`a11y_hint`/`a11y_value`/`a11y_disabled`/`a11y_checked` or a complete `a11y` value.

Only non-style properties remain in `view!`; styles use typed `StyleApply` expressions in `style!`. Unknown property names produce Levenshtein-ranked suggestions against `KNOWN_VIEW_PROPS`. Wrong-tag properties are hard errors, including `ERR_SOURCE_ONLY_ON_IMAGE`, `ERR_CANVAS_MISSING_PAINTER`, `ERR_INPUT_PROP_ONLY_ON_INPUT`, and `ERR_ID_ONLY_ON_SLOT`. `fragment` supports only `node_ref` and `bind_children`; leaf elements cannot have children; `bind_children` cannot be combined with static children; `fallback` cannot be combined with inline fallback children; and `a11y` cannot be combined with individual accessibility props.

HTML tag names are rejected with migration hints: container tags map to `column`, `row`, `view`, or `grid`; text tags map to `text`; `button`/`a` map to `EuvButton { label: … }` or an interactive `view`; and `img` maps to `image { source: ... }`.

## State, events, and tokens

```rust
let count: LocalState<i32> = state!(42);
let global: Option<Signal<Banner>> = state!(global Banner);
let initialized: Signal<Banner> = state!(global Banner = Banner::default());
let _subscription: Effect = on!(PulseEvent => move |event: &PulseEvent| {
    let _: bool = count.set(count.get_untracked() + 1);
});
emit!(PulseEvent { source: "save".into(), seq: 1 });

var! {
    const ACCENT_HEX: u32 = 0x2563EB;
    pub const SPACING_BASE: f32 = 8.0;
}
```

- `state!(init)` creates `LocalState`; `state!(global Type)` looks up the registered store and returns `Option<Signal<Type>>`; `state!(global Type = init)` lazily initializes it and returns `Signal<Type>`. A zero-argument constructor in the initializer position is passed as a function to `use_or_init`.
- `#[event]` implements `CustomEvent` and adds inherent `emit(self)` and `on(handler) -> Effect` helpers. It adds `#[derive(Clone)]` when the struct does not already derive `Clone`.
- `#[store]` adds `provide`, `use_global`, `get_global`, `set_global`, and `watch_global`, and adds `Clone` when absent.
- `var!` generates typed constants. Shipped `euv-ui` tokens in `ui/src/theme/token/const.rs` are ordinary `pub const` items, not macro output.

## `style!`

Named blocks generate `#[must_use] fn <name>(...) -> Style`; an inline block is an expression. Every rule is a public `StyleApply` value, one per line with zero semicolons. Common rules are `Flex::Direction(FlexDirection::Column)`, `Flex::Wrap(FlexWrap::Wrap)`, `Flex::AlignItems(AlignItems::Center)`, `Layout::Overflow(Overflow::Hidden)`, `Width::Size(Length::Number(100.0))`, `Space::Padding(Edges::all(8.0))`, `Space::Gap(Length::Number(8.0))`, `Paint::Background(color)`, `Text::Size(Length::Number(14.0))`, `Text::Weight(FontWeight::Medium)`, and `Text::Overflow(TextOverflow::Ellipsis)`. `Style` and `Option<Style>` are also valid rules for presets and overrides. `key: value` entries, trailing `;`, and two rules on one line are compile errors.

```rust
use euv::*;
use euv_ui::SPACE_SM;

style! {
    c_action_row(width: Length) {
        Width::Size(width)
        Flex::Wrap(FlexWrap::Wrap)
        Flex::AlignItems(AlignItems::Center)
        Space::Gap(Length::Number(SPACE_SM))
    }
}
```

Rules map onto `Style` builder/in-place methods; `Paint::Border(Border::new(width, color))` is the typed border rule. Inline styles obey the same one-rule-per-line/no-semicolon grammar. A style function can be called as a rule, for example `c_card()` inside another `style!` block.

## `watch!` and `computed!`

```rust
let doubled: Memo<i32> = computed!((counter) -> i32 => move |value: i32| value * 2);
let auto: Memo<i32> = computed!(move || counter.get() * 2);
let _effect: Effect = watch!((counter) => move |value: i32| { let _ = value; });
let _auto: Effect = watch!(move || { let _ = counter.get(); });
let _global: Option<Effect> = watch!(global Banner => move |prev: &Banner, next: &Banner| {
    let _ = (prev, next);
});
```

Explicit signal-list forms read each expression with `.get()` and pass the cloned values to the callback. Shorthand forms forward the closure directly to `Effect::new`/`Memo::new`. `computed!` also accepts a zero-signal typed form `computed!(-> Type => callback)`. Empty explicit tuples fail with `ERR_WATCH_EMPTY_SIGNALS` / `ERR_COMPUTED_EMPTY_SIGNALS`.

## `#[component]`

`#[component]` annotates a `struct` definition (applying `#[component]` to an `impl` block is rejected at compile time) with optional `lifecycle` OR `retention = Freeze | Destroy | Alive` (never both together). It generates `impl Lifecycle` (when `lifecycle` is omitted) and `impl Component` delegating `render(&self)` to inherent `Self::render(&self) -> NodeId`.

When `#[component(lifecycle)]` is used, implement `Lifecycle` explicitly in `impl Lifecycle for MyComponent` (`retention_policy`, `on_create`, `on_mount`, `on_update`, `on_activate`, `on_freeze`, `on_resume`, `on_unmount`, `on_destroy`, `on_error`, `on_appear`, `on_disappear`, `on_foreground`, `on_background`, `on_inactive`, `on_terminate`, `on_system_event`).

When `lifecycle` or a `retention = ...` option is present, the generated `Component::NEEDS_LIFECYCLE` is `true`; mounting runs `on_create` → `render` → observer registration → `on_mount`. A plain `#[component]` render-only struct uses the fast path and does not allocate an `Rc<Self>` observer.

## `#[euv]`

`#[euv]` annotates a synchronous zero-parameter function. It classifies the return type as `()`, `Result<App, E>`, or `NodeId`.

Optional attributes are `title = "..."`, `width = <integer>`, `height = <integer>`, `render = auto | software | hardware | hybrid`, `headless = <bool>`, and `fullscreen = <bool>`. These window/runtime options apply only to `NodeId` entry functions. For `NodeId`, the macro builds `WindowConfig`/`AppConfig` (via `set_mode(AppMode::...)`), calls `App::new`, mounts the returned node, and steps one frame. For `Result<App, E>`, it steps one frame only when construction succeeds. A unit-return function is called directly.

Generated entry points and gates:

- native desktop/TUI/CLI: `main`, excluding wasm32, Android, iOS, watchOS, tvOS, visionOS, NuttX, and `target_env = "ohos"`;
- browser wasm32 non-WASI: `#[wasm_bindgen(start)] euv_web_start`;
- all wasm32: no-mangle `euv_miniapp_entry` and `euv_blueos_entry`;
- wasm32 WASI: `main`;
- Android: no-mangle `euv_android_entry`;
- iOS/iPadOS: no-mangle `euv_ios_entry`;
- HarmonyOS (`target_env = "ohos"`): no-mangle `euv_harmony_entry`;
- watchOS, NuttX/Vela, tvOS, and visionOS: no-mangle `euv_wearable_entry`.

Verify generated symbols with the compiler for the intended target; this reference does not assert any additional platform bootstrap beyond the gates above.
