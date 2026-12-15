# `euv-docs` public API

Source: `docs/src/` at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.
Curated public-API inventory, not an exhaustive rustdoc dump. Names and
signatures were checked in source; examples are not compiled as standalone
crates. Check the actual site builder version before interpreting a generated
artifact. A valid bundle is not evidence of browser or device behavior.

The crate combines a native viewer, static HTML/SVG generator, compressed
documentation bundle codec, and multi-locale WASM site builder. Generated sites
have no external `.js`/`.css` assets; the WASM shell still contains inline
JavaScript glue.

## CLI and minimal usage

```sh
cargo run -p euv-docs -- docs/docs/en --out dist/docs --static-html
cargo run -p euv-docs -- docs/docs/en --out dist/docs --static-html --title "Euv"
cargo run -p euv-docs -- --headless
cargo run -p euv-docs -- --generate docs/docs/en dist/docs
```

The source directory may be positional. `--generate` also accepts source and output
positionally; `--out` remains the explicit output flag. The standalone binary
defaults to source `docs/docs/en`, output `dist/docs`, and
`release_mode = true`; `--debug` flips it. `--locale <dir|prefix|lang|label>`
filters multi-locale builds, and `--static-html` forces the single-locale
static generator.

The `euv docs` wrapper defaults differently: source is the current directory,
`--release` defaults to `false`, and multi-locale WASM output requires `--wasm`.
See [CLI](api-cli.md).

A minimal library flow (not compiled as a standalone example):

```rust
use euv_docs::{DocsBuildOptions, generate_static_docs_with_options, load_doc_site};

fn main() -> std::io::Result<()> {
    let site = load_doc_site(std::path::Path::new("docs/docs/en"))?;
    let mut options = DocsBuildOptions::default();
    options.set_clean_urls(true);
    let report = generate_static_docs_with_options(
        &site,
        std::path::Path::new("dist/docs"),
        &options,
    )?;
    println!("{}", report.get_page_count());
    Ok(())
}
```

## Crate root and cfg gates

`bundle` is available on non-`wasm32` targets and in test builds
(`#[cfg(any(test, not(target_arch = "wasm32")))]`);
`codec`, `command`, `generator`, `model`, `parser`, and `viewer` are re-exported on every target. The wasm32 binary entry point is an empty stub.

## `codec`

- `PackedSiteBundle` pairs plaintext shell JSON with compressed page bodies;
  `PackedPageBody` stores Markdown plus fallback structured blocks.
- `compress_docs_bytes(&[u8]) -> Vec<u8>` and
  `decompress_docs_bytes(&[u8]) -> Result<Vec<u8>, DocsCodecError>`.
- `pack_site_bundle(&DocSite) -> Result<PackedSiteBundle, DocsCodecError>` and
  `unpack_site_bundle(&str, &[u8]) -> Result<DocSite, DocsCodecError>`.
- Format constants: `CODEC_MAGIC = *b"EUVZ"`, `CODEC_VERSION = 1`,
  `CODEC_WINDOW_SIZE = 1 << 20`.
- `DocsCodecError` covers bad magic/version, truncation, invalid Huffman data,
  invalid symbols/distances, length mismatch, page-count mismatch, and invalid
  JSON payloads.

## `command`

- `build_docs_command_entries(pages: &[DocPage]) -> (Vec<String>, Vec<String>, usize, usize)` returns `(items, routes, toggle_idx, scheme_idx)`. It skips pages without readable content, then appends the built-in theme-mode and next-scheme actions.
- `docs_command_next_selection(indices: &[usize], selected: Option<usize>, key: KeyCode) -> Option<usize>` handles `ArrowDown`, `Tab`, `ArrowUp`, `Home`, and `End`; vertical/Tab navigation wraps, Home/End jump to the bounds, and empty input or unsupported keys return `None`.
- `docs_command_resolve_enter(indices: &[usize], selected: Option<usize>) -> Option<usize>` keeps a visible selection or falls back to the first visible item.

These helpers are pure model/navigation logic exported from `docs/src/command/fn.rs`; they do not mount UI or perform I/O.

## `bundle` (native and test builds)

- `build_multilocale_wasm_site(src_dir: &Path, out_dir: &Path, release: bool,
  single_locale: Option<&str>) -> io::Result<GeneratedSiteReport>`.
