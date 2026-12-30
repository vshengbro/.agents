# `euv` pitfalls (symptom → cause)

Source baseline: `f73950e31b376cf6d046ee197d734cdd2f6c5d33` / `0.78.7` (crate paths and benchmark counts synced to `0.78.7`; initial catalog captured at `20c2fc9169a8c323ad95b8e59e37413ae94c8b3f` / `0.73.27`).
Names/paths checked against this source tree; runtime behavior requires
target/device verification unless an executed result is explicitly noted.

## Compile errors and current API

| Symptom | Cause / fix |
|---|---|
| `HTML tag \`div\` is not part of native euv \`view!\`` | Use `column`/`row`/`view`/`grid`, `text`, or an `euv-ui` component. The diagnostic is emitted from `macros/src/view/fn.rs`. |
| `view! manages Context automatically` | Write `view! { … }` without a context argument (`ERR_LEGACY_VIEW_CONTEXT`); use `with_context(ctx, ...)` outside the macro when needed. |
| `unknown property` with a "did you mean" list | Property keywords are checked against `KNOWN_VIEW_PROPS`; values are Rust expressions, not CSS strings. |
| `component parameters must be passed as named attributes ...` | A PascalCase struct/type component was invoked positionally; derive `Props` and use `MyComp { prop: value }` (`ERR_COMPONENT_POSITIONAL_ARGS`). |
| `#[derive(Props)] can only be derived on structs with named fields` | `Props` requires named fields; tuple structs/enums cannot carry named props (`ERR_PROPS_NAMED_STRUCT_ONLY`). |
| `unsupported #[prop(...)] option; expected \`custom\` or \`default = <expr>\`` | Field-attribute namespace typo inside a `Props` struct (`ERR_PROPS_UNKNOWN_OPTION`). |
| `unresolved import euv::lombok_macros` | The root re-exports only `euv-core`, `euv-reactive`, `euv-binding`, and `euv-macros` (plus wasm support crates on wasm32); add `lombok-macros` directly. |
| chart/3D crate import not found | There are no standalone chart/engine workspace crates; use `euv_ui::EuvEChart` and root `game` items. |
| component does not mount | Implement `Component` (or use `#[component]`) and construct styles with `Style::default()` / `style!`. |
| `use euv::*` does not bring in `EuvButton` | `euv-ui` is separate and not re-exported by the root; add it and `use euv_ui::*`. |
| unknown `theme-*` feature | `euv-ui` declares no features. Resolve schemes at runtime with `ThemeTokens::resolve`; do not look for `active_feature_scheme()`. |
| `EuvCodeBlock` not found | Import it from the `euv_ui` root; its source module is `ui/src/component/markdown/`. |
| collapsed code block has no expand control | Direct `EuvCodeBlock` use requires `show_collapse_button(true)`; Markdown and Streaming Markdown forward it automatically when collapsed-by-default is set. |
| custom code toolbar action does not appear | Build `EuvCodeBlockAction::{icon,text,icon_text}` and install it with `header_actions`/`header_action`; check `show_fullscreen_button(false)` only when hiding the built-in action. |
| component missing from the module list | `ui/src/component/` has 31 child modules: 30 public modules plus crate-private `html_preview`, including `ai_dynamic`, `chart`, `error_boundary`, `markdown`, `mermaid`, `doc_kit`, `viewport3d`, and `vscode_explorer`. |

## Reactivity and routing

| Symptom | Cause / fix |
|---|---|
| effect re-runs forever | A tracking `get()` inside the effect writes the signal it reads; use `get_untracked()` in handlers and `batch()` for grouped writes. |
| state leaks across routes | The signal was created outside the scope owning the route's nodes; pair `Scope::run` with `scene.with_write(|tree| tree.attach_scope(node, scope), ())` so unmount disposes it. |
| text does not update | A plain `ctx.text(...)` was used instead of `reactive_text` / a closure child; only reactive forms subscribe. |
| 1000-row list stutters | One `Effect` per row; bind the container once with `bind_children`, or use `Selector<K>` for the active row. |
| `SceneTree` or `App` leaks callbacks or FDs after drop | A retained node handler or `on_cleanup` closure captured a strong `SceneHandle` or `Context`, forming an `Rc` cycle (`SceneHandleInner -> SceneTree -> SceneNode -> handler -> SceneHandle`). Use `SceneHandle::downgrade()` (`WeakSceneHandle`) in retained callbacks and drop `App` cleanly so `App::drop` clears `mount_scope`, timers, callbacks, and all live/detached nodes. |
| `use_router` returns the wrong router type | The hook returns the core `Router`; declarative page tables and retention use `EuvRouter`. |
| frozen route loses scroll/focus | Use `PageRetention::Freeze` and mount through `EuvRouterOutlet`; destroying the page or creating a new scope loses retained state. |

