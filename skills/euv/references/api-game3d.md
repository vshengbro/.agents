# Game, 3D, asset and audio API

Source: `core/src/game/` at `e53efbb2652b2c88865327645b8037aafa9ebbbb` / `0.53.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures checked in source; GPU, Blender, and device execution were not verified.

## Source module map and root re-exports

The `game` source group glob-re-exports `audio`, `audio_output`, `camera`, `clock`, `ecs`,
`engine3d`, `fluid`, `input`, `pacing`, `particles`, `physics`, `snapshot`,
`surface`, `tilemap`, and `viewport`.

The `engine3d` source group glob-re-exports `animation`, `asset`, `blend`, `bvh`,
`environment`, `gltf`, `lighting`, `lumen`, `material`, `math`, `mesh`,
`niagara`, `occlusion`, `physics`, `quality`, `renderer`, `rhi`, `scene_graph`,
`texture`, `tsr`, and `world`.

## `.euv3d` assets and Blender inspection

- `Euv3dPackage`, `Euv3dPackageView`, `Euv3dHeader`, `Euv3dSectionEntry`,
  `Euv3dSectionKind`, `Euv3dBakeConfig`, and `BakedAssetBundle3D`.
- `Euv3dPackageView::{from_bytes,section_entry,section_bytes}` and
  `Euv3dPackage::{bake_from_scene,decode_bytes}`, plus `simplify_mesh_qem`,
  `build_qem_lod_chain`, `build_spatial_meshlets`, and `build_local_mesh_bvh`.
- `BLEND_MAGIC`, `BlendCompression`, `BlendBlockKind`, `BlendHeader`,
  `BlendInspectionReport`, `BlendInspector`, `inspect_blend_bytes`, and
  `detect_blend_compression`.

The CLI path is `euv blender inspect|import|bake|watch|live-sync`; see
[Blender API](api-blender.md).

## glTF/GLB import

`GltfBufferResolver`, `MemoryGltfResolver`, `DirectoryGltfResolver`,
`ImportedScene3D`, `ImportedModel3D`, `ImportedSkin3D`,
`ImportedAnimationClip3D`, `ImportedCamera3D`, and `ImportedLight3D` are public.
Use `parse_gltf_document`, `parse_glb_bytes`, or `parse_gltf_or_glb_bytes`;
`ModelImporter3D::{import,parse_obj,parse_gltf_json}` remains available.

## Materials, lighting, textures and RHI

- `PrincipledMaterial3D`, `TextureSlot3D`, `TextureTransform3D`,
  `GpuMaterialData3D`, `AlphaMode3D`, and
  `PrincipledMaterial3D::from_legacy_pbr` for `PbrMaterial` conversion.
- `PointLight3D`, `SpotLight3D`, `AreaLight3D`, `LightClusterGrid3D`,
  `VsmCascade`, and `VirtualShadowMap`.
- `Texture2D3D`, `TextureSampler3D`, `TextureMipLevel3D`, `TextureColorSpace`,
  `TextureFilterMode`, and `TextureWrapMode`.
- `RenderGraph3D`, `RenderGraphResource3D`, `RenderGraphPass3D`,
  `RenderGraphSchedule3D`, `GpuFramePacket3D`, `GpuMeshDrawBatch3D`, and
  `GpuShaderLanguage3D`.

## Scene graph and advanced rendering

`SceneGraph3D`, `SceneNode3D`, `CollectionRegistry3D`, `CollectionEntry3D`,
and `SceneColliderShape3D` provide hierarchical transforms, collections,
morph weights, and topology ordering. Advanced public types include
`EnvironmentIbl3D`, `LumenRadianceCache`, `NiagaraSystem3D`, `HiZPyramid`,
`NaniteClusterDag`, `TsrUpscaler`, and `AdaptiveFrameGovernor`.

## Audio output

`AudioOutputConfig`, `AudioOutputMetrics`, `AudioOutputBackend`,
`AudioDriverKind`, `AudioOutputState`, and `AudioOutputError` provide native
pull-mixer output. Key functions are `new_pull_mixer`, `start_native`,
`ingest_bus`, `mix_into_ring`, and `pull_interleaved_f32`; defaults are
48 kHz, two channels, and a bounded ring/voice budget.