- `render_wasm_locale_shell_html(lang, title, description, inline_glue,
  wasm_file) -> String`.
- `render_wasm_locale_shell_html_with_size(lang, title, description,
  inline_glue, wasm_file, wasm_bytes: u64) -> String`.
- `transform_wasm_glue_inline(raw_js: &str, wasm_file: &str) -> String`.

The builder reads `site:`/`locales:` frontmatter from `<src>/README.md` or
`<src>/../README.md`, deduplicates locale directories, copies public assets,
and invokes `wasm-pack build --target web --no-typescript` per locale.

## `generator`

- `build_docs_bundle(src_dir: &Path, out_dir: &Path, options: &DocsBuildOptions)
  -> io::Result<GeneratedSiteReport>`.
- `generate_static_docs(site: &DocSite, out_dir: &Path)
  -> io::Result<GeneratedSiteReport>`.
- `generate_static_docs_with_options(site: &DocSite, out_dir: &Path,
  options: &DocsBuildOptions) -> io::Result<GeneratedSiteReport>`.
- `render_page_html(site: &DocSite, page: &DocPage, generated_at: &str) -> String`.
- `GeneratedSiteReport` exposes `page_count`, `generated_at`, and `index_path`.
- `DocsBuildOptions` controls `title`, `base_url`, `hmr_endpoint`, `assets_root`,
  and `clean_urls`; fluent setters are generated for these fields.

## `model`

Core types are `DocSite`, `DocPage`, `DocBlock`, `DocTocItem`,
`DocTocTreeNode`, `DocCatalogNode`, `SearchIndexEntry`, `DocFrontmatter`,
`DocSiteConfig`, `DocSiteFrontmatter`, `DocLocaleConfig`, `DocNavbarItem`,
`DocFooterItem`, `DocHomeAction`, `DocHomeStat`, `DocHomeFeature`,
`DocDirFrontmatter`, and `DocsCatalogArtifact`.

Useful `DocSite` methods include `search`, `search_hits`, `find_by_route`, `search_entries`,
`find_by_route_or_key`, `catalog_tree`, `resolve_readable_route`,
`catalog_ordered_routes`, `section_ordered_routes_from_tree`,
`section_ordered_routes`, `resolved_lang`, `decode_percent_utf8`, and
`resolve_doc_link`. `search_hits(query, max_snippet_chars)` returns ranked
`(&DocPage, u8, Option<String>)` tuples; `DocPage::{search_rank,matches_query,search_snippet}`
ranks title exact/prefix/substring, route, summary, then body/block matches.
Matching trims and ASCII-lowercases the query; snippets are Unicode-safe and
`max_chars` is clamped to at least 16. `resolve_doc_link(current_route, href)` resolves relative,
root-absolute, README/index, `.md`/`.html`, percent-encoded, parent-segment,
query, and fragment links against the loaded site. `DocTocTreeNode::from_flat`
builds the nested TOC. Public constants include `DEFAULT_DOC_TITLE`,
`DOCS_SITE_TITLE`, `DOCS_SITE_TAGLINE`, `DOCS_OFFICIAL_LOGO_URL`,
`EUV_DOCS_RELEASE_MARKER`, `DOCS_CATALOG_CARD_CLASS`, and
`DOCS_CATALOG_API_PATH = "/api/page-artifacts"`.

`DocSite::section_ordered_routes_from_tree(&self, catalog: &[DocCatalogNode], route: &str) -> Vec<String>`
and `DocSite::section_ordered_routes(&self, route: &str) -> Vec<String>` return
readable routes strictly scoped to the top-level directory owning `route`. Home,
`/directory`, and single-page sections return no cross-directory neighbors.
Directory-index pages retain their final route segment when resolving relative
links and assets; ordinary pages resolve from their parent directory. This
prevents links such as `./getting-started.md` from popping the last segment of a
directory route.

Evidence: `docs/src/model/impl.rs` (`DocSite::search_hits`, `DocPage::{search_rank,matches_query,search_snippet}`, `DocSite::resolve_doc_link`) and `docs/src/command/fn.rs`.

## `parser`

