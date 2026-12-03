Source: `docs/src/` at `cac868b59e1e540ffd4ca1eb53dd58764ef3571c` / `0.50.0`.
Curated public-API inventory, not an exhaustive rustdoc dump. Names were checked
in source; cfg-gated signatures and runtime behavior require compiler/device verification.

The docs crate combines a native viewer, static-site generator, and
multi-locale zero-JS/zero-CSS WASM builder (details below).


## Current architecture and minimal usage

`euv-docs` is a native viewer plus static HTML/SVG generator and multi-locale
zero-JS/zero-CSS WASM site builder. `codec` handles compressed documentation
bundles; `bundle` (non-wasm host) provides compressed multi-locale site output.

- `DocSiteConfig` and locale configuration live in `model/struct.rs`.
- `load_site_config(src_dir)` reads site configuration; parser APIs load locale
  trees and catalogs.
- `build_multilocale_wasm_site(...)` builds the multi-locale WASM site;
  `build_docs_bundle(...)` remains the static/bundle entry point.

```sh
cargo run -p euv-docs -- docs/docs/en --out dist/docs
cargo run -p euv-docs -- docs/docs/en --out dist/docs --static-html
cargo run -p euv-docs -- --headless
```

`SRC_DIR` may be positional. `--generate` remains supported as a legacy entry
point and can consume `SRC_DIR` and `OUT_DIR` positionally; `--out` remains the
explicit output flag. `bundle` is host-only
(`#[cfg(not(target_arch = "wasm32"))]`); codec/model/parser/generator/viewer are
re-exported on every target.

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
- (struct) pub struct DocSiteFrontmatter {
- (struct) pub struct DocFrontmatter {
- (struct) pub struct SearchIndexEntry {
- (struct) pub struct DocTocItem {
- (struct) pub struct DocPage {
- (struct) pub struct DocSite {

### parser
- (fn) pub fn parse_markdown_page(route: &str, default_section: &str, raw: &str) -> DocPage {
- (fn) pub fn load_doc_site(root_dir: &Path) -> io::Result<DocSite> {
- (fn) pub fn load_doc_site_with_options( root_dir: &Path, title_override: Option<&str>, ) -> io::Result<DocSite> {
- (mod) pub use r#fn::*;

### viewer
- (const) pub const DOCS_WINDOW_TITLE: &str = "euv Documentation Viewer";
- (const) pub const DOCS_WINDOW_WIDTH: u32 = 1200;
- (const) pub const DOCS_WINDOW_HEIGHT: u32 = 800;
- (const) pub const DOCS_FLAG_HEADLESS: &str = "--headless";
- (const) pub const DOCS_FLAG_GENERATE: &str = "--generate";
- (const) pub const DOCS_FLAG_INTERACTIVE: &str = "--interactive";
- (fn) pub fn mount_docs_viewer( site: &DocSite, active_route: Signal<String>, search_query: Signal<String>, tokens: ThemeTokens, ) -> NodeId {
- (fn) pub fn mount_doc_page(page: &DocPage, tokens: ThemeTokens) -> NodeId {
- (fn) pub fn render_docs_smoke(site: &DocSite, headless: bool) -> Result<FrameStats, PlatformError> {
- (fn) pub fn render_docs_app( site: &DocSite, headless: bool, interactive: bool, ) -> Result<FrameStats, PlatformError> {
- (mod) pub use {r#const::*, r#fn::*};

