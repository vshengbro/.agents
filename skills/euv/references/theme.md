# `euv-ui` design system, themes, hooks and routing

Source: `ui/src/` at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.
Names/signatures checked in source; examples were not compiled as standalone
crates.

`euv-ui` is a **separate crate** — it is not re-exported by `euv`, so
`use euv::*` does not bring components in. Add it (`cargo add euv-ui`) and
`use euv_ui::*`. Its direct dependencies are `euv`, `flate2`,
`lombok-macros`, `resvg`, `serde`, and `serde_json`; it ships
no general CSS runtime (the crate-private HTML preview has its own bounded CSS parser). The manifest declares **no features**, so there is no
`active_feature_scheme()` and no compile-time `theme-*` selection. All schemes
are resolved at runtime.

## Design schemes and tokens

`DesignScheme` has 17 built-in schemes, with `Shadcn` as the default:
`Shadcn`, `Cupertino`, `Material`, `Fluent`, `AntDesign`, `Bootstrap`,
`DaisyUi`, `Geist`, `HeroUi`, `Linear`, `Mantine`, `Monochrome`, `Notion`,
`Park`, `Radix`, `Stripe`, and `Supabase`.

17 schemes × `ThemeMode::{Light, Dark}` = **34 themes**.
`THEME_TOKENS_LUT` is a `OnceLock<[ThemeTokens; 34]>`; `ThemeTokens::default()`
is Shadcn/Light. `ThemeTokens::resolve(scheme, mode)` returns a copy,
`tokens.key()` returns its `ThemeKey`, and `ThemeKey::resolve()` returns the
matching copy. `card_style()` returns a ready `Style`.
`ThemeKey::{new,lut_index,from_lut_index,resolve}` provides compact LUT
indexing. `ThemeTokens::resolve_static` is `pub(crate)`, not public API.

Schemes currently share `THEME_CANONICAL_GEOMETRY_METRICS`:
`[radius_sm, radius_md, radius_lg, radius_xl, control_sm, control_md,
control_lg] = [4, 6, 8, 12, 30, 36, 44]`. Scheme changes alter the color
palette, not layout geometry.

Spacing constants are plain items in `ui/src/theme/token/const.rs`:
`SPACE_XS` 4, `SPACE_SM` 8, `SPACE_MD` 12, `SPACE_LG` 16, `SPACE_XL` 20,
`SPACE_2XL` 24. Other public constants include `RADIUS_PILL`,
`CONTROL_INSET`, navigation/content widths, Z-index layers, motion durations,
and contrast floors (`CONTRAST_MIN_TEXT = 4.5`, `CONTRAST_MIN_MUTED = 3.0`).

Minimal token flow (not compiled):

```rust
use euv::ThemeMode;
use euv_ui::{DesignScheme, ThemeTokens};

let tokens = ThemeTokens::resolve(DesignScheme::Linear, ThemeMode::Dark);
let style = tokens.card_style();
```

## Reactive theme state

`use_theme(scheme, mode) -> UiThemeState` creates the reactive controller.
`UiThemeState` exposes `new`, `toggle_mode`, `select_scheme`,
`current_tokens`, and a `get_tokens()` memo. `provide_theme(theme)` publishes
it to descendants; `active_theme_state()` reads the current optional state.
Providing a theme also binds the touch-selection toolbar to the provider memo,
including a provider installed before mounting. Clearing the provider detaches
that effect; `live_tokens_untracked` re-establishes the binding when needed.
`ThemeModePreference::System` follows live host/browser appearance changes, and
the theme effect calls `notify_frame_needed()` when the resolved mode changes.

Components should receive fallback tokens and resolve the live values with
`use_live_tokens(fallback)` inside reactive work or
`live_tokens_untracked(fallback)` for one-shot reads. Theme remapping helpers
include `remap_theme_color`, `mark_theme_owned`,
`remap_subtree_theme_in_place`, and `remap_subtree_theme_excluding`.

## Semantic surfaces and interaction roles

`SurfaceRole` pairs a background with a readable foreground and border:
`Background`, `Card`, `Primary`, `Secondary`, `Muted`, `Accent`,
`Destructive`, `Success`, and `Warning`. `ThemeTokens::get_palette()` returns the `ThemePalette`; `ThemePalette::surface(role)` returns
`SurfaceColors { bg, fg, border }`.