## Rendering and platforms

| Symptom | Cause / fix |
|---|---|
| UI is blurry on a HiDPI display | Logical pixels were treated as physical; `WindowConfig::set_size` takes logical px and the renderer applies the scale factor. |
| nothing renders on a non-macOS host | The backend is chosen from `PlatformKind`; verify with `cargo run -p euv-cli -- doctor` and build for the host triple (`cli/src/platform/`). |
| wasm-only code never compiled locally | `core/src/platform/web/` and wasm-specific branches in font/render/game code are `#[cfg(target_arch = "wasm32")]`; `core/src/dynamic/wasm/` is a portable interpreter despite its name. `rust.yml` checks seven targets; `e2e-all.sh` checks eight including OHOS. |
| pixels differ between platforms | Compare `FrameStats::get_frame_hash()` (FNV-1a) from identical `--headless --software` scenes/configs; a differing hash indicates divergence to investigate, not automatically rounding. |
| `can call blocking only when running on the multi-threaded runtime` | Sync bridge called `tokio::task::block_in_place` unconditionally under `Handle::try_current().is_ok()` on a `CurrentThread` runtime. Standardize on `tokio::sync::RwLock` (forbid `std::sync::RwLock`/`std::sync::Mutex`), check `Handle::runtime_flavor() == RuntimeFlavor::MultiThread`, and fall back to yielding `try_read`/`try_write` on `CurrentThread`; see [crash-prevention.md](crash-prevention.md). |
| `index out of bounds` in `GlyphAtlas::glyph_by_slot` on HiDPI CJK/numeric text | Pre-warming sibling glyphs (e.g., ASCII digits) triggered `evict_lru_to_target` and compacted `entries` without pinning slots or re-resolving the originally fetched slot index. Pin slots or check `revision` and re-resolve after pre-warming; see [crash-prevention.md](crash-prevention.md). |
| `clamp` panic (`min > max` or `NaN`) on mobile/split-screen/keyboard viewports | Dynamic layout bounds inverted when viewport shrank below padding. Always normalize non-finite values and order `(min, max)` before clamping; see [crash-prevention.md](crash-prevention.md). |
| `RefCell` `already borrowed: BorrowMutError` during UI updates | A `RefCell` borrow guard remained live across `Signal::set` or callback dispatch. Drop all borrows before mutating reactive state and use `try_borrow`/`try_borrow_mut` on re-entrant paths; see [crash-prevention.md](crash-prevention.md). |
| right-click input menu never opens | Use `Context::on_context_menu`; `EventKind::ContextMenu(Point)` is distinct from `Click`, and secondary pointer-up is not synthesized as a click. |
| Web paste is empty or stale | Use `request_system_clipboard`; browser permission/API failure falls back to the process-local cache populated by copy/cut/cache helpers. |
| Markdown image is stretched or shows alt caption | Preserve `Height::Auto` plus aspect ratio/max bounds; alt text is accessibility metadata, not a visible caption. |
| browser Web top bar has a blank gap | Safe-area top insets are sanitized against browser chrome/canvas offset; use `resolve_for_platform` and do not reintroduce raw CSS env padding. |

## CLI, docs and update pitfalls

