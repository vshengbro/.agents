# `euv-ui`: design system, components, hooks and routing

Source: `ui/src/` at `cac868b59e1e540ffd4ca1eb53dd58764ef3571c` / `0.50.0`.
Names/signatures checked in source; examples were not compiled as standalone crates.

`euv-ui` is a **separate crate** — it is not re-exported by `euv`, so
`use euv::*` does not bring components in. Add it (`cargo add euv-ui`) and
`use euv_ui::*`. It depends only on `euv` and `lombok-macros`, ships zero CSS,
and has 17 `theme-*` features plus `default` (no `theme-custom`).

## Design schemes and tokens

`DesignScheme` — 17 built-in design schemes, `Shadcn` being the default:
`Shadcn`, `Cupertino`, `Material`, `Fluent`, `AntDesign`, `Bootstrap`,
`DaisyUi`, `Geist`, `HeroUi`, `Linear`, `Mantine`, `Monochrome`, `Notion`,
`Park`, `Radix`, `Stripe`, `Supabase`.

17 schemes × `ThemeMode::{Light, Dark}` = **34 themes**; `THEME_TOKENS_LUT` is a
`OnceLock<[ThemeTokens; 34]>`. `ThemeTokens::resolve(scheme, ThemeMode)` builds the whole token set
(`ThemePalette` for color, `ThemeGeometry` for radii/control sizes) and
`card_style()` returns a ready `Style`. Spacing constants are plain items in
`ui/src/theme/token/const.rs`: `SPACE_XS` 4, `SPACE_SM` 8, `SPACE_MD` 12,
`SPACE_LG` 16, `SPACE_XL` 20, `SPACE_2XL` 24.

`use_theme(scheme, mode) -> UiThemeState` is the reactive entry point; it is
what a root view reads to pass `tokens` into components.

## Components

19 child component modules plus the `component` module itself: `button`, `card`,
`chart`, `data_display`, `display`, `doc_kit`, `form`, `form_extra`, `layout`,
`markdown`, `media`, `mermaid`, `nav_extra`, `navigation`, `overlay`,
`overlay_extra`, `shadcn_complete`, `shadcn_extra`, `surface`.

Notable components: `EuvEChart`, `EuvMarkdown`, `EuvMermaid`, `EuvDocToc`.
Root exports also include `brand::*`, `chrome_policy::*` and
`euv::TextSelectMode`. Public chrome types include `EuvChromeLayoutPolicy`,
`NavDockOrientation`, `NavDockPlacement`, and `ChromePosture`. Theme APIs
include `ThemeKey`, `SurfaceRole`, `InteractionRole`, `SurfaceColors`, and
`ThemePalette::interaction_colors`. See [UI API](api-ui.md).

Every component is a **builder that implements `Component`** (declare it with
`#[component]` or hand-write `impl Component`), and mounts through
`Component::mount(self)`:

```rust
let cmd: NodeId = Component::mount(
    EuvCommand::new(cmd_items, cmd_sel, tokens)
        .query(cmd_query)
        .placeholder("Type a route or action..."),
);
```

Inside `view!` the same component is written with named attributes — never
positionally:

```rust
view! {
    EuvButton {
        label: BTN_SAVE
        tokens: tokens
        outline()
    }
}
```

`EuvButton` shows the shape: `EuvButton::new(label, tokens)` then
`on_click(|_: &UiEvent| …)`, `variant(EuvButtonVariant)`, `size(EuvButtonSize)`
or the `secondary()`, `outline()`, `ghost()`, `destructive()`, `link()`,
`small()`, `large()`, `icon()`, `disabled(bool)` shorthands, and
`resolved_style() -> Style` for custom composition.

Components are split into typed parts wherever the shadcn/ui reference splits
them — each part is an `Euv*` struct with its own props — so a caller composes
them in Rust. Overlays go through `overlay_stack` (a portal layer owned by the
app, not by the node); use the `portal` tag or the overlay stack rather than a
DOM portal component.

## Hooks (`ui/src/hook/`)

| hook | returns |
|---|---|
| `use_theme(scheme, mode)` | `UiThemeState` |
| `use_i18n(locale)` | `I18nCatalog` (`insert`, `translate(key)`) |
| `use_breakpoint()` | `Signal<Breakpoint>` |
| `use_viewport_size()` | `Signal<Size>` |
| `use_router(initial_path)` | `Router` (core router: `at`, `path`, `push`, `back`, `forward`, `can_go_back`) |
| `use_gesture()` | `GestureRecognizer` |
| `use_gesture_events()` | `Signal<Option<GestureEvent>>` |
| `use_window()` | `(Signal<SafeAreaInsets>, Signal<ThemeMode>)` |

The hook module exposes the functions in the table. Timers belong in an
`Effect` plus the frame loop, and async work in a service that writes a
`Signal`.

## Routing

`ui/src/router/` declares pages as data: `EuvRouteDef` holds the path pattern,
`EuvRouteMatch` the matched metadata, `EuvRouteBuilderFn` wraps the shared page factory; `EuvResolvedRoute` pairs
matched metadata, optional builder, and retention override. `EuvRouter` owns
the table; `EuvRouterOutlet` / `EuvLink` mount and navigate. The core `Router` (`core/src/app/router/`) keeps
the history stack and exposes `DEFAULT_ROUTE_PATH`.
