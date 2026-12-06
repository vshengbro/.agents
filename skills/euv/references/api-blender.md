# Blender asset pipeline API

Source: `cli/src/blender/`, `cli/src/args/enum.rs`, and
`core/src/game/engine3d/{asset,blend,gltf}/` at
`6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures were checked in source. CLI help was exercised
from a binary built at this SHA; Blender/device execution was not verified.

## CLI

`euv blender` has **nine subcommands**:

- `doctor` — probe Blender 4.x/5.x, glTF exporter, add-on, and MCP port.
- `inspect <file>` — native `.blend`/`.glb`/`.gltf`/`.euv3d`/`.obj` inspection.
- `import <input> --out <dir>` — import and optionally `--bake` `.euv3d`.
- `bake <input> --out <file>` — QEM LOD, meshlet, and BVH4 package build.
- `cook <input> --output <file>` — quantized `.euv3d` v2 with 24-byte vertices,
  64-triangle meshlets, normal cones, QEM LODs, BVH4 and mip-tail textures.
- `pack <inputs>... --output <file>` — 64-byte-aligned `.euvpak` bundle;
  `--compress` requests entry compression.
- `watch <path> --out <dir>` — rebake and stream Live-Link events.
- `live-sync` — HTTP+SSE daemon (default port 9877).
- `addon-install` — install or print `euv_live_link.py`.

```sh
euv blender doctor
euv blender inspect assets/scene.glb --json
euv blender import assets/scene.blend --out dist/scene --bake --lods 3 --meshlets --bvh4
euv blender bake assets/scene.glb --out dist/scene.euv3d --lods 3 --plan
euv blender cook assets/scene.glb --output dist/scene-v2.euv3d --plan
euv blender pack assets/scene.glb --output dist/scene.euvpak
euv blender live-sync --host 127.0.0.1 --port 9877
euv blender addon-install --print
```

`--plan` on `import`/`bake`/`cook` prints intended work without executing.
`import`, `bake`, and `cook` also accept `--use-blender-cli` and
`--blender-bin`; otherwise `.blend` parsing uses the native Rust path. Real
Blender execution, GPU upload, and device Live-Link require target/device
verification.

## Public CLI library API

- Doctor/inspect: `BlenderDoctorConfig`, `BlenderDoctorReport`,
  `BlenderInspectReport`, `BlenderSceneSummary`, `BlenderNativeBlendSummary`,
  `BlenderEuv3dSummary`, `BlenderEuv3dSectionSummary`, `detect_blender_doctor`,
  `inspect_blender_asset`, `format_blender_doctor_report`,
  `format_blender_inspect_report`.
- Import/bake/cook/pack: `BlenderImportConfig`, `BlenderImportReport`,
  `BlenderBakeConfig`, `BlenderBakeReport`, `BlenderCookConfig`,
  `BlenderCookReport`, `BlenderPackConfig`, `BlenderPackReport`,
  `BlenderPackEntryReport`, `export_blend_file_to_glb`, `import_blender_asset`,
  `bake_blender_asset`, `cook_blender_asset`, `pack_blender_bundle`.
- Watch/add-on/Live-Link: `BlenderWatchConfig`, `BlenderWatchReport`,
  `BlenderAddonInstallConfig`, `BlenderAddonInstallReport`,
  `BlenderLiveSyncConfig`, `BlenderLiveSyncReport`, `BlenderLiveSyncState`,
  `BlenderLiveSyncHandle`, `install_blender_addon`, `run_blender_watch`,
  `register_blender_live_sync_routes`, `start_blender_live_sync_server`,
  `run_blender_live_sync_blocking`.
- Live payloads: `BlenderLiveTransformDelta`, `BlenderLiveCameraDelta`,
  `BlenderLiveLightDelta`, `BlenderLiveMaterialDelta`, `BlenderLiveMorphDelta`,
  `BlenderLiveDeltaPayload`, `BlenderLiveAssetNotice`, `BlenderLiveEventRecord`,
  `BlenderStoredAsset`, `BlenderLiveEventKind`.
- Routes/events: `BLENDER_ROUTE_DELTA`, `BLENDER_ROUTE_ASSET`,
  `BLENDER_ROUTE_EVENTS`, `BLENDER_ROUTE_STATUS`, `BLENDER_ROUTE_HEALTHZ`,
  `BLENDER_SSE_EVENT_DELTA`, and `BLENDER_SSE_EVENT_ASSET`.

## Core asset API

- `.euv3d`: `Euv3dPackage`, `Euv3dPackageView`, `Euv3dHeader`,
  `Euv3dSectionEntry`, `Euv3dSectionKind`, `Euv3dBakeConfig`,
  `BakedAssetBundle3D`; `Euv3dPackageView::{from_bytes,section_entry,
  section_bytes}`, `Euv3dPackage::{bake_from_scene,decode_bytes}`.
  The reader accepts `EUV3D_FORMAT_VERSION` and `EUV3D_FORMAT_VERSION_V2 = 2`;
  sections are aligned to `EUV3D_SECTION_ALIGNMENT = 64`.
- Mesh tools: `simplify_mesh_qem`, `build_qem_lod_chain`,
  `build_spatial_meshlets`, `build_local_mesh_bvh`.
- `.euvpak`: `EuvPakWriter`, `EuvPakArchive`, `EuvPakMapping`,
  `EuvPakEntryMeta`, `EuvPakEntryKind`, `Lz4StreamDecoder`.
- `.blend`: `BLEND_MAGIC`, `BlendCompression`, `BlendBlockKind`,
  `BlendHeader`, `BlendInspectionReport`, `BlendInspector`,
  `inspect_blend_bytes`, `parse_blend_bytes`, `detect_blend_compression`.

See [Game and 3D](api-game3d.md) for glTF and scene integration.
