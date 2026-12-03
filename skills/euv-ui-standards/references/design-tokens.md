# euv-ui 0.50.0 theme and design tokens

> Baseline: euv-ui **0.50.0** / `cac868b59e1e540ffd4ca1eb53dd58764ef3571c`.

This reference describes the typed token model in `ui/src/theme/`. It does not describe a CSS variable layer.

## 1. Token architecture

`ThemeTokens` is the complete bundle passed to components:

```rust
pub struct ThemeTokens {
    scheme: DesignScheme,
    mode: ThemeMode,
    palette: ThemePalette,
    geometry: ThemeGeometry,
}
```

- `ThemePalette` has 23 semantic `Color` fields.
- `ThemeGeometry` carries radii, border/ring widths, control heights, three font sizes, and four shadow levels.
- `ThemeKey` packs `(scheme, mode)` into a two-byte key. `lut_index()` maps it to `0..34`.
- `THEME_PALETTE_LUT` is a compile-time `[ThemePalette; 34]`. `ThemeTokens::resolve_static()` initializes the complete static token LUT once and then resolves by index.
- `ThemeTokens::resolve(scheme, mode)` returns a copy; `ThemeKey::resolve()` is the compact-key equivalent.

Evidence: `ui/src/theme/token/struct.rs:3-156`, `ui/src/theme/token/const.rs:97-98`, `ui/src/theme/token/impl.rs:39-110,457-600`.

## 2. Schemes and modes

`DesignScheme::all()` returns 17 variants in canonical order:

`Shadcn`, `Cupertino`, `Material`, `Fluent`, `AntDesign`, `Bootstrap`, `DaisyUi`, `Geist`, `HeroUi`, `Linear`, `Mantine`, `Monochrome`, `Notion`, `Park`, `Radix`, `Stripe`, `Supabase`.

Each variant has a lowercase `as_str()` identifier in `ui/src/theme/scheme/const.rs`. The 17 `theme-*` Cargo features select the default through `active_feature_scheme()`; the first matching branch wins, with `Shadcn` as the fallback. `ThemeTokens::default()` resolves that feature-selected scheme in `ThemeMode::Light`.

There are 17 schemes × 2 modes = 34 token combinations. All schemes share canonical geometry; schemes differ in palette colors. Do not create per-scheme token files or per-scheme radius/type ramps.

Evidence: `ui/src/theme/scheme/enum.rs:1-39`, `ui/src/theme/scheme/impl.rs:11-63`, `ui/src/theme/scheme/fn.rs:9-47`, `ui/Cargo.toml:18-36`, `ui/src/theme/token/const.rs:66-68`.

### Adding a scheme

Update all source-backed registration points:

1. `DesignScheme` enum and `all()`.
2. `SCHEME_NAME_*` constant and `as_str()` mapping.
3. `ui/Cargo.toml` feature and `active_feature_scheme()` chain.
4. `ThemeTokens::scheme_index()` and `build_palette()` match arms.
5. Tests that assert 17 schemes, 34 combinations, contrast, and shared geometry.

Do not copy a palette without checking `primary_foreground`, semantic foregrounds, borders, overlay, and WCAG contrast.

## 3. Palette fields

| Group | Fields |
|---|---|
| Canvas and text | `background`, `foreground` |
| Card | `card`, `card_foreground` |
| Primary | `primary`, `primary_foreground` |
| Secondary | `secondary`, `secondary_foreground` |
| Muted | `muted`, `muted_foreground` |
| Accent | `accent` |
| Destructive | `destructive`, `destructive_foreground` |
| Success | `success`, `success_foreground` |
| Warning | `warning`, `warning_foreground` |
| Switch | `switch_track_off`, `switch_thumb` |
| Media | `media_surface` |
| Structural | `border`, `ring`, `overlay` |

Use generated getters: `palette.get_card()`, `palette.get_muted_foreground()`, etc.

`ThemePalette::surface(role)` returns `SurfaceColors { bg, fg, border }` for `SurfaceRole::{Background, Card, Primary, Secondary, Muted, Accent, Destructive, Success, Warning}`. It selects a readable foreground and guarantees at least 4.5:1 against the effective opaque background. `readable_foreground_on(bg)` and `readable_foreground_with(preferred, bg)` are available for custom surfaces.

Evidence: `ui/src/theme/token/struct.rs:5-75,158-173`, `ui/src/theme/token/enum.rs:1-23`, `ui/src/theme/token/impl.rs:642-776`.

## 4. Interaction paint

`InteractionRole` has ten roles:

- `SolidPrimary`, `SolidDestructive`
- `SecondarySurface`, `OutlineSurface`, `GhostSurface`, `LinkSurface`
- `SegmentedPill`, `NavItem`, `OptionItem`

Use:

```rust
let surface: SurfaceColors = palette.interaction_colors(
    InteractionRole::OutlineSurface,
    active,
    hovered,
    pressed,
);
```

The helper returns paired background, foreground, and border colors. Hover/press changes paint, not structural border geometry. Built-in buttons, tabs, segmented controls, navigation rows, and option items use this path.

Evidence: `ui/src/theme/token/enum.rs:25-47`, `ui/src/theme/token/impl.rs:778-1022`, `ui/src/component/button/impl.rs:200-281,434-476`.

## 5. Canonical geometry

| Metric | Value |
|---|---:|
| `radius_sm` | 4 px |
| `radius_md` | 6 px |
| `radius_lg` | 8 px |
| `radius_xl` | 12 px |
| `border_width` | 1 px |
| `ring_width` | 2 px |
| `control_sm` | 30 px |
| `control_md` | 36 px |
| `control_lg` | 44 px |
| `font_body` | 14 px |
| `font_heading` | 16 px |
| `font_title` | 24 px |

