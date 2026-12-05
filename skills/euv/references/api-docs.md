Source: `docs/src/` at `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` / `0.57.0`.
Curated public-API inventory, not an exhaustive rustdoc dump. Module headings
are source paths; their public items are glob-re-exported at the crate root.
Names were checked in source; CLI examples were source-checked but not executed.
Cfg-gated availability and runtime behavior require compiler/device verification.

The docs crate combines a native viewer, static-site generator, and
multi-locale WASM site builder that emits no external `.js`/`.css` assets
(inline WASM glue is still JavaScript).


## Current architecture and minimal usage

`euv-docs` is a native viewer plus static HTML/SVG generator and multi-locale
WASM site builder with no external `.js`/`.css` assets. `codec` handles
compressed documentation bundles; `bundle` (non-wasm host) provides compressed
multi-locale site output.

- `DocSiteConfig` and locale configuration live in `model/struct.rs`.
- `load_site_config(src_dir)` reads site configuration and returns `Option<DocSiteConfig>`; parser APIs load locale
  trees and catalogs.
- `build_multilocale_wasm_site(...)` builds the multi-locale WASM site;
  `build_docs_bundle(...)` remains the static/bundle entry point.

```sh
cargo run -p euv-docs -- docs/docs/en --out dist/docs
cargo run -p euv-docs -- docs/docs/en --out dist/docs --static-html
cargo run -p euv-docs -- --headless
```

`SRC_DIR` may be positional. `--generate` is also supported and can consume
`SRC_DIR` and `OUT_DIR` positionally; `--out` remains the explicit output flag.
`bundle` is host-only
(`#[cfg(not(target_arch = "wasm32"))]`); codec/model/parser/generator/viewer are
re-exported on every target.

### codec

`PackedSiteBundle` / `PackedPageBody` are the compressed documentation bundle
format. Public functions are `compress_docs_bytes`, `decompress_docs_bytes`,
`pack_site_bundle`, and `unpack_site_bundle`; `CODEC_MAGIC`, `CODEC_VERSION`,
and `CODEC_WINDOW_SIZE` describe the format. Decode failures use
`DocsCodecError`.

### bundle

Host-only (`#[cfg(not(target_arch = "wasm32"))]`) multi-locale WASM site
builder. `build_multilocale_wasm_site(src_dir, out_dir, release, single_locale)`
produces the site with no external `.js`/`.css` assets;
`render_wasm_locale_shell_html` and `transform_wasm_glue_inline` are public
generation helpers.

### generator
- (fn) pub fn build_docs_bundle( src_dir: &Path, out_dir: &Path, options: &DocsBuildOptions, ) -> io::Result<GeneratedSiteReport> {
- (fn) pub fn generate_static_docs(site: &DocSite, out_dir: &Path) -> io::Result<GeneratedSiteReport> {
- (fn) pub fn generate_static_docs_with_options( site: &DocSite, out_dir: &Path, options: &DocsBuildOptions, ) -> io::Result<GeneratedSiteReport> {
- (fn) pub fn render_page_html(site: &DocSite, page: &DocPage, generated_at: &str) -> String {
- (mod) pub use {r#fn::*, r#struct::*};
- (struct) pub struct GeneratedSiteReport {
- (struct) pub struct DocsBuildOptions {

### crate root
- (lib) #[cfg(not(target_arch = "wasm32"))] pub use bundle::*;
- (lib) pub use {codec::*, generator::*, model::*, parser::*, viewer::*};

### model
- (const) pub const DEFAULT_DOC_TITLE: &str = "Untitled Document";
- (const) pub const DOCS_SITE_TITLE: &str = "Euv Documentation";
- (const) pub const DOCS_SITE_TAGLINE: &str = "Cross-platform native Rust UI framework across Web, Android, iOS, iPadOS, macOS, Windows, and Linux.";
- (enum) pub enum DocBlock {
- (impl) pub fn search(&self, query: &str) -> Vec<&DocPage> {
- (impl) pub fn find_by_route(&self, route: &str) -> Option<&DocPage> {
- (impl) pub fn search_entries(&self) -> Vec<SearchIndexEntry> {
- (impl) pub fn matches_query(&self, needle: &str) -> bool {
- (mod) pub use {r#const::*, r#enum::*, r#struct::*};
- (struct) pub struct DocFooterItem {
- (struct) pub struct DocNavbarItem {
- (struct) pub struct DocHomeAction {
- (struct) pub struct DocHomeStat {
- (struct) pub struct DocHomeFeature {
- (struct) pub struct DocSiteFrontmatter {
- (struct) pub struct DocSiteConfig {
- (struct) pub struct DocLocaleConfig {
- (struct) pub struct DocDirFrontmatter {
- (struct) pub struct DocFrontmatter {
- (struct) pub struct DocCatalogNode {
- (struct) pub struct DocTocTreeNode {
- (struct) pub struct DocsCatalogArtifact {
- (struct) pub struct SearchIndexEntry {
- (struct) pub struct DocTocItem {
- (struct) pub struct DocPage {
- (struct) pub struct DocSite {

### parser
- (fn) pub fn parse_markdown_page(route: &str, default_section: &str, raw: &str) -> DocPage {
- (fn) pub fn unique_locales(locales: &[DocLocaleConfig]) -> Vec<DocLocaleConfig> {
- (fn) pub fn load_site_config(src_dir: &Path) -> Option<DocSiteConfig> {
- (fn) pub fn load_locale_site( src_dir: &Path, config_spec: &DocSiteConfig, locale: &DocLocaleConfig, exclude_dir: Option<&Path>, ) -> io::Result<DocSite> {
- (fn) pub fn load_doc_site(root_dir: &Path) -> io::Result<DocSite> {
- (fn) pub fn load_doc_site_with_options( root_dir: &Path, title_override: Option<&str>, ) -> io::Result<DocSite> {
- (mod) pub use r#fn::*;

### viewer
- (const) pub const DOCS_WINDOW_TITLE: &str = "Euv Documentation Viewer";
- (const) pub const DOCS_WINDOW_WIDTH: u32 = 1200;
- (const) pub const DOCS_WINDOW_HEIGHT: u32 = 800;
- (const) pub const DOCS_FLAG_HEADLESS: &str = "--headless";
- (const) pub const DOCS_FLAG_GENERATE: &str = "--generate";
- (const) pub const DOCS_FLAG_INTERACTIVE: &str = "--interactive";
- (fn) pub fn mount_docs_viewer( site: &DocSite, active_route: Signal<String>, search_query: Signal<String>, tokens: ThemeTokens, ) -> NodeId {
- (fn) pub fn mount_doc_page(page: &DocPage, tokens: ThemeTokens) -> NodeId {
- (fn) pub fn render_docs_smoke(site: &DocSite, headless: bool) -> Result<FrameStats, PlatformError> {
- (fn) pub fn render_docs_app( site: &DocSite, headless: bool, interactive: bool, ) -> Result<FrameStats, PlatformError> {
- (mod) pub use {r#const::*, r#fn::*, r#struct::*};

Additional public viewer entry points include `DocsViewerState`,
`mount_docs_viewer_with_state`, `mount_doc_page_with_context`,
`mount_docs_catalog`, `mount_docs_footer`, `build_locale_switch_url`,
`normalize_docs_history_target`, `apply_docs_history_navigation`,
`parse_catalog_artifacts_json`, `format_catalog_bytes`, `format_catalog_utc`,
`docs_default_render_config`, `boot_wasm_docs_bundle`, and
`boot_wasm_docs_compressed_bundle`.

