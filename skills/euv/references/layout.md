# Layout and style

Source baseline: `core/src/layout/` and `core/src/style/` at `7c6e0c1c79f47fce3bab949bf9f88728369a3e08` / `0.67.0`.

Verification: names/signatures checked against this source tree. Focused layout tests listed in [verification.md](verification.md) passed; standalone examples were not compiled.

Layout is a **deterministic Flexbox/Grid/Block/Positioned engine** implemented in Rust. The native layout path has no CSS cascade, selector matching, or CSS style sheet; the crate-private HTML preview separately resolves a bounded CSS subset for preview content. Native style values are typed Rust values; `Style` is a `Copy` builder struct with no heap allocation.

## `Style` builders

`Style::default()` plus chained builder setters take `self` by value and return `Self`. Current chainable methods are:

`direction`, `display`, `position`, `row`, `column`, `grid(columns)`, `wrap`, `justify`, `align`, `flex_grow`, `flex_shrink`, `width`, `height`, `min_width`, `min_height`, `max_width`, `max_height`, `aspect_ratio`, `gap`, `padding`, `margin`, `overflow`, `z_index`, `inset`, `background`, `gradient`, `border`, `radius`, `shadow`, `focus_ring`, `opacity`, `cursor`, `pointer_events`, `color`, `font_size`, `font_weight`, `font_family`, `italic`, `text_align`, `text_overflow`, `text_select`, `selectable`, `selection_color`, `stop_scroll_propagation`, `stop_event_propagation`, and `with_overrides`.

`Style::apply` applies one typed `StyleApply` rule and returns an updated `Style`.
`StyleApply::apply_in_place(self, style: &mut Style)` mutates an accumulator
directly. `layout_ref`, `paint_ref`, and `text_ref` borrow the embedded parts
without copying.

Lower-level `LayoutStyle`, `PaintStyle`, and `TextStyle` expose additional generated getters/setters, including `flex_basis`, `align_self`, separate row/column gaps, line height, letter spacing, underline, and strikethrough. Use these when no direct `Style` chain method exists.

```rust
let card: Style = Style::default()
    .column()
    .width(Length::Percent(100.0))
    .padding(Edges::all(12.0))
    .gap(8.0)
    .background(Color::hex(0xFFFFFF));
```

### Overrides

- `with_overrides(self, Option<Style>) -> Style` returns `self` for `None`; for `Some`, it replaces only fields that differ from `Style::default()`. An override cannot explicitly reset a field to its default value.

### `ResponsiveStyle`

`ResponsiveStyle` stores `base`, `compact`, and `medium`. Lombok generates construction/accessors such as `new(base)`, `get_base`, `set_compact`, and `set_medium`.

`resolve(breakpoint)` returns:

- `Breakpoint::Compact` → `compact.unwrap_or(base)`;
- `Breakpoint::Medium` → `medium.unwrap_or(base)`;
- `Breakpoint::Expanded` → `base`.

Compact and medium styles **replace** the base style for that breakpoint; `resolve` does not merge base fields into them. Construct a complete variant when using this API.

`Breakpoint::from_width(width)` classifies logical widths as `Compact` for `< 768.0`, `Medium` for `768.0..1024.0`, and `Expanded` for `>= 1024.0`. `is_compact()` tests the compact class.

## Keyless `style!` rules

`style!` uses the public `StyleApply` trait. `apply_in_place(self, &mut Style)` mutates an accumulator; `into_base_style(self) -> Style` starts from `Style::default()`; `apply_to(self, Style) -> Style` returns an updated copy.

Public `StyleApply` implementors are `Display`, `Position`, `FlexDirection`, `FlexWrap`, `JustifyContent`, `AlignItems`, `AlignSelf`, `Overflow`, `CursorIcon`, `PointerEvents`, `FontWeight`, `FontFamily`, `TextAlign`, `TextOverflow`, `TextSelectMode`, `Border`, `Shadow`, `LinearGradient`, `CornerRadius`, `Transform2D`, `Style`, `Option<Style>`, `Width`, `Height`, `MinWidth`, `MinHeight`, `MaxWidth`, `MaxHeight`, `FlexBasis`, `AspectRatio`, `Padding`, `Margin`, `Gap`, `RowGap`, `ColumnGap`, `FlexGrow`, `FlexShrink`, `ZIndex`, `GridColumns`, `Inset`, `Background`, `Radius`, `FocusRing`, `Opacity`, `StopScrollPropagation`, `StopEventPropagation`, `TextColor`, `FontSize`, `LineHeight`, `LetterSpacing`, `Italic`, `Underline`, `Strikethrough`, `Selectable`, and `SelectionColor`. Use these concrete public values in `style!`.

