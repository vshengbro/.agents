# Layout and style

Source: `core/src/layout/`, `core/src/style/` at `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` / `0.57.0`.
Verification: names/signatures checked against this source tree; runtime behavior requires target/device verification.


Layout is a **deterministic Flexbox/Grid engine** implemented in Rust — there
is no CSS cascade, selector matching, or CSS style sheet. Every style value
is a typed Rust value; `Style` is a plain builder struct.

## `Style`

`Style::default()` plus chained builder setters (all `#[must_use]`, all take `self` by
value and return `Self`). Common setters include:
`display`, `position`, `direction`, `row`, `column`, `grid(columns)`, `wrap`, `justify`,
`align`, `flex_grow`, `flex_shrink`, `width`, `height`, `min_width`,
`min_height`, `max_width`, `max_height`, `aspect_ratio`, `gap`, `padding`,
`margin`, `overflow`, `z_index`, `inset`, `background`, `gradient`, `border`,
`radius`, `shadow`, `focus_ring`, `opacity`, `cursor`, `pointer_events`,
`color`, `font_size`, `font_weight`, `font_family`, `italic`, `text_align`,
`text_overflow`, `text_select`, `selectable`, `selection_color`,
`stop_scroll_propagation`, `stop_event_propagation`, `merge_overrides`,
`with_overrides`.

In-place helpers `mutate_layout`, `mutate_paint`, `mutate_text`, and the
`set_*_in_place` family take `&mut self`; `layout_ref`, `paint_ref`, and
`text_ref` borrow the embedded style parts without copying.

`ResponsiveStyle::resolve(breakpoint)` returns the variant for a `Breakpoint` —
the mechanism behind responsive styles
(`ResponsiveStyle::default().resolve(Breakpoint::Compact)`).

## Value types

| type | variants |
|---|---|
| `Length` | `Auto`, `Px(f32)`, `Percent(f32)`, `Fraction(f32)` (grid `fr`), `ViewportWidth(f32)` (`vw`), `ViewportHeight(f32)` (`vh`) |
| `Edges` | `Edges::new(t, r, b, l)`, `Edges::all(v)`, `Edges::symmetric(vertical, horizontal)`; `horizontal()`, `vertical()` |
| `CornerRadius` | per-corner, `CornerRadius::all(v)` |
| `Display` | `Flex`, `Block`, `Grid`, `None` |
| `Position` | `Relative`, `Absolute`, `Fixed` |
| `FlexDirection` | `Row`, `Column`, `RowReverse`, `ColumnReverse` |
| `FlexWrap` | `NoWrap`, `Wrap` |
| `JustifyContent` | `Start`, `Center`, `End`, `SpaceBetween`, `SpaceAround`, `SpaceEvenly` |
| `AlignItems` / `AlignSelf` | `Stretch`, `Start`, `Center`, `End` (`AlignSelf` adds `Auto`) |
| `Overflow` | `Visible`, `Hidden`, `Scroll` |
| `Breakpoint` | `Compact`, `Medium`, `Expanded` |
| `FontWeight` | `Light`, `Normal`, `Medium`, `SemiBold`, `Bold` |
| `TextAlign` / `TextOverflow` | `Left`/`Center`/`Right` · `Wrap`/`Clip`/`Ellipsis` |
| `FontFamily` | `Sans`, `Monospace`, `Serif` |
| `TextSelectMode` | `None`, `SelectAndCopy`, `All` |

`Color`, `LinearGradient`, `Shadow`, `Border` and `CursorIcon` live in
`core/src/style/` alongside `Rect`, `Size`, `Point` and `Edges`.

## The engine

`LayoutEngine::compute(&mut self, tree: &mut SceneTree, viewport: Size) ->
LayoutStats` is the main entry point: it walks the retained graph, skips
clean subtrees and fills each node's `LayoutBox`. `compute_serial` and
`compute_parallel` select a lane explicitly; `set_parallel_enabled` controls
automatic selection. `sync_layout_soa` / `layout_soa` expose the parallel
SoA representation, while `last_parallel_stats`, `layout_telemetry`, and
`split_cache_stats` report execution. Damage tracking is explicit —
`SceneTree::collect_paint_damage(scale)` returns the `DamageRegion` to
rasterize, and `FrameStats::get_pixels_shaded()` reports how much of the
framebuffer actually changed.

Consequences worth remembering:

- **Logical pixels everywhere.** DPI scale is applied by the renderer; a
  `width: Length::Px(100.0)` box is 100 logical px on a 2x display.
- **No cascade.** Two rules never "win" over each other; the last builder call
  sets the property. Sharing styles means calling the same `style!`-generated
  constructor.
- **Text measurement is part of layout** (`core/src/font/measurer/`), so a
  text node's intrinsic size is known before paint — no reflow-on-paint.
- Responsive behaviour comes from `ResponsiveStyle::resolve` plus the `Breakpoint`
  signal (`use_breakpoint()`), not from media queries.
