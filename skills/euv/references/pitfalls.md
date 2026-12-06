# euv pitfalls (symptom → cause)

Source baseline: `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Names/paths checked against this source tree; runtime behavior requires target/device verification.

## Compile errors and current API

| Symptom | Cause / fix |
|---|---|
| `HTML tag \`div\` is not part of native euv \`view!\`` | Use `column`/`row`/`view`/`grid`, `text`, or an `euv-ui` component (`macros/src/view/fn.rs`, `legacy_html_tag_error`) |
| `view! manages Context automatically` | Write `view! { … }` without a context argument (`ERR_LEGACY_VIEW_CONTEXT`) |
| `unknown property` with a "did you mean" list | Property keywords are checked against `KNOWN_VIEW_PROPS`; values are Rust expressions, not CSS strings |
| `component parameters must be passed as named attributes inside \`Component { prop: value }\` instead of positional \`(...)\` arguments` | A PascalCase struct/type component was invoked positionally; derive `Props` on it and use `MyComp { prop: value }` (`ERR_COMPONENT_POSITIONAL_ARGS`) |
| `#[derive(Props)] can only be derived on structs with named fields` | `Props` needs named fields; a tuple struct or enum cannot carry named props (`ERR_PROPS_NAMED_STRUCT_ONLY`) |
| `unsupported #[prop(...)] option; expected \`custom\` or \`default = <expr>\`` | Field-attribute namespace typo inside a `Props` struct (`ERR_PROPS_UNKNOWN_OPTION`) |
| `unresolved import euv::lombok_macros` | the current root does not re-export `lombok_macros` from the `euv` root (`src/lib.rs`); add `lombok-macros` as a direct dependency |
| chart/3D crate import not found | There are no standalone chart/engine workspace crates; use `euv_ui::EuvEChart` for charts and root `game` items for game and 3D APIs |
| component does not mount | Implement `Component` (or use `#[component]`) and construct an empty style with `Style::default()` |
| `use euv::*` does not bring in `EuvButton` | `euv-ui` is a separate crate and is **not** re-exported by the root; `cargo add euv-ui` + `use euv_ui::*` |
| unknown theme feature | Choose one of the 17 `theme-*` features or the empty `default`; features select the compile-time default scheme |
| `EuvCodeBlock` not found | Import it from the `euv_ui` root; its source module is `ui/src/component/markdown/` |
| chart/3D component missing from the source module list | `ui/src/component/` has 27 child source modules, including `chart`, `markdown`, `mermaid`, `doc_kit`, `viewport3d`, and the seven newer kits |

## Reactivity

| Symptom | Cause / fix |
|---|---|
| effect re-runs forever | a tracking `get()` inside the effect writes the signal it reads; use `get_untracked()` in handlers and `batch()` for grouped writes |
| state leaks across routes | the signal was created outside the scope owning the route's nodes; pair `Scope::run` with `scene.with_write(|tree| tree.attach_scope(node, scope), ())` so unmount disposes it |
| text does not update | a plain `ctx.text(...)` instead of `reactive_text` / a closure child; only the reactive forms subscribe |
| 1000-row list stutters | one `Effect` per row; bind the container once with `bind_children`, or use `Selector<K>` for the active row |

## Rendering and platforms

| Symptom | Cause / fix |
|---|---|
| UI is blurry on a HiDPI display | logical pixels were treated as physical; `set_size` takes logical px and the renderer applies the scale factor |
| nothing renders on a non-macOS host | the backend is chosen from `PlatformKind`; verify with `cargo run -p euv-cli -- doctor` and build for the host triple (`cli/src/platform/`) |
| wasm-only code never compiled locally | `core/src/platform/web/` and wasm-specific branches in `font/system`, `render/software`, `render/gpu`, and `game/engine3d/renderer` are `#[cfg(target_arch = "wasm32")]`; `core/src/dynamic/wasm/` is a portable interpreter despite its name. CI checks `wasm32-unknown-unknown` alongside native/other targets, so a host-only `cargo check` does not cover those branches |
| pixels differ between platforms | compare `FrameStats::get_frame_hash()` (FNV-1a) from identical `--headless --software` scenes/configs; a differing hash indicates output divergence to investigate, not automatically rounding |

## Build, test and release

| Symptom | Cause / fix |
|---|---|
| `euv build` target selection rejected | Use repeatable/comma-separated `--target`; `--all` / `--target all` plans 36 production targets, excluding `ios-sim` and `ipad-sim`; `--plan` prints only |
| `euv blender` unknown | The 0.57.0 CLI has 15 top-level commands; `blender` is separate from `inspect` and provides asset inspection/import/bake/cook/pack/Live-Link |
| member version out of sync after a bump | Only the root `[workspace.package]` version is hand-edited; CI publishes each member with `crate publish` in dependency order |
| `cargo test -p euv-ui` cannot select a named scheme | `active_feature_scheme()` uses the compile-time feature default (falling back to Shadcn); call `ThemeTokens::resolve(scheme, mode)` for an explicit runtime scheme |
| performance binary not built by default | `performance` is a workspace member with its own binary; run `cargo run -p euv-performance` or use `--manifest-path performance/Cargo.toml` |
| release build contains automation hooks | it must not — the native live bridge is gated by `#[cfg(all(feature = "devtools", not(target_arch = "wasm32")))]`; builds without `devtools` use the zero-sized no-op `DevAutomationBridge` stub (including debug builds) |