See [Macros](api-macros.md) for the one-rule-per-line/no-semicolon grammar.

## Value types

| type | variants / constructors |
|---|---|
| `Length` | `Auto`, `FitContent`, `Px(f32)`, `Percent(f32)`, `Fraction(f32)`, `ViewportWidth(f32)`, `ViewportHeight(f32)` |
| `Edges` | `new(t, r, b, l)`, `all(v)`, `symmetric(vertical, horizontal)`, `horizontal()`, `vertical()` |
| `CornerRadius` | per-corner fields plus `all(radius)` and `max_radius()` |
| `Display` | `Flex`, `Block`, `Grid`, `None` |
| `Position` | `Relative`, `Absolute`, `Fixed` |
| `FlexDirection` | `Row`, `Column`, `RowReverse`, `ColumnReverse` |
| `FlexWrap` | `NoWrap`, `Wrap` |
| `JustifyContent` | `Start`, `Center`, `End`, `SpaceBetween`, `SpaceAround`, `SpaceEvenly` |
| `AlignItems` / `AlignSelf` | `Stretch`, `Start`, `Center`, `End`; `AlignSelf` also has `Auto` |
| `Overflow` | `Visible`, `Hidden`, `Scroll` |
| `Breakpoint` | `Compact`, `Medium`, `Expanded` |
| `FontWeight` | `Light`, `Normal`, `Medium`, `SemiBold`, `Bold` |
| `TextAlign` / `TextOverflow` | `Left`/`Center`/`Right` · `Wrap`/`Clip`/`Ellipsis` |
| `FontFamily` | `Sans`, `Monospace`, `Serif` |
| `TextSelectMode` | `None`, `SelectAndCopy`, `All` |
| `CursorIcon` | `Default`, `Pointer`, `Text`, `Crosshair`, `Move`, `NotAllowed`, `EwResize`, `NsResize`, `Grab`, `Grabbing` |
| `PointerEvents` | `Auto`, `None` |

`Length::resolve(parent_extent, viewport)` returns `Option<f32>`: `None` for `Auto`, `FitContent`, and `Fraction`; numeric results for pixel, percentage, `vw`, and `vh` lengths.

`Color`, `LinearGradient`, `Shadow`, `Border`, `Transform2D`, `Rect`, `Size`, `Point`, and `Edges` live in `core/src/style/` and are root-exported. `Rect` provides `contains`, `intersect`, `union`, and `inset`; `Color` provides RGB/RGBA/hex constructors, alpha operations, interpolation, and compositing.

### `Length::FitContent`

`FitContent` requests intrinsic content-hugging sizing instead of cross-axis stretching. The source test `length_fit_content_hugs_in_column_and_centers_vertically_in_row` covers a `FitContent` pill inside a stretched column and the same pill vertically centered inside an `AlignItems::Center` row. GPU length encoding treats `FitContent` like `Auto` because it requires intrinsic CPU measurement.

## Layout engine

`LayoutEngine::compute(&mut self, tree: &mut SceneTree, viewport: Size) -> LayoutStats` is the main entry point. It walks the retained graph, skips clean subtrees, measures text, and fills each node's `LayoutBox`.

Related methods:

- `compute_serial` and `compute_parallel` select a lane explicitly;
- `set_parallel_enabled(bool)` and `is_parallel_enabled()` control automatic selection;
- `sync_layout_soa`, `layout_soa`, and `layout_soa_mut` expose the parallel/GPU SoA representation;
- `last_parallel_stats`, `layout_telemetry`, `reset_telemetry`, and `split_cache_stats` return diagnostics;
- `subtree_bounds`, `hit_test`, and `hit_test_with_visited` query layout geometry and pointer hit-testing.

