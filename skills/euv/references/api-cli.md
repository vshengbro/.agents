# `euv-cli` public API

Source: `cli/src/` at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`.
Curated API, not an exhaustive rustdoc dump. Names and signatures were checked
against this source baseline. Code examples were not compiled or executed;
described behavior was inspected in source only. Device builds, Blender/GPU
execution, and live update delivery were not run.

`cli/src/lib.rs` glob-re-exports `args`, `blender`, `builder`, `command`,
`config`, `dx`, `fmt`, `hot`, `platform`, `update_server`, and `verify`.
`euv-cli` has `default = ["update-server"]`; it also enables
`euv-automation/devtools` for `euv verify`. That feature selection enables the
CLI's native automation transport; it does not gate the pure-Rust dispatcher,
live/headless protocol runners, or capture APIs.

## Commands and target model

Top-level `Commands` has **15 variants**: `run`, `dev`, `update`, `docs`,
`build`, `check`, `fmt`, `doctor`, `new`, `targets`, `clean`, `completions`,
`inspect`, `blender`, and `verify`. Clap adds the built-in `help` command.

`TargetArg` has **48 variants/selectors**: 38 concrete targets, nine expanding
groups (`desktop`, `mobile`, `apple`, `terminal`, `harmony-all`, `wearables`,
`miniapps`, `quickapps`, `all`), and the host alias `native`.
`resolve_all_concrete_targets()` returns the 38 concrete targets, including
`ios-sim` and `ipad-sim`; `euv targets --json` is the CLI projection.

`resolve_production_targets()` returns **36 production targets**, excluding the
two simulators while retaining `wearable` and `harmony-pc`; `euv build --all
--plan` and `euv build --target all --plan` project that list into build plans. Use repeatable/comma-separated `--target`; `--plan` does not
execute. These counts differ from the 13 `PlatformKind` production values.

Build controls include `--parallel`, `--jobs`, `--manifest`, `--verify`,
`--raw-wasm`, `--skip-wasm-opt`, `--theme-variants`, `--smoke`, `--archive`,
`--features`, `--form-factor`, `--render`, `--release`, `--skip-unavailable`,
`--no-launch`, `--install`, `--include-cli`, `--list-targets`, `--version`, and
repeatable/comma-separated `--abi`. Output controls include `--out-dir`,
`--out-file`, `--base`, `--package`, `--device`, `--icon`, `--plan`, and `--json`.
`--verify` checks
bundle integrity, the SHA-256 manifest, zero-JS rules, and release AI-schema
stripping. `--theme-variants` discovers `theme-*` features on the selected
package; `euv-ui` itself currently declares no such features. Android accepts
`arm64-v8a`, `armeabi-v7a`, and `x86_64`; release signing resolves
`EUV_ANDROID_KEYSTORE` or `EUV_ANDROID_KEYSTORE_BASE64`, password/alias variables,
and `EUV_ANDROID_REQUIRE_RELEASE_KEYSTORE` through
`resolve_android_signing_spec_with_env`. `decode_signing_base64` and
`parse_signing_env_file` are public helpers. The generated Android host registers
`register_external_cluster_rasterizer` against Java `rasterizeCluster`, allowing
color emoji and multi-codepoint grapheme clusters to use the platform `Canvas`
renderer; the older single-glyph JNI hook remains available.

`euv dev --help` exposes nine `DevTargetArg` values (`docs`, `web`, `native`,
`tui`, `cli`, `harmony`, `wearable`, `miniapp`, `quickapp`). OTA is enabled by
default; `--hot-ota` enables sub-second swapping and `--watch-ota <path>`
watches a widget crate or declarative JSON spec. `--ota=false` disables it.

## `euv docs`

`DocsAction` has `build` and `dev`; `euv docs [SRC]` also builds directly.
Shared flags are `--out` (default `dist/docs`), `--title`, `--base`, `--wasm`,
`--static-html`, `--locale`, and `--release` (default `false`). `--watch`
adds the live server; `docs dev` accepts `--host`, `--port`, `--poll-ms`, and
`--once`.

```sh
euv docs docs/docs/en --out dist/docs --static-html
euv docs docs --out dist/docs --wasm --release --locale en
euv docs docs --watch --host 127.0.0.1 --port 8080
```

The standalone `euv-docs` binary has different defaults: source
`docs/docs/en`, output `dist/docs`, and multi-locale WASM release mode `true`.
See [Docs API](api-docs.md).

## `euv verify`

`VerifySuiteArg` has six selectors: `all`, `ui`, `interaction`, `perf`,
`visual`, and `3d`. The command accepts `--baseline`, `--live-url`,
`--json-out`, `--compare`, `--viewports`, `--fail-fast`, and `--json`. It emits or writes
`VerifyProtocolReportV1` using `euv-verify-protocol/v1`.

```sh
euv verify --suite all --baseline performance/observability/baselines/v1.json \
  --json-out /tmp/euv-verify.json
