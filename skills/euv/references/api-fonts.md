# Fonts, glyph metrics, and native text measurement

Source baseline: `euv` `10419b9bbdf5352576bf98c124420d4dcd590e87` / `0.73.4`.

This reference covers the public font APIs exported from `core/src/font/` and
re-exported by `euv-core` and `euv`. There are no font-specific Cargo features.
The control and measurement functions compile on every target; OS font engines
are selected internally by `cfg`, with deterministic fallback when native
rasterization is unavailable.

## Public types and traits

- `GlyphKey`: quantized codepoint, physical size in tenths of a pixel, bold,
  monospace, and italic style. Constructors include `new`, `from_style`, and
  `from_text_style`; `physical_size_px()` decodes the size and
  `with_physical_size(...)` returns a resized key.
- `RasterizedGlyph`: alpha8 or RGBA8 coverage plus advance and bearing metrics.
- `SdfGlyphField`: deterministic signed-distance glyph field.
- `GlyphAtlas`, `PackedGlyphAtlas`, `GlyphStripPlacement`, and
  `WebGlyphStripBatch`: CPU/GPU/Web glyph storage and batching.
- `NativeSystemFont` and `SystemFontInfo`: native or deterministic provider.
- `SystemFontProvider`: `font_info`, `rasterize`, `rasterize_batch`,
  `rasterize_into`, and `rasterize_cluster`.
- `TextMeasurer`, `DeterministicTextMeasurer`, `TextLayoutResult`, and
  `TextLine`: measurement and wrapped-line results.
- `FontRenderBackend`: provider backend discriminant.

`NativeSystemFont::system()` selects the host font engine;
`NativeSystemFont::deterministic()` bypasses OS engines for bit-identical
fallback output. `Renderer::new` / `with_display_hz` construct the facade;
explicit provider constructors are `FontAtlasService::with_font_provider`,
`SoftwareRenderer::with_font_provider`, and
`HardwareRenderer::with_backend_and_font`.

## Native metric control

```rust
use euv::{
    TextStyle, with_native_text_metrics, measure_effective_char_advance,
    measure_effective_grapheme_advance, measure_effective_glyph_advance_phys,
};

fn example() {
    let mut style: TextStyle = TextStyle::default();
    style.set_font_size(14.0);
    with_native_text_metrics(true, 2.0, || {
        let char_adv: f32 = measure_effective_char_advance('A', style);
        let cluster_adv: f32 = measure_effective_grapheme_advance("👨‍💻", style);
        let physical_adv: f32 = measure_effective_glyph_advance_phys('\t', style, 2.0);
        let _ = (char_adv, cluster_adv, physical_adv);
    });
}
```

The snippet is illustrative and was not compiled as a standalone crate; the
same APIs are exercised by the source tests listed below.

- `set_native_text_metrics_enabled(enabled: bool)` sets the process-wide default.
- `set_native_text_metrics_scale(scale: f32)` sets the process-wide DPI scale.
  Finite positive values are clamped to `[0.5, 4.0]`; invalid values become `1.0`.
- `native_text_metrics_enabled() -> bool` and
  `native_text_metrics_scale() -> f32` read the current thread's effective mode.
- `with_native_text_metrics<Ret, BodyFn>(enabled: bool, scale: f32, body: BodyFn) -> Ret`
  installs a thread-local override and restores the previous state on drop,
  including unwind. It does not mutate process-wide state.
- `measure_effective_char_advance(ch: char, style: TextStyle) -> f32` returns a
  logical advance using the active provider.
- `measure_effective_grapheme_advance(cluster: &str, style: TextStyle) -> f32`
  measures an extended grapheme cluster.
- `measure_effective_glyph_advance_phys(ch: char, style: TextStyle, scale: f32) -> f32`
  returns a physical-pixel advance for renderer cursor stepping, spaces, and tabs.

Default process state is native metrics disabled and scale `1.0`. Headless
rendering selects deterministic metrics; non-headless `PaintPass` selects
native metrics for the active platform.

## Rasterized glyph metrics