`InteractionRole` has nine roles: `SolidPrimary`, `SolidDestructive`,
`SecondarySurface`, `OutlineSurface`, `GhostSurface`, `LinkSurface`,
`SegmentedPill`, `NavItem`, and `OptionItem`.
`ThemePalette::interaction_colors(role, active, hovered, pressed)` preserves
`fg` and `border` across hover/press and changes only the background tint.
`readable_foreground_on` and `readable_foreground_with` select contrast-safe
ink.

## Motion

Public helpers include `use_reduced_motion`, `is_reduced_motion`,
`set_reduced_motion`, and `motion_duration`. Standard durations are
`MOTION_MICRO_SECS = 0.22`, `MOTION_STANDARD_SECS = 0.30`,
`MOTION_EMPHASIZED_SECS = 0.36`, and `MOTION_REDUCED_SECS = 0.001`.
Enter/exit easing is monotonic with zero overshoot. Theme surface/icon,
segmented-pill, and dropdown transition helpers are public, including
`start_theme_surface_transition`, `start_theme_icon_transition`,
`start_theme_dropdown_enter_transition`, and `cancel_theme_transition`.

## Components and hooks

30 child source modules live under `ui/src/component/`: 29 public modules
plus crate-private `html_preview`. Public modules are `ai_dev`, `ai_dynamic`,
`button`, `card`, `chart`, `data_display`, `data_kit`, `display`, `doc_kit`,
`form`, `form_extra`, `forms_kit`, `fullscreen_btn`, `layout`, `layout_kit`,
`markdown`, `media`, `mermaid`, `nav_extra`, `navigation`, `overlay`,
`overlay_extra`, `scene_studio`, `shadcn_complete`, `shadcn_extra`,
`streaming_md`, `surface`, `viewport3d`, and `vscode_explorer`.

Notable components include `EuvEChart`, `EuvMarkdown`, `EuvMermaid`,
`EuvDocToc`, `EuvViewport3D`, `EuvStreamingMarkdown`, `EuvAiDynamicUi`,
`EuvDataGrid`, `EuvKanbanBoard`, `EuvSceneStudio`, `EuvRaytraceViewport`, and
`EuvFullscreenButton`. Root re-exports also include brand image helpers and
`euv::TextSelectMode`. See [UI API](api-ui.md).

Component descriptors implement `Component`; most derive `Props` for
named-prop setters. Inside `view!`, struct components use named attributes,
never positional arguments. Interactive overlays use the app-owned `EuvOverlayStack` /
`portal` layer rather than a DOM portal; `EuvTooltip` uses a non-blocking
`Z_INDEX_TOOLTIP` portal without an overlay-stack entry.

Runtime hooks:

| hook | returns |
|---|---|
| `use_theme(scheme, mode)` | `UiThemeState` |
| `use_i18n(locale: String)` | `I18nCatalog` |
| `use_breakpoint()` | `Signal<Breakpoint>` |
| `use_viewport_size()` | `Signal<Size>` |
| `use_router(initial_path: String)` | core `Router` |
| `use_gesture()` | `GestureRecognizer` |
| `use_gesture_events()` | `Signal<Option<GestureEvent>>` |
| `use_window()` | `(Signal<SafeAreaInsets>, Signal<ThemeMode>)` |

Use `Context::schedule_timeout` / `cancel_timeout` for portable one-shot
timers; async work belongs in a service that writes a `Signal`.

## Routing

`ui/src/router/` declares pages as data: `EuvRouteDef` holds the path pattern,
`EuvRouteMatch` contains normalized path/params/query, `EuvRouteBuilderFn`
wraps the shared page factory, and `EuvResolvedRoute` pairs matched metadata,
optional builder, and retention override. `EuvRouter` owns the table and
reactive history; `EuvRouterOutlet` lazily mounts/caches pages and `EuvLink`
navigates.

`EuvRouter` supports `route`, `route_with_retention`, `route_component`,
`with_default_retention`, `push`, `replace`, `back`, `forward`,
`handle_system_back`, `resolve`, `resolve_with_policy`, and `outlet`.
`PageRetention::{Destroy,Freeze,Alive}` controls page lifetime; frozen pages
preserve scroll/focus/animation state. Outlet modifiers include `with_theme`,
`with_double_back_exit`, `with_exit_prompt`, `with_route_order`, and
`with_page_padding`. The core `Router` (`core/src/app/router/`) keeps the
lower-level history stack and exposes `DEFAULT_ROUTE_PATH = "/"`.
