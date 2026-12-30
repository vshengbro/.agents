# `euv-ui` 0.73.13 theme and design tokens

> Baseline: `euv` `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.
> This reference describes the typed token model in `ui/src/theme/` and offline brand image pipeline in `ui/src/brand/`. It does not describe a CSS variable layer. Examples are illustrative and were not compiled for this reference.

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
- `ThemeGeometry` has 16 fields: four radii, border/ring widths, three control heights, three font sizes, and four shadow levels.
- `ThemeKey` packs `(scheme, mode)` into a two-byte key. `lut_index()` maps it to `0..34`; `from_lut_index()` returns `None` for out-of-range values.
- `THEME_TOKENS_LUT` is a public `OnceLock<[ThemeTokens; 34]>`. `ThemeTokens::resolve(scheme, mode)` returns a copy; `tokens.key()` produces a `ThemeKey`, and `ThemeKey::resolve()` returns the matching copy. `ThemeTokens::resolve_static(key)` is `pub(crate)`.
- `THEME_PALETTE_LUT` is a crate-private compile-time `[ThemePalette; 34]`; consumers must not depend on it.
- `ThemeTokens::default()` resolves `DesignScheme::default()` (`Shadcn`) in `ThemeMode::Light`.

Evidence: `ui/src/theme/token/struct.rs`, `ui/src/theme/token/static.rs`, `ui/src/theme/token/const.rs`, `ui/src/theme/token/impl.rs`.

## 2. Schemes and modes

`DesignScheme::all()` returns 17 variants in canonical order:

`Shadcn`, `Cupertino`, `Material`, `Fluent`, `AntDesign`, `Bootstrap`, `DaisyUi`, `Geist`, `HeroUi`, `Linear`, `Mantine`, `Monochrome`, `Notion`, `Park`, `Radix`, `Stripe`, `Supabase`.

Each variant has a lowercase `as_str()` identifier in `ui/src/theme/scheme/const.rs`. There are 17 schemes × 2 modes = 34 token combinations. All schemes share canonical geometry; schemes differ in palette colors.

`euv-ui` has **no `theme-*` Cargo features** (only `default = []` and `guest-wasm = ["euv/guest-wasm"]` at `0.78.7`). Do not document or invoke `theme-*` feature flags for this crate. Scheme selection is runtime through `DesignScheme`; `ThemeMode::{Light, Dark}` is defined in `euv-core` and imported from `euv`.

Evidence: `ui/src/theme/scheme/enum.rs`, `ui/src/theme/scheme/impl.rs`, `ui/src/theme/scheme/const.rs`, `ui/Cargo.toml`, `core/src/style/sheet/enum.rs`.

### Adding a scheme

Update all source-backed registration points:

1. `DesignScheme` enum and `all()`.
2. `SCHEME_NAME_*` constant and `as_str()` mapping.
3. `ThemeTokens::scheme_index()` and `build_palette()` match arms.
4. Fixed-size scheme/token arrays and counts (`[DesignScheme; 17]`, `[ThemeTokens; 34]`, LUT builders).
5. Exhaustive display-label matches in `docs/src/viewer/fn.rs` and `showcase/src/pages/shell/fn.rs`.
6. Tests that assert scheme/theme counts, hover invariance, WCAG contrast, and shared geometry.

Do not copy a palette without checking `primary_foreground`, semantic foregrounds, borders, overlay, and WCAG 2.1 AA contrast.

## 3. Palette fields and WCAG calibration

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

- `muted_foreground` is fixed to `#52525B` (Light) and `#B4B4BD` (Dark). Normal text and `SurfaceColors` enforce `>= 4.5:1`; dedicated muted-pair and switch-track tests use `CONTRAST_MIN_MUTED = 3.0`.
- `CodeThemePalette` (`EuvCodeBlock`) uses the VS Code `Eva Light Bold` (`#EBEEF5` canvas) and `Eva Dark Bold` (`#282C34` canvas) syntax token ramps.
- `ThemePalette::surface(role)` returns `SurfaceColors { bg, fg, border }` for nine roles, guaranteeing at least `4.5:1` against the effective opaque background.
- `readable_foreground_on(bg)` and `readable_foreground_with(preferred, bg)` are available for custom surfaces.