- `parse_markdown_page(route: &str, default_section: &str, raw: &str) -> DocPage`.
- `unique_locales(locales: &[DocLocaleConfig]) -> Vec<DocLocaleConfig>`.
- `load_site_config(src_dir: &Path) -> Option<DocSiteConfig>`.
- `load_locale_site(src_dir: &Path, config_spec: &DocSiteConfig,
  locale: &DocLocaleConfig, exclude_dir: Option<&Path>) -> io::Result<DocSite>`.
- `load_doc_site(root_dir: &Path) -> io::Result<DocSite>`.
- `load_doc_site_with_options(root_dir: &Path, title_override: Option<&str>)
  -> io::Result<DocSite>`.

The loader recursively reads `.md` files, derives canonical routes, applies
frontmatter/sidebar ordering, inherits directory passwords, and skips hidden
or build/cache directories.

## `viewer`

Native entry points:

- `mount_docs_viewer(site: &DocSite, active_route: Signal<String>,
  search_query: Signal<String>, tokens: ThemeTokens) -> NodeId`.
- `mount_doc_page(page: &DocPage, tokens: ThemeTokens) -> NodeId`.
- `render_docs_smoke(site: &DocSite, headless: bool) -> Result<FrameStats, PlatformError>`.
- `render_docs_app(site: &DocSite, headless: bool, interactive: bool)
  -> Result<FrameStats, PlatformError>`.
- `docs_default_render_config(headless: bool) -> RenderConfig`.
- `DocsViewerState::new(...)`, `mount_docs_viewer_with_state`,
  `mount_doc_page_with_context`, `mount_docs_catalog`, and `mount_docs_footer`.
- `DocsViewerState::find_page_fast(&self, route: &str) -> Option<&DocPage>`
  uses the route index with normalized site lookup as fallback.
- `DocsViewerState::has_scoped_sidebar(&self, route: &str) -> bool` reports
  whether the active route has a non-empty scoped sidebar.
- `DocsViewerState::section_ordered_routes(&self, route: &str) -> Vec<String>`
  reuses the cached catalog tree for section-scoped navigation.
- `DocsViewerState::breadcrumb_trail_for_route(&self, route: &str) -> Vec<(String, String)>`
  builds clickable top-bar/article breadcrumb segments from the catalog.
- `DocsViewerState::bottom_nav_items` remains public for legacy consumers, but
  the current viewer does not mount an `EuvBottomNav`; mobile directory access
  uses the header drawer action.
- `DocsViewerState::swipe_routes_with_section_barriers(&self) -> Vec<String>`
  inserts empty-string barriers between top-level projects.
- Locale/history helpers: `build_locale_switch_url`,
  `resolve_locale_switch_href`, `normalize_docs_history_target`, and
  `apply_docs_history_navigation`.
- Catalog helpers: `parse_catalog_artifacts_json`, `format_catalog_bytes`, and
  `format_catalog_utc`.

Evidence: `docs/src/viewer/impl.rs`.

WASM exports include `boot_wasm_docs_bundle`,
`boot_wasm_docs_compressed_bundle`, `wasm_docs_render_route`, pointer, scroll,
keyboard/text-input, resize, safe-area, tick, idle-settle, and frame-demand
functions. `wasm_docs_pointer_event_button` preserves DOM mouse-button values
for context-menu dispatch, and `wasm_docs_cut_selected` cuts focused input text
without invoking OS clipboard writes; the generated WASM wrapper exposes the
matching `euv_docs_pointer_event_button` and `euv_docs_cut_selected` functions.
Public constants include `DOCS_WINDOW_TITLE`, `DOCS_WINDOW_WIDTH = 1200`, `DOCS_WINDOW_HEIGHT = 800`, `DOCS_FLAG_HEADLESS`,
`DOCS_FLAG_GENERATE`, `DOCS_FLAG_INTERACTIVE`, `DOCS_DIRECTORY_ROUTE`, and
`DOCS_BNAV_CATALOG_ROUTE`.

Focused checks:

```sh
cargo test -p euv-docs --lib docs_search_ranks_exact_and_prefix_titles_above_route_summary_and_body
cargo test -p euv-docs --lib docs_viewer_persists_theme_scheme_and_follows_system_color_scheme_across_restart
```