python3 performance/observability/scripts/validate_verify_protocol.py \
  --baseline performance/observability/baselines/v1.json /tmp/euv-verify.json
```

Library entry points are
`execute_verify_command(&VerifyCliOptions) -> io::Result<String>`,
`load_verify_baseline`, `load_verify_report`, `fetch_live_verify_report`,
`fetch_live_verify_report_with_flags`, `format_verify_comparison_table`, and
`format_verify_report_table`. The headless runner is
`euv_automation::run_headless_verify_protocol(&VerifyRunConfig)`; live capture
uses `run_live_verify_protocol`. See [Automation](api-automation.md).

## Hyperlane v1 update API

`UpdateAction` has 14 subcommands: `serve`, `stage`, `publish`, `rollback`,
`status`, `push`, `watch`, `init`, `keygen`, `build`, `dev`, `verify`, `diff`,
and `gc`. Shared `ReleaseManifest`, pin and rollback contracts cover
`DeliveryChannelMode::{WasmComponent,DeclarativeData}` with default tracks
`abi-v1-wasm` / `abi-v1-data`. This checkout pins `hyperlane = 23.9.0`,
`hyperlane-plugin-sse = 23.9.0`, `crate-cli = 11.7.0`, `lombok-macros = 11.7.0`,
and `raw-ptr-cast = 11.7.0`; do not substitute versions from another local project.

Minimal local sequence (run the `export` line printed by `init`, or inject the
key through your shell's secret store):

```sh
euv update init --store .euv-updates --project demo --channel dev
euv update push --store .euv-updates --project demo --channel dev \
  --title "Hello" --signing-key-env EUV_UPDATE_SIGNING_KEY
euv update verify --store .euv-updates --project demo --channel dev \
  --signing-key-env EUV_UPDATE_SIGNING_KEY --json
euv update serve --store .euv-updates --host 127.0.0.1 --port 8787 --plan
```

Omit `--plan` to bind the HTTP+SSE server. `update init` generates a fresh
signing key unless `--signing-key` is supplied; it does **not** read
`EUV_UPDATE_SIGNING_KEY`. Its text output prints an `export ...` line, while
`--json` returns the key report. `keygen` prints only the key by default and
clamps `--bytes` to `16..=128`; use `--json` for the export hint. Prefer
`--signing-key-env` over literal secrets for later commands. Device delivery,
proxy auth, and rollback require platform-level verification.

`inspect` accepts `--url`, `--dist`, `--anomalies`, and `--json`. Its help text
describes layout anomalies; `UI_ANOMALY_RULE_COUNT` derives from `UiAnomalyRule::ALL` (11 variants),
including `PaintedTextOverlap`. The default live URL is
`http://127.0.0.1:17890`.

## Blender asset pipeline

`BlenderAction` has **nine subcommands**: `doctor`, `inspect`, `import`,
`bake`, `cook`, `pack`, `watch`, `live-sync`, and `addon-install`. The pipeline
inspects `.blend`, `.glb`, `.gltf`, `.obj`, and `.euv3d`; imports through
headless Blender when needed; bakes/cooks 64-byte-aligned `.euv3d` packages;
packs `.euvpak` bundles; and serves Live-Link deltas/assets over HTTP+SSE.

```sh
euv blender doctor
euv blender inspect assets/scene.glb --json
euv blender import assets/scene.blend --out dist/scene --bake --lods 3 --meshlets --bvh4
euv blender bake assets/scene.glb --out dist/scene.euv3d --lods 3 --plan
euv blender cook assets/scene.glb --output dist/scene-v2.euv3d
euv blender pack assets/scene.glb --output dist/scene.euvpak
euv blender live-sync --host 127.0.0.1 --port 9877
euv blender addon-install --print
```

