# Fonts, glyph metrics, and native text measurement

Source baseline: `euv` `313a8420fd492b6f8ded6ea708192f53ad5b3fd9` / `0.78.8` (`RasterizedGlyph::set_subpixel_metrics` synced to `0.78.8`; font pipeline catalog originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).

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
- `ExternalClusterRasterizerFn = fn(&str, f32, TextStyle) -> Option<RasterizedGlyph>`: process-wide host callback for native grapheme-cluster rasterization.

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
`set_subpixel_metrics(&mut self, advance_px: f32, bearing_x: i16) -> &mut Self`
quantizes and attaches the metrics, while generated `set_advance_q4`,
`set_bearing_x`, and `set_baseline_y` setters configure encoded fields directly
(redundant `with_*` builders were removed in `0.78.8`). Generated getters
include `get_advance_q4` and `get_bearing_x`.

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
- Linux and Android use dynamically loaded FreeType. Fixed-strike color emoji bitmaps are decoded and scaled into straight RGBA8; Android can also use the generated JNI cluster bridge.
- wasm32 uses Web Canvas glyph strips and readback/upload batching, including cluster rasterization.
- Other targets can register `register_external_glyph_rasterizer` or `register_external_cluster_rasterizer`; without a native provider, deterministic glyph, cluster, and emoji fallbacks remain valid.
- `should_accept_native_glyph_bitmap(key, width, height, buffer_len)` rejects monochrome outlines for default color-emoji scalars; a missing native color glyph is not treated as a valid empty success.

Public deterministic helpers `rasterize_unicode_deterministic`,
`rasterize_cluster_deterministic`, and `rasterize_emoji_deterministic` return
`RasterizedGlyph` directly. Native helpers are fallible:
`rasterize_native_glyph` and `rasterize_native_cluster` return
`Option<RasterizedGlyph>`, `rasterize_native_glyph_into` returns
`Option<(u32, u32, u32)>`, and `rasterize_native_glyph_batch` returns
`Vec<Option<RasterizedGlyph>>` aligned with the input keys. A missing native
glyph is not an empty success.

## Color emoji and external rasterizers

`rasterize_native_cluster(cluster, physical_size, style)` first invokes the registered external cluster callback, then uses CoreText on Apple targets, Web Canvas on `wasm32`, or native glyph/color-emoji fallback on other targets. `rasterize_emoji_deterministic(cluster, physical_size)` always returns a straight RGBA8 deterministic emblem.

- `register_external_cluster_rasterizer(Option<ExternalClusterRasterizerFn>)` installs or clears the process-wide cluster hook. The callback receives an extended grapheme cluster, physical pixel size, and `TextStyle`; return `None` to decline and continue through built-in providers.
- `register_external_glyph_rasterizer(fn(GlyphKey) -> Option<RasterizedGlyph>)` installs the older single-glyph hook. It cannot be cleared with `None`; register a function that always returns `None` if a no-op replacement is required.
- `scale_rgba_bitmap_bilinear(src, src_dims, dst_dims, dst)` resamples straight RGBA8 with premultiplied-alpha edge handling and overwrites `dst`.
- `decode_and_scale_freetype_color_strike(src_slice, (width, height, pitch), size_px, dst)` converts a FreeType BGRA strike into padded straight RGBA8 and returns `(out_w, out_h, advance, advance_q4, bearing_x)`.

Source-checked callback shape (not compiled as a standalone crate):

```rust
use euv::{ExternalClusterRasterizerFn, RasterizedGlyph, TextStyle};

fn host_cluster(_cluster: &str, _physical_size: f32, _style: TextStyle) -> Option<RasterizedGlyph> {
    None
}

fn install_host_cluster() {
    let callback: ExternalClusterRasterizerFn = host_cluster;
    euv::register_external_cluster_rasterizer(Some(callback));
}

fn clear_host_cluster() {
    euv::register_external_cluster_rasterizer(None);
}
```

Evidence: `core/src/font/system/{fn,type}.rs`; focused tests are `scale_rgba_bitmap_bilinear_resamples_emoji_strikes_and_handles_empty_bounds`, `external_cluster_rasterizer_hook_and_input_state_preserve_verbatim_emoji`, and the Linux-only `linux_freetype_color_emoji_and_cluster_rasterization_smoke` in `core/tests/font/fn.rs`.

## Layout and rendering integration

- Native mode bypasses the ASCII SIMD measurement fast path so OS advances are
  authoritative (`core/src/layout/parallel/fn.rs`).
- Parallel layout propagates native mode and scale into each worker
  (`core/src/layout/parallel/impl.rs`).
- Text-size cache keys include native mode and quantized scale
  (`core/src/layout/cache/impl.rs`).
- `PaintPass` chooses native versus deterministic metrics from the active
  platform (`core/src/render/pipeline/impl.rs`).
- Hardware and software renderers share fractional advances and bearings
  (`core/src/render/gpu/fn.rs`, `core/src/render/software/impl.rs`).

## Verification

Focused checks:

```sh
cargo test -p euv-core --lib native_text_metrics_single_source_matches_rasterized_advances_for_mixed_cjk_latin_symbols
cargo test -p euv-core --lib layout_native_text_metrics_allocates_exact_non_overlapping_boxes_for_mixed_inline_runs
cargo test -p euv-core --lib text_size_cache_wrap_epsilon_boundary_never_poisons_narrower_wrap_height
cargo test -p euv-core --lib mixed_cjk_latin_symbols_hardware_and_software_renderers_zero_glyph_overlap_and_zero_fit_crush
cargo test -p euv-core --lib paint_pass_and_renderers_clip_text_overflow_clip_without_sibling_bleed
cargo test -p euv-core --lib software_and_hardware_renderers_tab_advance_parity_on_mixed_non_ascii_text
cargo test -p euv-core --lib scale_rgba_bitmap_bilinear_resamples_emoji_strikes_and_handles_empty_bounds
cargo test -p euv-core --lib external_cluster_rasterizer_hook_and_input_state_preserve_verbatim_emoji
cargo test -p euv-core --lib tests::resource::
```

Source evidence: `core/src/font/system/fn.rs` (`with_native_text_metrics`, `measure_effective_*`, `register_external_*`, `rasterize_native_*`, `rasterize_emoji_deterministic`, `scale_rgba_bitmap_bilinear`, `decode_and_scale_freetype_color_strike`); `core/src/font/system/type.rs` (`ExternalClusterRasterizerFn`); `core/src/font/glyph/impl.rs` (`RasterizedGlyph` metrics); `core/src/render/pipeline/impl.rs` (`PaintPass` metric selection); `core/src/render/software/impl.rs` and `core/src/render/hardware/impl.rs` (fractional advances and bearings); tests in `core/tests/font/fn.rs`, `core/tests/layout/fn.rs`, and `core/tests/render/fn.rs`.
