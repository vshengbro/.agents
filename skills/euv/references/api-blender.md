# Blender asset pipeline API

Source baseline: `euv` `0.59.1` at `2e40c5e0e8c6eda202747ced6f68f339177fcee1`.

Sources: `cli/src/blender/`, `cli/src/args/enum.rs`, and
`core/src/game/engine3d/{asset,blend,gltf}/`. `euv-cli` root-re-exports the
public Blender library items; `euv-core` root-re-exports the core asset items.
The CLI binary reports `euv 0.59.1`; `blender --help`, the `cook`, `pack`, and
`watch` help screens, `doctor --json`, a real GLB `inspect --json`,
`live-sync --once --json`, and the unsupported-format error path were exercised
from that binary. The doctor probe detected Blender with a ready glTF exporter;
the GLB probe returned scene/mesh/material/skin/animation counts; `bake` and
`cook` plan probes reported zero output bytes with meshlets/BVH4 enabled; and
the Live-Link startup probe returned its HTTP/SSE endpoints. Add-on installation,
MCP connectivity, and Blender/device synchronization were not verified.

## CLI

`euv blender` has **nine subcommands**:

- `doctor` — probe Blender 4.0+ for glTF export, Blender 5.1+ for official
  Blender Lab MCP, the Live-Link add-on, and MCP port `9876`.
- `inspect <file>` — native pure-Rust `.blend`/`.glb`/`.gltf`/`.euv3d`/`.obj`
  inspection; no Blender installation required.
- `import <input> --out <dir>` — import and optionally `--bake` `.euv3d`.
- `bake <input> --out <file>` — QEM LOD, meshlet, and BVH4 package build.
- `cook <input> --output <file>` — quantized `.euv3d` v2 with 24-byte vertices,
  64-triangle meshlets, normal cones, QEM LODs, BVH4, and mip-tail textures.
  `--out` is an alias; `.euv3d` input is accepted.
- `pack <inputs>... --output <file>` — 64-byte-aligned `.euvpak` bundle;
  `--compress` requests entry compression and `--out` is an alias.
- `watch <path> --out <dir>` — rebake and stream Live-Link events; `--once`
  performs one bake/readiness pass.
- `live-sync` — HTTP+SSE daemon, default `127.0.0.1:9877`; `--once` validates
  listener startup and exits.
- `addon-install` — install or print `euv_live_link.py`.

```sh
euv blender doctor
euv blender inspect assets/scene.glb --json
euv blender import assets/scene.blend --out dist/scene --bake --lods 3 --meshlets --bvh4
euv blender bake assets/scene.glb --out dist/scene.euv3d --lods 3 --plan
euv blender cook assets/scene.glb --output dist/scene-v2.euv3d --plan
euv blender pack assets/scene.glb --output dist/scene.euvpak
euv blender live-sync --host 127.0.0.1 --port 9877 --once --json
euv blender addon-install --print
```

`--plan` is available on `import`, `bake`, and `cook` and prints intended work
without executing. `import`, `bake`, `cook`, `pack`, and `watch` accept
`--use-blender-cli` and `--blender-bin`; otherwise `.blend` parsing uses the
native Rust path. `--lods` defaults to `4` and is clamped to `1..=4` by the
library. For `bake`/`cook`, meshlets and BVH4 are enabled unless
`--no-meshlets`/`--no-bvh4` is passed.

## Public CLI library API

### Formats, discovery and helpers

- `BlenderAssetFormat`, `BlenderBinarySource`, and `BlenderLiveEventKind`.
- `validate_blender_asset_id`, `detect_blender_asset_format`,
  `parse_blender_version_line`, `resolve_blender_binary`,
  `discover_blender_addon_dirs`, and `probe_localhost_tcp_port`.
- `build_headless_blend_export_argv` and `export_blend_file_to_glb`.

### Doctor/inspect

`BlenderDoctorConfig`, `BlenderDoctorReport`, `BlenderInspectReport`,
`BlenderSceneSummary`, `BlenderNativeBlendSummary`, `BlenderEuv3dSummary`,
`BlenderEuv3dSectionSummary`, `detect_blender_doctor`,
`inspect_blender_asset`, `format_blender_doctor_report`, and
`format_blender_inspect_report`.

`inspect_blender_asset(path)` returns `io::Result<BlenderInspectReport>`;
missing files and unsupported formats are errors, not empty reports.

### Import/bake/cook/pack

`BlenderImportConfig`, `BlenderImportReport`, `BlenderBakeConfig`,
`BlenderBakeReport`, `BlenderCookConfig`, `BlenderCookReport`,
`BlenderPackConfig`, `BlenderPackReport`, and `BlenderPackEntryReport`.

Functions: `import_blender_asset`, `bake_blender_asset`,
`cook_blender_asset`, and `pack_blender_bundle`. Each takes its config by
reference and returns `io::Result<Report>`. Preserve the reported CRC32,
FNV-1a digest, section/entry counts, and planned command when present.