| Symptom | Cause / fix |
|---|---|
| `euv build` target selection rejected | Use repeatable/comma-separated `--target`; `--all` / `--target all` plans 36 production targets, excluding `ios-sim` and `ipad-sim`; `--plan` prints only. |
| planned wearable/miniapp command fails on `--vendor` | At 0.73.13, `build --plan` can emit internal steps containing `--vendor`, but the top-level Clap `Build` command does not accept that flag. This is a source/help inconsistency; do not assume every printed step is directly replayable. |
| `euv blender` unknown | The CLI has 15 top-level commands; `blender` is separate from `inspect`. |
| Blender `cook`/`pack` examples use `--out` | The canonical flag is `--output`; `--out` is accepted as a hidden alias. `--plan` exists for `import`/`bake`/`cook`, not `pack`. |
| `euv docs --release` seems ignored | The wrapper defaults `release = false`; the standalone `euv-docs` binary defaults multi-locale WASM release mode to `true`. |
| `euv-docs --generate` does not see output | It can consume source and output positionally; `--out` is the explicit alternative. |
| docs breadcrumb clicks do nothing | Bind both `EuvAppShell::breadcrumb_trail` and `on_breadcrumb_click`; derive segments with `DocsViewerState::breadcrumb_trail_for_route`. |
| relative docs Markdown link 404s | Use `DocSite::resolve_doc_link`, which handles README/index, `.md`/`.html`, percent encoding, parent segments, query strings, and fragments. |
| `update init` ignores `EUV_UPDATE_SIGNING_KEY` | `init` only accepts `--signing-key` or generates a fresh key. Later `push`/`verify`/`publish` commands resolve `--signing-key-env`. |
| `update keygen --bytes` produces an unexpected length | The implementation clamps entropy bytes to `16..=128`; default is 32 bytes / 64 hex chars. |
| `--theme-variants` produces no `euv-ui` variants | The builder discovers package `theme-*` features, but `euv-ui` currently declares none. |

## Automation, benchmarks and release

| Symptom | Cause / fix |
|---|---|
| debug build has no automation bridge | Native HTTP/C-ABI and WASM JS bridges use `any(debug_assertions, feature = "devtools")`; debug compiles them without an explicit feature. A default release build without `devtools` gets the zero-sized stub type, not a measured zero-overhead guarantee. |
| default release build contains protocol markers | Pure-Rust dispatcher/live/headless runner/capture APIs are not `devtools`-gated and may retain protocol strings when linked. `e2e-all.sh` Stage 4 only scans the built `euv-showcase` native/WASM artifacts; it does not prove every application or archive is marker-free. |
| default `euv-showcase` release contains native/WASM bridge markers | Stage 4 expects zero matches for its marker pattern in those specific artifacts. Inspect the actual cfg/features and linked code; do not generalize the scan to all packages or infer zero binary size/overhead. |
| the anomaly count differs between tools | Derive the count from `UiAnomalyRule::ALL` through `UI_ANOMALY_RULE_COUNT` (19), not a hardcoded help-text claim. |
| headless `verify` reports GPU/console metrics as zero | It must not; `headless_cpu` marks GPU validation, console errors, and OS idle CPU `unobservable` with reasons. A pass is not live GPU/device acceptance. |
| baseline comparison looks inconsistent | `baselines/v1.json` was recorded at `23ee6046...`, not the current `f73950e3...` baseline; treat it as a versioned reference, not a measurement of this checkout. |
| benchmark count mismatch | Check the authoritative benchmark suite arrays rather than stale doc comments or `Vec::with_capacity` hints: `euv-benchmarks` executes 35 standard benchmarks and 27 stress-matrix scenarios (including `stress_floating_portal_overlay_240hz`). |
| `euv-benchmarks --help` starts benchmarking | The binary has no help/version handler and ignores unknown arguments; use the documented flags directly. |
| coverage gate described as 100% | The enforced minima are full 78% line / 58% branch and incremental 90% line / 70% branch through the CI `coverage_runner.py crate coverage` wrapper. |
| benchmarks binary cannot be found | It is a workspace member with its own manifest/binary; use `cargo run -p euv-benchmarks` or `--manifest-path benchmarks/Cargo.toml`. The root package archive excludes `benchmarks/`. |
| member version out of sync after a bump | Only the root `[workspace.package]` version is hand-edited; CI publishes each member with `crate publish` in dependency order. |
| `cargo test -p euv-ui` cannot select a named scheme | There are no scheme features; call `ThemeTokens::resolve(scheme, mode)` or `UiThemeState::select_scheme` for runtime selection. |