The free function `hit_test(tree: &SceneTree, point: Point) -> Option<NodeId>` performs a fresh-engine query. Automatic parallel execution depends on target, scene size, and thresholds; `compute_serial` is the explicit deterministic lane.

### Statistics and telemetry

- `LayoutStats` exposes `nodes_computed`, `subtrees_skipped`, and `nodes_changed` through generated getters.
- `LayoutTelemetry` exposes cumulative `invalidations`, `passes`, `changed_passes`, and `changed_nodes_total`.
- `ParallelLayoutStats` exposes `used_parallel`, `parallel_tasks_dispatched`, `worker_threads_available`, `simd_translations`, `simd_text_measures`, `nodes_computed`, and `nodes_changed`.
- `AvailableSpace` describes width/height/viewport/origin and stretch flags, with `root`, `with_stretch`, and generated getters.

## Parallel, SoA, partitioning, and GPU packing

Public root-exported layout API also includes:

- `ParallelLayoutSolver` and `WorkerLayoutScratch`;
- `SceneLayoutSoa`, `FlatBfsTopology`, `SoaTextSlice`, `SoaNodeKindTag`, and `SoaSyncMode`;
- `GpuLayoutNodeInput`, `GpuLayoutNodeOutput`, `GpuVisualStyleInput`, `DirtyBufferSpan`, and `DirtySpanCoalescer`;
- `SubtreePartitionPlanner`, `SubtreePartitionConfig`, `SubtreePartitionPlan`, `SubtreePartitionEntry`, `SubtreePartitionMetrics`, `LayoutBoundary`, `LayoutBoundaryHint`, `SubtreeLane`, and `GpuSubtreeRejectReason`;
- `is_wrapping_text_node`, `is_node_gpu_layout_supported`, `measure_subtree_metrics`, `evaluate_subtree_gpu_eligibility`, and `build_gpu_compute_scene_from_subtree`;
- `soa_kind_from_node_kind`, `encode_gpu_length`, `pack_gpu_layout_node_input`, and `pack_gpu_visual_style_input`;
- SIMD helpers `simd_measure_ascii_advance`, `simd_translate_rect`, `simd_translate_subtree_4x`, `simd_translate_rects_contiguous_4x`, and `simd_cull_pack_primitives_4x`.

Source tests cover serial/parallel geometry parity across grid, flex, scroll, and overlay scenes, SoA coherence across route swaps/resizes, dirty-span coalescing, worker-pool work stealing, and SIMD/reference parity.

### Native text metrics and cache coherence

`with_native_text_metrics(enabled, scale, body)` installs an unwind-safe thread-local override; `set_native_text_metrics_enabled` / `set_native_text_metrics_scale` set process-wide defaults. Native mode shares OS glyph advances across layout, wrapping, and rendering. The ASCII SIMD measurement fast path is disabled while native metrics are active (`core/src/layout/parallel/fn.rs:155`), and parallel workers receive the active mode and scale before solving (`core/src/layout/parallel/impl.rs:1342`). Text-size cache keys include native mode and quantized scale, so switching metric providers cannot reuse stale widths (`core/src/layout/cache/impl.rs:670`). The wrap boundary uses `WRAP_WIDTH_EPSILON` plus a small guard before treating a measurement as unwrapped, preventing a near-boundary cache entry from poisoning narrower mobile wrap heights (`core/src/layout/cache/impl.rs:445`).

## Behavioral constraints

- **Logical pixels everywhere.** DPI scale is applied by the renderer; a `Width::new(Length::Px(100.0))` box is 100 logical px on a 2x display.
- **No cascade.** Two rules never “win” over each other; the last builder call sets the property. Sharing styles means calling the same `style!`-generated constructor.
- **Text measurement is part of layout** (`core/src/font/measurer/`), so intrinsic text size is known before paint and layout does not depend on paint-time reflow.
- **Responsive behavior** comes from `ResponsiveStyle::resolve` plus the `Context` breakpoint signal, not media queries.
- **Damage tracking is explicit.** `SceneTree::collect_paint_damage(scale)` returns the `DamageRegion` to rasterize, and `FrameStats::get_pixels_shaded()` reports how much of the framebuffer changed.
- **Clean-subtree skipping is generation-guarded.** Mutating style/text/children/topology updates dirty flags and cache generations; direct field access is not a public substitute for the mutation APIs.