`RasterizedGlyph::advance_px() -> f32` returns the fractional physical advance
from 1/16-pixel storage when populated, otherwise the integer advance.
`with_subpixel_metrics(advance_px: f32, bearing_x: i16) -> Self` quantizes and
attaches the metrics. `with_advance_q4_and_bearing(advance_q4: u32, bearing_x: i16) -> Self`
attaches an already encoded advance. Generated getters include `get_advance_q4`
and `get_bearing_x`.

Direct GPU and software text renderers use these values for pen advancement,
italic/overhanging bearings, spaces, and tabs. Wrapping, ellipsis, and clipping
control overflow; renderers do not shrink line advances to fit a narrow box.
Glyph-atlas ASCII/digit cache hits validate the slot against the live entry
length, and digit pre-warming stops when an eviction invalidates the batch.

## Target behavior

- macOS, iOS, and watchOS use CoreText for native glyph/cluster metrics.
- Windows rasterizes glyphs through Win32 GDI (`GetGlyphOutlineW`) and also
  lazily initializes a separate thread-local DirectWrite factory; the glyph
  rasterization path does not consume that factory.
- Linux and Android use dynamically loaded FreeType.
- wasm32 uses Web Canvas glyph strips and readback/upload batching.
- Other targets can register `register_external_glyph_rasterizer`; without a
  native provider, deterministic glyph and measurement fallbacks remain valid.

Public deterministic helpers `rasterize_unicode_deterministic`,
`rasterize_cluster_deterministic`, and `rasterize_emoji_deterministic` return
`RasterizedGlyph` directly. Native helpers are fallible:
`rasterize_native_glyph` and `rasterize_native_cluster` return
`Option<RasterizedGlyph>`, `rasterize_native_glyph_into` returns
`Option<(u32, u32, u32)>`, and `rasterize_native_glyph_batch` returns
`Vec<Option<RasterizedGlyph>>` aligned with the input keys. A missing native
glyph is not an empty success.

## Layout and rendering integration

- Native mode bypasses the ASCII SIMD measurement fast path so OS advances are
  authoritative (`core/src/layout/parallel/fn.rs:155`).
- Parallel layout propagates native mode and scale into each worker
  (`core/src/layout/parallel/impl.rs:1606-1617`).
- Text-size cache keys include native mode and quantized scale
  (`core/src/layout/cache/impl.rs:670`).
- `PaintPass` chooses native versus deterministic metrics from the active
  platform (`core/src/render/pipeline/impl.rs:1218`).
- Hardware and software renderers share fractional advances and bearings
  (`core/src/render/gpu/fn.rs:5954-5997`,
  `core/src/render/software/impl.rs:3621-3624`).

## Verification

Focused checks to run (not rerun during this documentation reconciliation):

```sh
cargo test -p euv-core --lib native_text_metrics_single_source_matches_rasterized_advances_for_mixed_cjk_latin_symbols
cargo test -p euv-core --lib layout_native_text_metrics_allocates_exact_non_overlapping_boxes_for_mixed_inline_runs
cargo test -p euv-core --lib text_size_cache_wrap_epsilon_boundary_never_poisons_narrower_wrap_height
cargo test -p euv-core --lib mixed_cjk_latin_symbols_hardware_and_software_renderers_zero_glyph_overlap_and_zero_fit_crush
cargo test -p euv-core --lib paint_pass_and_renderers_clip_text_overflow_clip_without_sibling_bleed
cargo test -p euv-core --lib software_and_hardware_renderers_tab_advance_parity_on_mixed_non_ascii_text
```

Source evidence: `core/src/font/system/fn.rs:4612`, `:4621`, `:4633`, `:4651`,
`:4675`, `:4900`, `:4973`, `:5060`; `core/src/font/glyph/impl.rs:241`, `:263`,
`:293`; tests in `core/tests/font/fn.rs:1018`, `core/tests/layout/fn.rs:3366`,
`:3433`, and `core/tests/render/fn.rs:9639`, `:9833`, `:9922`.

API evidence: `core/src/font/glyph/impl.rs:43`, `:66`, `:93`, `:122`;
`core/src/render/pipeline/impl.rs:15`, `:147`, `:179`;
`core/src/render/software/impl.rs:1553`;
`core/src/render/hardware/impl.rs:1206`;
`core/src/font/system/const.rs:5-6`;
`core/src/font/system/fn.rs:170`, `:304`, `:334`, `:550`, `:639`, `:702`,
`:780`, `:2778-2795`.
