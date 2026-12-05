Source: `cli/src/` at `e53efbb2652b2c88865327645b8037aafa9ebbbb` / `0.53.0`.
Curated public-API inventory, not an exhaustive rustdoc dump. Module headings
are source paths; their public items are glob-re-exported at the crate root.
Names were checked in source; cfg-gated signatures and runtime behavior require compiler/device verification.

The current 14-command and 48/38/36-target model is documented below.


## Commands and target model

Top-level `Commands` (14): `run`, `dev`, `docs`, `build`, `check`, `fmt`,
`doctor`, `new`, `targets`, `clean`, `completions`, `inspect`, `update`,
`blender`. Clap also provides the built-in `help` command.

`TargetArg` has **48 variants/selectors**: 38 explicit target selectors,
nine expanding groups (`desktop`, `mobile`, `apple`, `terminal`,
`harmony-all`, `wearables`, `miniapps`, `quickapps`, `all`), and the
host alias `native`. `euv targets --json` returns the 38 concrete targets,
including `ios-sim` and `ipad-sim`.
`euv build --all --plan` / `--target all --plan` prints 36 production plans,
excluding `ios-sim` and `ipad-sim` while retaining `wearable` and `harmony-pc`.
Use repeatable/comma-separated `--target`; `--plan` does not execute. These
counts differ from the 13 `PlatformKind` production values.

`euv dev` supports `--hot-ota` and `--watch-ota`; it builds before swapping.

## Hyperlane v1 update API

`UpdateAction` has 14 subcommands: `serve`, `stage`, `publish`, `rollback`,
`status`, `push`, `watch`, `init`, `keygen`, `build`, `dev`, `verify`, `diff`,
`gc`. Shared `ReleaseManifest` / pin / rollback contracts cover
`DeliveryChannelMode::{WasmComponent, DeclarativeData}` with default tracks
`abi-v1-wasm` / `abi-v1-data`.

Minimal local sequence (paths/keys are placeholders):

```sh
euv update init --store .euv-update --project demo --channel dev
euv update keygen --json
euv update push --store .euv-update --project demo --channel dev --file ui.json --signing-key-env EUV_UPDATE_KEY
euv update verify --store .euv-update --project demo --channel dev --signing-key-env EUV_UPDATE_KEY
euv update serve --store .euv-update --host 127.0.0.1 --port 8787 --plan
```

Omit `--plan` to bind the HTTP+SSE server. Prefer `--signing-key-env` over
literal secrets. Device delivery, proxy auth, and rollback require
platform-level verification.

## Blender asset pipeline

`BlenderAction` has seven subcommands: `doctor`, `inspect`, `import`, `bake`,
`watch`, `live-sync`, and `addon-install`. The pipeline inspects `.blend`,
`.glb`, `.gltf`, `.obj`, and `.euv3d`; imports through headless Blender when
needed; bakes 64-byte-aligned `.euv3d` packages with QEM LODs, meshlets, and
BVH4; and serves Live-Link deltas/assets over HTTP+SSE.

```sh
euv blender doctor
euv blender inspect assets/scene.glb --json
euv blender import assets/scene.blend --out dist/scene --bake --lods 3 --meshlets --bvh4
euv blender bake assets/scene.glb --out dist/scene.euv3d --lods 3
euv blender live-sync --host 127.0.0.1 --port 9877
euv blender addon-install --print
```

`--plan` on `import`/`bake` prints the intended work without executing. Real
Blender execution, GPU upload, and device Live-Link require target/device
verification. See [Blender API](api-blender.md).

## Additional public API

`cli/src/lib.rs` glob-re-exports public items from the source modules `args`,
`blender`, `builder`, `command`, `config`, `dx`, `fmt`, `hot`, `platform`, and
feature-gated `update_server`. `TargetArg`, `Commands`,
`UpdateAction`, `BlenderAction`, `Cli`, `TargetSpec`, `BuildPlan`, build/check
resolution, config loading, diagnostics/formatting, Blender inspection/bake/
Live-Link, and the Hyperlane server API are public.
Feature-gated items require the corresponding Cargo feature; `update-server`
is enabled by `default`. Consult `cli/Cargo.toml` and compiler output rather
than assuming availability with `--no-default-features`.