`THEME_CANONICAL_GEOMETRY_METRICS` is `[4.0, 6.0, 8.0, 12.0, 30.0, 36.0, 44.0]`. `RADIUS_PILL` is 999 px and is clamped by renderers to half the shortest side. Buttons use 12/13/14 px type by size even though the shared type scale is 14/16/24 px.

Shadow levels are mode-dependent:

| Level | Light | Dark |
|---|---|---|
| `shadow_xs` | y 1, blur 2, alpha 12 | y 1, blur 2, alpha 48 |
| `shadow_sm` | y 1, blur 3, alpha 18 | y 2, blur 6, alpha 64 |
| `shadow_md` | y 4, blur 12, alpha 24 | y 6, blur 16, alpha 84 |
| `shadow_lg` | y 10, blur 20, alpha 32 | y 12, blur 26, alpha 108 |

Evidence: `ui/src/theme/token/const.rs:21-68`, `ui/src/theme/token/impl.rs:486-538`, `ui/src/component/button/impl.rs:295-355`.

## 6. Spacing and layout constants

| Constant | Value | Scope |
|---|---:|---|
| `SPACE_XS` | 4 | Shared spacing |
| `SPACE_SM` | 8 | Shared spacing |
| `SPACE_MD` | 12 | Shared spacing |
| `SPACE_LG` | 16 | Shared spacing |
| `SPACE_XL` | 20 | Shared spacing |
| `SPACE_2XL` | 24 | Shared spacing |
| `CONTROL_INSET` | 4 | Segmented tracks, tabs, docks, menus |
| `NAV_SIDEBAR_WIDTH` | 240 | Theme-level navigation constant |
| `CONTENT_MAX_WIDTH` | 960 | Theme-level readable-content constant |
| `MOBILE_HEADER_HEIGHT` | 44 | Theme-level header constant |
| `SHELL_DESKTOP_SIDEBAR_WIDTH` | 256 | `EuvAppShell` actual desktop sidebar |
| `DESKTOP_LAYOUT_BREAKPOINT` | 960 | Shell Mobile/Desktop threshold |
| `DESKTOP_WIDE_LAYOUT_BREAKPOINT` | 1200 | Wide three-column layouts |

`EuvPageContainer` has its own documented default `max_width` of 1120 px. Do not assume every container uses `CONTENT_MAX_WIDTH`; read the component implementation.

Evidence: `ui/src/theme/token/const.rs:3-37`, `ui/src/component/layout/const.rs:1-8`, `ui/src/component/surface/struct.rs:3-15`.

## 7. Motion

| Constant | Seconds |
|---|---:|
| `MOTION_MICRO_SECS` | 0.22 |
| `MOTION_STANDARD_SECS` | 0.30 |
| `MOTION_EMPHASIZED_SECS` | 0.36 |
| `MOTION_REDUCED_SECS` | 0.001 |

Enter easing is `Easing::EaseOutQuint`; exit easing is `Easing::EaseOutCubic`. Both are monotonic with no overshoot. Use the constants rather than introducing component-specific durations.

Evidence: `ui/src/theme/token/const.rs:70-89`.

## 8. Overlay and media colors

`palette.get_overlay()` is the modal/drawer scrim:

- Light: `Color::rgba(0, 0, 0, 128)`
- Dark: `Color::rgba(0, 0, 0, 184)`

`media_surface` is a dark media/canvas surface: light mode `#0F172A`, dark mode `#0B1120`. There is no separate drawing-white token in `ThemePalette`; use a semantic surface or an explicit component style when a drawing surface genuinely requires a fixed color.

Evidence: `ui/src/theme/token/impl.rs:402-453`.

## 9. Z-index budget

| Layer | Constant | Value |
|---|---|---:|
| Content | `Z_INDEX_CONTENT` | 1 |
| App chrome | `Z_INDEX_CHROME` | 100 |
| Tooltip | `Z_INDEX_TOOLTIP` | 140 |
| Floating/popover | `Z_INDEX_FLOATING` | 150 |
| Overlay scrim | `Z_INDEX_OVERLAY` | 200 |
| Drawer/sheet | `Z_INDEX_DRAWER` | 201 |
| Modal | `Z_INDEX_MODAL` | 1000 |
| Toast | `Z_INDEX_TOAST` | 1100 |
| Fullscreen | `Z_INDEX_FULLSCREEN` | 1200 |

`ui/src/router/const.rs` also defines crate-private `Z_INDEX_EXIT_TOAST = 950`; external consumers must not depend on it. The example app's scheme menu uses its own `Z_INDEX_DRAWER + 50`; that is example policy, not a new framework layer.

There is no z-index budget test module in this baseline. Validate custom overlays through `EuvOverlayStack` and scene tests.

Evidence: `ui/src/theme/token/const.rs:39-64`, `ui/src/router/const.rs:7-10`, `example/src/pages/shell/const.rs:9`.

## 10. Theme tests and validation status

Real test entry points:

- `cargo test -p euv-ui --lib theme::`
- `cargo test -p euv-ui --lib components::`
- `cargo test -p euv-ui --lib chrome_policy::`

The theme tests cover 17 distinct Light/Dark palettes, 34-theme WCAG contrast, canonical geometry, gesture classification, and interaction behavior. They do not scan a class registry or token-file parity.

Source evidence was checked for this documentation update. The documentation snippets were not separately compiled.