Evidence: `ui/src/theme/token/struct.rs`, `ui/src/theme/token/enum.rs`, `ui/src/theme/token/impl.rs`.

## 4. Strict hover-invariant interaction paint

`InteractionRole` has nine roles:

- `SolidPrimary`, `SolidDestructive`
- `SecondarySurface`, `OutlineSurface`, `GhostSurface`, `LinkSurface`
- `SegmentedPill`, `NavItem`, `OptionItem`

```rust
let surface: SurfaceColors = palette.interaction_colors(
    InteractionRole::OutlineSurface,
    active,
    hovered,
    pressed,
);
```

Across all 34 `(DesignScheme, ThemeMode)` pairs and all 9 roles:

1. **Foreground invariance**: for the same `active` state, `hover.fg == idle.fg` and `pressed.fg == idle.fg`.
2. **Border invariance**: `hover.border == idle.border` and `pressed.border == idle.border`; hover/press must not add, remove, or recolor borders.
3. **Background-only feedback**: hover/press mutate only the background fill while keeping foreground-to-background contrast `>= 4.5:1`.
4. **No text geometry mutation**: text content, font size, and font weight remain unchanged.
5. **Static HTML parity**: generated docs hover rules mutate background only, never `color`, `border-color`, `font-weight`, or text content.

Evidence: `ui/src/theme/token/enum.rs`, `ui/src/theme/token/impl.rs`, `ui/tests/theme/fn.rs`, `automation/src/verify_protocol/fn.rs::audit_all_thirty_four_themes`.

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

Evidence: `ui/src/theme/token/const.rs`, `ui/src/theme/token/impl.rs`, `ui/src/component/button/impl.rs`.

## 6. Spacing, layout, and runtime constants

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
| `SHELL_TOPBAR_CONTROL_HEIGHT` | 32 | Uniform shell topbar controls and FPS pill |
| `SHELL_DESKTOP_SIDEBAR_WIDTH` | 256 | `EuvAppShell` desktop sidebar |
| `SHELL_CONTENT_MAX_WIDTH` | 1240 | Centered PC `EuvPage` max width |
| `DOCS_PROSE_MAX_WIDTH` | 820 | Public docs prose constant |
| `DOCS_TOC_WIDTH` | 240 | Public docs TOC constant |
| `DOCS_SHELL_MAX_WIDTH` | 1076 | `820 + 16 + 240` |
| `DESKTOP_LAYOUT_BREAKPOINT` | 960 | Shell Mobile/Desktop threshold |
| `DESKTOP_WIDE_LAYOUT_BREAKPOINT` | 1200 | Wide three-column layouts |
| `KEYBOARD_INPUT_BOTTOM_CLEARANCE_DP` | 16 | Focused-input clearance above soft keyboard |
| `KEYBOARD_INPUT_TOP_CLEARANCE_DP` | 12 | Focused-input clearance below top chrome |

`EuvPageContainer` defaults to `max_width: 1120 px`. The native `euv-docs` viewer uses its own crate-private `DOCS_RIGHT_TOC_WIDTH = 248`, `DOCS_ARTICLE_PROSE_MAX_WIDTH = 820`, and a 24 px gap; do not confuse those viewer internals with the public `euv-ui` constants. `SHELL_BOTTOM_NAV_MAX_WIDTH = 540` is crate-private showcase/shell policy, not a public token.

Evidence: `ui/src/theme/token/const.rs`, `ui/src/component/layout/const.rs`, `core/src/scene/event/const.rs`, `ui/src/component/surface/struct.rs`, `docs/src/viewer/const.rs`.

