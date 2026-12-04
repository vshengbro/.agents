# Blender asset pipeline API

Source: `cli/src/blender/`, `cli/src/args/enum.rs`, and `core/src/game/engine3d/{asset,blend,gltf}/` at `e53efbb2652b2c88865327645b8037aafa9ebbbb` / `0.53.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures checked in source; Blender execution and Live-Link devices were not verified.

## CLI

`euv blender` has seven subcommands:

- `doctor` — probe Blender 4.x/5.x, glTF exporter, add-on, and MCP port.
- `inspect <file>` — native `.blend`/`.glb`/`.gltf`/`.euv3d`/`.obj` inspection.
- `import <input> --out <dir>` — import and optionally `--bake` `.euv3d`.
- `bake <input> --out <file>` — QEM LOD, meshlet, and BVH4 package build.
- `watch <path> --out <dir>` — rebake and stream Live-Link events.
- `live-sync` — HTTP+SSE daemon (default port 9877).
- `addon-install` — install or print `euv_live_link.py`.

```sh
euv blender doctor
euv blender inspect assets/scene.glb --json
euv blender import assets/scene.blend --out dist/scene --bake --lods 3 --meshlets --bvh4
euv blender bake assets/scene.glb --out dist/scene.euv3d --lods 3 --plan
euv blender live-sync --host 127.0.0.1 --port 9877
euv blender addon-install --print
```

## Public library API

Configuration/report types include `BlenderDoctorConfig`, `BlenderDoctorReport`,
`BlenderInspectReport`, `BlenderImportConfig`, `BlenderImportReport`,
`BlenderBakeConfig`, `BlenderBakeReport`, `BlenderWatchConfig`,
`BlenderWatchReport`, `BlenderLiveSyncConfig`, `BlenderLiveSyncReport`,
`BlenderLiveSyncState`, and `BlenderLiveSyncHandle`.

Key functions:

- `detect_blender_doctor`, `inspect_blender_asset`, `format_blender_doctor_report`,
  `format_blender_inspect_report`.
- `export_blend_file_to_glb`, `import_blender_asset`, `bake_blender_asset`,
  `install_blender_addon`, `run_blender_watch`.
- `register_blender_live_sync_routes`, `start_blender_live_sync_server`,
  `run_blender_live_sync_blocking`.

Live-Link public constants include `BLENDER_ROUTE_DELTA`, `BLENDER_ROUTE_ASSET`,
`BLENDER_ROUTE_EVENTS`, `BLENDER_ROUTE_STATUS`, `BLENDER_ROUTE_HEALTHZ`,
`BLENDER_SSE_EVENT_DELTA`, and `BLENDER_SSE_EVENT_ASSET`.