`--plan` is available on `import`, `bake`, and `cook`, not `pack`. `cook` and
`pack` use `--output` (alias `--out`). Bake/cook default to four LODs and enable
meshlets/BVH4 unless `--no-meshlets`/`--no-bvh4` is set. Real Blender execution,
GPU upload, and device Live-Link require target/device verification. See
[Blender API](api-blender.md).

## Representative public library API

- Parser/types: `Cli`, `Commands`, `TargetArg`, `TargetSpec`, `BuildStep`,
  `BuildPlan`, `RenderArg`, `DevTargetArg`, `ProjectTemplateArg`, `DocsAction`,
  `UpdateAction`, `BlenderAction`, `VerifySuiteArg`, `VerifyCliOptions`.
- Execution/reporting: `execute_cli(&Cli) -> io::Result<String>`,
  `collect_doctor_report`, `format_doctor_report`, `resolve_check_steps`,
  `resolve_check_steps_many`, `resolve_run_step`,
  `resolve_run_step_with_form_factor`, `scaffold_project`,
  `package_zero_js_web_bundle`.
- Target resolution: `resolve_target_specs`, `resolve_build_plans`,
  `resolve_build_plans_with_form_factor`, `resolve_build_plans_for_targets`,
  `resolve_production_targets`, `resolve_all_concrete_targets`,
  `expand_target_arg`, `resolve_target_specs_many`, `host_native_target`,
  `target_triple_for_host`, and `spec_for_platform`.
- Dev server: `DevServerConfig`, `DevServerHandle`, `DevServerReport`,
  `HmrHub`, `WatchSnapshot`, `FileChangeSet`, `BuildBeforeSwapController`,
  `start_dev_server`, `start_dev_server_with_hook`, `run_dev_blocking`,
  `run_dev_blocking_with_hook`, `inject_dev_hmr_into_html`,
  `build_dev_ota_state`.
- Constants: `HMR_ENDPOINT = "/__euv_hmr"`,
  `OTA_MANIFEST_ENDPOINT = "/__euv_ota/manifest.json"`,
  `OTA_MODULE_ENDPOINT = "/__euv_ota/module.wasm"`,
  `DEV_STATUS_ENDPOINT = "/__euv_status"`, `DEFAULT_DOCS_OUT_DIR = "dist/docs"`.

Source-checked at this baseline: `CARGO_PKG_VERSION` is `0.73.13`;
`resolve_all_concrete_targets()` returns 38 concrete targets and
`resolve_production_targets()` returns 36. The Android host templates expose
`rasterizeGlyph` and `rasterizeCluster`; the Rust host decodes either alpha8 or
straight RGBA8 payloads. In release mode, `--version` is an
expected-version assertion: an unknown package, missing/invalid package version,
or mismatch with the CLI/config value fails before target execution.

## Verification options and app identity

Construct `VerifyCliOptions::default()` and use `set_viewports(true)` or `set_compare(Some(previous_path))` with a `PathBuf`. `fetch_live_verify_report` supplies two false flags. Its explicit variant forwards `suite`, `viewports` and `fail_fast`. `--compare` reads a local report, not a baseline; it adds a table only outside `--json`. A missing or malformed comparison file fails before probing. Use `euv verify --suite ui --viewports --json-out previous.json`, then `euv verify --suite ui --viewports --compare previous.json`.

```text
pub fn fetch_live_verify_report_with_flags(live_url: &str, suite: VerifySuiteFilter, viewports: bool, fail_fast: bool) -> io::Result<VerifyProtocolReportV1>;
pub fn format_verify_comparison_table(prev: &VerifyProtocolReportV1, curr: &VerifyProtocolReportV1) -> String;
pub fn load_verify_report(path: &Path) -> io::Result<VerifyProtocolReportV1>;
```

In `[app]`, `bundle_id` overrides a previously parsed `id` or `package_id`; aliases only fill a missing value. `AndroidBuildConfig` and `HarmonyBuildConfig` separately expose `get_retain_data_on_uninstall`, `get_mut_retain_data_on_uninstall` and `set_retain_data_on_uninstall`. Configure the package as well as the runtime.