## 7. Motion and idle power constants

| Constant | Seconds |
|---|---:|
| `MOTION_MICRO_SECS` | 0.22 |
| `MOTION_STANDARD_SECS` | 0.30 |
| `MOTION_EMPHASIZED_SECS` | 0.36 |
| `MOTION_REDUCED_SECS` | 0.001 |
| `IDLE_SETTLE_SECS` (crate-private) | 0.35 |

Enter easing is `Easing::EaseOutQuint`; exit easing is `Easing::EaseOutCubic`. Both are monotonic with no overshoot. After the crate-private `IDLE_SETTLE_SECS` (`350 ms`) with no active frame, the showcase shell schedules one low-power settle paint transitioning the topbar FPS pill through the crate-private `SHELL_FPS_IDLE_LABEL` (`"Idle"`) before parking without a continuous frame loop (`0.0` FPS; CPU should be measured, not assumed).

Public helpers in `ui/src/theme/token/fn.rs` include:

- `concentric_radius(outer, inset)`, `relative_luminance(color)`, `contrast_ratio(fg, bg)`, and `blend_over(fg, bg)`.
- `use_reduced_motion() -> Signal<bool>`, `set_reduced_motion(bool)`, `is_reduced_motion() -> bool`, and `motion_duration(base_secs) -> f32`.
- `theme_surface_transition(node)`, `theme_icon_transition(node)`, `segmented_pill_transition(node, from_offset_x)`, and `theme_dropdown_enter_transition(node)`.
- `start_theme_surface_transition`, `start_theme_icon_transition`, `start_theme_dropdown_enter_transition`, and `cancel_theme_transition`.
- `mark_theme_owned(tree, nodes)` and `remap_subtree_theme_in_place(tree, root, old_tokens, new_tokens)`.

Evidence: `ui/src/theme/token/const.rs`, `ui/src/theme/token/fn.rs`, `core/src/app/runner/const.rs`, `core/src/app/runner/impl.rs`.

## 8. Overlay, media, and HD brand assets

`palette.get_overlay()` is the modal/drawer scrim:

- Light: `Color::rgba(0, 0, 0, 128)`
- Dark: `Color::rgba(0, 0, 0, 184)`

`media_surface` is a dark media/canvas surface: light mode `#0F172A`, dark mode `#0B1120`. There is no separate drawing-white token in `ThemePalette`.

Offline brand icons use a 1024×1024 master and a process-wide cached 256×256 RGBA8 UI logo. Public helpers are `euv_brand_logo_image_ref()`, `euv_brand_logo_image_for_scale(logical_size, scale_factor)`, `euv_brand_logo_image(...)`, and `draw_euv_brand_logo(...)`, with Lanczos-3 resampling for crisp 1x/2x/3x output.

Evidence: `ui/src/theme/token/impl.rs`, `ui/src/brand/fn.rs`, `ui/src/brand/const.rs`.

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

`ui/src/router/const.rs` also defines crate-private `Z_INDEX_EXIT_TOAST = 950`; external consumers must not depend on it. Validate custom overlays through `EuvOverlayStack` and scene tests, and keep page-level `BackdropBlur` strictly clipped behind chrome and drawers.

Evidence: `ui/src/theme/token/const.rs`, `ui/src/router/const.rs`, `ui/src/overlay_stack/`.

## 10. Theme tests

Real entry points:

```sh
cargo test -p euv-ui --lib theme::
cargo test -p euv-ui --lib components::
cargo test -p euv-ui --lib chrome_policy::
cargo test -p euv-ui --lib fullscreen_btn::
```

Source tests cover 17 distinct Light/Dark palettes, 34-theme WCAG contrast, bit-exact hover/press foreground and border invariance across all 9 `InteractionRole` variants, canonical geometry, gesture classification, and interaction behavior. Protocol-level evidence and exact thresholds are in [verification.md](verification.md).