### Watch/add-on/Live-Link

`BlenderWatchConfig`, `BlenderWatchReport`, `BlenderAddonInstallConfig`,
`BlenderAddonInstallReport`, `BlenderLiveSyncConfig`, `BlenderLiveSyncReport`,
`BlenderLiveSyncState`, and `BlenderLiveSyncHandle`.

Functions: `install_blender_addon`, `run_blender_watch`,
`register_blender_live_sync_routes`, `start_blender_live_sync_server`, and
`run_blender_live_sync_blocking`.

`BlenderLiveSyncState`, `BlenderLiveSyncHandle`,
`register_blender_live_sync_routes`, and the real
`start_blender_live_sync_server` are compiled only with the `update-server`
feature. `euv-cli` enables that feature by default. A no-feature
`run_blender_live_sync_blocking` stub exists and returns the explicit
“built without the `update-server` feature” error.

### Live payloads and routes

- Payloads: `BlenderLiveTransformDelta`, `BlenderLiveCameraDelta`,
  `BlenderLiveLightDelta`, `BlenderLiveMaterialDelta`, `BlenderLiveMorphDelta`,
  `BlenderLiveDeltaPayload`, `BlenderLiveAssetNotice`, `BlenderLiveEventRecord`,
  and `BlenderStoredAsset`.
- Routes/events: `BLENDER_ROUTE_DELTA = "/blender/delta"`,
  `BLENDER_ROUTE_ASSET = "/blender/asset/{id}"`,
  `BLENDER_ROUTE_EVENTS = "/blender/events"`,
  `BLENDER_ROUTE_STATUS = "/blender/status"`,
  `BLENDER_ROUTE_HEALTHZ = "/healthz"`,
  `BLENDER_SSE_EVENT_DELTA = "blender.delta"`, and
  `BLENDER_SSE_EVENT_ASSET = "blender.asset"`.
- Defaults/embedded assets: `ENV_EUV_BLENDER_BIN`,
  `DEFAULT_BLENDER_SYNC_HOST`, `DEFAULT_BLENDER_SYNC_PORT = 9877`,
  `DEFAULT_BLENDER_MCP_PORT = 9876`, `DEFAULT_BLENDER_BAKE_LODS = 4`,
  `DEFAULT_BLENDER_WATCH_POLL_MS = 350`,
  `DEFAULT_BLENDER_HEARTBEAT_MS = 15_000`,
  `DEFAULT_BLENDER_MAX_ASSET_BYTES = 64 MiB`,
  `DEFAULT_BLENDER_EVENT_REPLAY_CAP = 128`,
  `BLENDER_LIVE_LINK_ADDON_FILENAME`, `EXPORT_BLEND_TO_GLB_PY`, and
  `EUV_LIVE_LINK_ADDON_PY`.

## Core asset API

- `.euv3d`: `Euv3dPackage`, `Euv3dPackageView`, `Euv3dHeader`,
  `Euv3dSectionEntry`, `Euv3dSectionKind`, `Euv3dBakeConfig`, and
  `BakedAssetBundle3D`; `Euv3dPackageView::{from_bytes,section_entry,section_bytes}`
  and `Euv3dPackage::{bake_from_scene,decode_bytes}`.
  The reader accepts `EUV3D_FORMAT_VERSION = 1` and
  `EUV3D_FORMAT_VERSION_V2 = 2`; sections align to
  `EUV3D_SECTION_ALIGNMENT = 64`.
- Mesh tools: `simplify_mesh_qem`, `build_qem_lod_chain`,
  `build_spatial_meshlets`, and `build_local_mesh_bvh`.
- `.euvpak`: `EuvPakWriter`, `EuvPakArchive`, `EuvPakMapping`,
  `EuvPakEntryMeta`, `EuvPakEntryKind`, `EuvPakSlice`, and `Lz4StreamDecoder`.
- `.blend`: `BLEND_MAGIC`, `BlendCompression`, `BlendBlockKind`, `BlendHeader`,
  `BlendBlockSummary`, `BlendDnaSchemaSummary`, `BlendInspectionReport`,
  `BlendInspector`, `BlendSdnaTable`, `inspect_blend_bytes`,
  `parse_blend_bytes`, and `detect_blend_compression`.

```rust
use std::path::Path;
use euv_cli::{format_blender_inspect_report, inspect_blender_asset};

fn example() {
    match inspect_blender_asset(Path::new("assets/scene.glb")) {
        Ok(report) => { let _text = format_blender_inspect_report(&report); }
        Err(error) => { eprintln!("inspect failed: {error}"); }
    }
}
```

The snippet was compile-checked in a scratch crate against this source but was
not executed. See [Game and 3D API](api-game3d.md) for glTF and scene integration.

Relevant source tests: `cli/tests/blender/`, `cli/tests/blender_pipeline/`,
`core/tests/blender_assets/`, `core/tests/blender_native/`, and
`core/tests/blender_runtime/`.
