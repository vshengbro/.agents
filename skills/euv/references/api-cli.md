# euv-cli public API

Source: `cli/src/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Curated API, not an exhaustive rustdoc dump. CLI help and `build --all --plan`
were exercised from a binary built at this SHA; library/runtime behavior still
requires target/device verification.

`cli/src/lib.rs` glob-re-exports `args`, `blender`, `builder`, `command`,
`config`, `dx`, `fmt`, `hot`, `platform`, `update_server`, and `verify`.
`update_server` is enabled by the default `update-server` feature;
`euv-cli` also enables `euv-automation/devtools` for `euv verify`.

## Commands and target model

Top-level `Commands` has **15 variants**: `run`, `dev`, `update`, `docs`,
`build`, `check`, `fmt`, `doctor`, `new`, `targets`, `clean`, `completions`,
`inspect`, `blender`, and `verify`. Clap adds the built-in `help` command.

`TargetArg` has **48 variants/selectors**: 38 concrete target selectors,
nine expanding groups (`desktop`, `mobile`, `apple`, `terminal`,
`harmony-all`, `wearables`, `miniapps`, `quickapps`, `all`), and the host alias
`native`. `euv targets --json` returns the 38 concrete targets, including
`ios-sim` and `ipad-sim`.

`euv build --all --plan` (also `--target all --plan`) prints **36 production
plans**, excluding the two simulators while retaining `wearable` and
`harmony-pc`. Use repeatable/comma-separated `--target`; `--plan` does not
execute. These counts differ from the 13 `PlatformKind` production values.

Additional build controls include `--parallel`, `--jobs`, `--manifest`,
`--verify`, `--raw-wasm`, `--theme-variants`, `--smoke`, `--archive`,
`--features`, `--form-factor`, `--render`, and `--release`. `--verify` checks
bundle integrity, the SHA-256 manifest, zero-JS rules, and release AI-schema
stripping.

`euv dev --help` exposes nine `DevTargetArg` values (`docs`, `web`, `native`,
`tui`, `cli`, `harmony`, `wearable`, `miniapp`, `quickapp`). OTA is enabled by
default; `--hot-ota` enables sub-second swapping and `--watch-ota <path>`
watches a widget crate or declarative JSON spec. `--ota=false` disables it.

## `euv verify`

`VerifySuiteArg` has six selectors: `all`, `ui`, `interaction`, `perf`,
`visual`, and `3d`. The command accepts `--baseline`, `--live-url`,
`--json-out`, `--fail-fast`, and `--json`. It emits or writes
`VerifyProtocolReportV1` using `euv-verify-protocol/v1`.

```sh
euv verify --suite all --baseline performance/observability/baselines/v1.json \
  --json-out /tmp/euv-verify.json
```

The library entry points are `execute_verify_command`, `load_verify_baseline`,
`fetch_live_verify_report`, and `format_verify_report_table`. The headless
runner is `euv_automation::run_headless_verify_protocol(&VerifyRunConfig)`;
live capture uses `run_live_verify_protocol`. See [Automation](api-automation.md).

## Hyperlane v1 update API

`UpdateAction` has 14 subcommands: `serve`, `stage`, `publish`, `rollback`,
`status`, `push`, `watch`, `init`, `keygen`, `build`, `dev`, `verify`, `diff`,
and `gc`. Shared `ReleaseManifest`, pin and rollback contracts cover
`DeliveryChannelMode::{WasmComponent,DeclarativeData}` with default tracks
`abi-v1-wasm` / `abi-v1-data`.

Minimal local sequence (paths are placeholders; run the `export` command printed
by `init`, or inject the key through your shell's secret store):

```sh
euv update init --store .euv-updates --project demo --channel dev
euv update push --store .euv-updates --project demo --channel dev \
  --file ui.json --signing-key-env EUV_UPDATE_SIGNING_KEY
euv update verify --store .euv-updates --project demo --channel dev \
  --signing-key-env EUV_UPDATE_SIGNING_KEY
euv update serve --store .euv-updates --host 127.0.0.1 --port 8787 --plan
```

Omit `--plan` to bind the HTTP+SSE server. `update init` generates a fresh
signing key on each invocation unless `--signing-key` or the configured
environment variable supplies one; its default text output prints an
`export ...` line, while `--json` returns the key report. `keygen` prints only
the key by default; use `--json` for the environment/export hint. Prefer
`--signing-key-env` over literal secrets. Device delivery, proxy auth, and
rollback require platform-level verification.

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

`--plan` on `import`/`bake` prints the intended work without executing. Real
Blender execution, GPU upload, and device Live-Link require target/device
verification. See [Blender API](api-blender.md).

## Representative public library API

- `Cli`, `Commands`, `TargetArg`, `TargetSpec`, `BuildStep`, `BuildPlan`,
  `RenderArg`, `DevTargetArg`, `ProjectTemplateArg`, `DocsAction`,
  `UpdateAction`, `BlenderAction`, `VerifySuiteArg`.
- `execute_cli(&Cli) -> io::Result<String>`, `collect_doctor_report`,
  `format_doctor_report`, `resolve_check_steps`, `resolve_run_step`,
  `scaffold_project`, `package_zero_js_web_bundle`.
- Target resolution: `resolve_target_specs`, `resolve_build_plans`,
  `resolve_production_targets`, `resolve_all_concrete_targets`,
  `expand_target_arg`, `resolve_target_specs_many`, `host_native_target`,
  `target_triple_for_host`, and `spec_for_platform`.
- Dev server: `DevServerConfig`, `DevServerHandle`, `DevServerReport`,
  `HmrHub`, `WatchSnapshot`, `FileChangeSet`, `BuildBeforeSwapController`,
  `start_dev_server`, `start_dev_server_with_hook`, `run_dev_blocking`,
  `inject_dev_hmr_into_html`, `build_dev_ota_state`.
- Constants: `HMR_ENDPOINT = "/__euv_hmr"`,
  `OTA_MANIFEST_ENDPOINT = "/__euv_ota/manifest.json"`,
  `OTA_MODULE_ENDPOINT = "/__euv_ota/module.wasm"`,
  `DEV_STATUS_ENDPOINT = "/__euv_status"`, `DEFAULT_DOCS_OUT_DIR = "dist/docs"`.