### args
- (enum) pub enum TargetArg {
- (enum) pub enum HarmonyFormFactorArg {
- (enum) pub enum RenderArg {
- (enum) pub enum DevTargetArg {
- (enum) pub enum ProjectTemplateArg {
- (enum) pub enum ShellKindArg {
- (enum) pub enum DocsAction {
- (enum) pub enum UpdateAction {
- (enum) pub enum BlenderAction {
- (enum) pub enum Commands {
- (impl) pub const fn to_render_mode(self) -> RenderMode {
- (impl) pub const fn as_flag(self) -> &'static str {
- (mod) pub use {r#enum::*, r#struct::*};
- (struct) pub struct Cli {
- (struct) pub struct DocsBuildArgs {
- (struct) pub struct ServerBindArgs {

### command
- (fn) pub fn execute_cli(cli: &Cli) -> io::Result<String> {
- (fn) pub fn collect_doctor_report() -> DoctorReport {
- (fn) pub fn resolve_check_steps(target: TargetArg, package: Option<&str>) -> Vec<BuildStep> {
- (fn) pub fn resolve_run_step( target: TargetArg, render: RenderArg, release: bool, package: Option<&str>, ) -> BuildStep {
- (fn) pub fn scaffold_project(parent_dir: &Path, name: &str) -> io::Result<ScaffoldReport> {
- (fn) pub fn package_zero_js_web_bundle(out_dir: &Path, title: &str) -> io::Result<PathBuf> {
- (fn) pub fn format_doctor_report(report: &DoctorReport) -> String {
- (mod) pub use {r#fn::*, r#struct::*};
- (struct) pub struct TargetReadiness {
- (struct) pub struct DoctorReport {
- (struct) pub struct ScaffoldReport {

### hot
- (const) pub const HMR_ENDPOINT: &str = "/__euv_hmr";
- (const) pub const OTA_MANIFEST_ENDPOINT: &str = "/__euv_ota/manifest.json";
- (const) pub const OTA_MODULE_ENDPOINT: &str = "/__euv_ota/module.wasm";
- (const) pub const DEV_STATUS_ENDPOINT: &str = "/__euv_status";
- (const) pub const OTA_DEV_SIGNING_KEY: &str = "euv-dev-ota-key-2026";
- (const) pub const OTA_SLOT_DEV: &str = "euv-dev-hot-slot";
- (const) pub const DEFAULT_DEV_HOST: &str = "127.0.0.1";
- (const) pub const DEFAULT_DOCS_OUT_DIR: &str = "dist/docs";
- (enum) pub enum HmrEventKind {
- (fn) pub fn build_docs_site( src_dir: &Path, out_dir: &Path, options: &DocsBuildOptions, ) -> io::Result<GeneratedSiteReport> {
- (fn) pub fn build_dev_ota_state( version: u64, title: &str, changed_files: Vec<String>, ) -> OtaBundleState {
- (fn) pub fn inject_dev_hmr_into_html(html: &str, hmr_endpoint: &str) -> String {
- (fn) pub fn start_dev_server(config: DevServerConfig) -> io::Result<DevServerHandle> {
- (fn) pub fn start_dev_server_with_hook( config: DevServerConfig, rebuild_hook: Option<DevRebuildHook>, ) -> io::Result<DevServerHandle> {
- (fn) pub fn run_dev_blocking(config: DevServerConfig) -> io::Result<DevServerReport> {
- (fn) pub fn mime_type_for_path(path: &Path) -> &'static str {
- (impl) pub fn is_empty(&self) -> bool {
- (impl) pub fn all_paths(&self) -> Vec<String> {
- (impl) pub fn scan(root: &Path, allowed_exts: &[&str]) -> io::Result<Self> {
- (impl) pub fn scan_excluding( root: &Path, allowed_exts: &[&str], exclude_dir: Option<&Path>, ) -> io::Result<Self> {
- (impl) pub fn diff(&self, next: &Self) -> FileChangeSet {
- (impl) pub fn new(initial_ota: OtaBundleState) -> Self {
- (impl) pub fn revision(&self) -> u64 {
- (impl) pub fn publish(&self, kind: HmrEventKind, message: String, changed_files: Vec<String>) -> u64 {
- (impl) pub fn set_ota_state(&self, next_state: OtaBundleState) {
- (impl) pub fn current_event(&self) -> Option<HmrEvent> {
- (impl) pub fn ota_snapshot(&self) -> Option<OtaBundleState> {
- (impl) pub fn stop(&self) {
- (impl) pub fn is_running(&self) -> bool {
- (impl) pub fn address(&self) -> SocketAddr {
- (impl) pub fn url(&self) -> String {
- (impl) pub fn revision(&self) -> u64 {
- (impl) pub fn report(&self) -> DevServerReport {
- (impl) pub fn shutdown(&mut self) {
- (mod) pub use {r#const::*, r#enum::*, r#fn::*, r#struct::*, r#type::*};
- (struct) pub struct FileStamp {
- (struct) pub struct WatchSnapshot {
- (struct) pub struct FileChangeSet {
- (struct) pub struct OtaManifest {
- (struct) pub struct OtaBundleState {
- (struct) pub struct HmrEvent {
- (struct) pub struct DevServerConfig {
- (struct) pub struct DevServerReport {
- (struct) pub struct HmrHub {
- (struct) pub struct DevServerHandle {
- (struct) pub struct DebouncedWatcher {
- (struct) pub struct BuildBeforeSwapController {

### crate root
- (lib) pub use {args::*, blender::*, builder::*, command::*, config::*, dx::*, fmt::*, hot::*, platform::*, update_server::*};

### platform
- (const) pub const TRIPLE_WEB: &str = "wasm32-unknown-unknown";
- (const) pub const TRIPLE_ANDROID: &str = "aarch64-linux-android";
- (const) pub const TRIPLE_IOS: &str = "aarch64-apple-ios";
- (const) pub const TRIPLE_MACOS: &str = "aarch64-apple-darwin";
- (const) pub const TRIPLE_MACOS_X64: &str = "x86_64-apple-darwin";
- (const) pub const TRIPLE_WINDOWS: &str = "x86_64-pc-windows-msvc";
- (const) pub const TRIPLE_WINDOWS_ARM64: &str = "aarch64-pc-windows-msvc";
- (const) pub const TRIPLE_LINUX: &str = "x86_64-unknown-linux-gnu";
- (const) pub const TRIPLE_LINUX_ARM64: &str = "aarch64-unknown-linux-gnu";
- (const) pub const TRIPLE_IOS_SIM: &str = "aarch64-apple-ios-sim";
- (const) pub const TRIPLE_WATCHOS: &str = "aarch64-apple-watchos";
- (const) pub const TRIPLE_HARMONY: &str = "aarch64-unknown-linux-ohos";
- (const) pub const TRIPLE_VELA: &str = "aarch64-unknown-linux-musl";
- (fn) pub const fn host_native_target() -> TargetArg {
- (fn) pub const fn target_triple_for_host(target: TargetArg) -> &'static str {
- (fn) pub fn resolve_target_specs(target: TargetArg) -> Vec<TargetSpec> {
- (fn) pub fn spec_for_platform(target: TargetArg) -> TargetSpec {
- (fn) pub fn resolve_build_plans(target: TargetArg, render: RenderArg, release: bool) -> Vec<BuildPlan> {
- (fn) pub fn resolve_production_targets() -> Vec<TargetArg> {
- (fn) pub fn resolve_all_concrete_targets() -> Vec<TargetArg> {
- (fn) pub fn expand_target_arg(target: TargetArg) -> Vec<TargetArg> {
- (fn) pub fn resolve_target_specs_many(targets: &[TargetArg]) -> Vec<TargetSpec> {
- (mod) pub use {r#const::*, r#enum::*, r#fn::*, r#struct::*};
- (struct) pub struct TargetSpec {
- (struct) pub struct BuildStep {
- (struct) pub struct BuildPlan {

