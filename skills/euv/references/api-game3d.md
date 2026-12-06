# Game, 3D, asset and audio API

Source: `core/src/game/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures checked in source; GPU, Blender, and device execution were not verified.

## Source module map and root re-exports

The `game` source group glob-re-exports `algorithms`, `audio`,
`audio_output`, `camera`, `clock`, `ecs`, `engine3d`, `fluid`, `fluid_kit`,
`input`, `pacing`, `particles`, `physics`, `snapshot`, `surface`, `tilemap`,
and `viewport`.

The `engine3d` source group glob-re-exports `animation`, `asset`, `blend`,
`bvh`, `city_eco`, `environment`, `gltf`, `jianlai`, `light_rig`, `lighting`,
`lumen`, `material`, `math`, `mesh`, `modeling`, `niagara`, `occlusion`,
`physics`, `quality`, `raytrace`, `renderer`, `rhi`, `scene_graph`, `texture`,
`tsr`, `vehicles`, and `world`.

## `.euv3d` assets and Blender inspection

- `Euv3dPackage`, `Euv3dPackageView`, `Euv3dHeader`, `Euv3dSectionEntry`,
  `Euv3dSectionKind`, `Euv3dBakeConfig`, and `BakedAssetBundle3D`.
- `Euv3dPackageView::{from_bytes,section_entry,section_bytes}` and
  `Euv3dPackage::{bake_from_scene,decode_bytes}`, plus `simplify_mesh_qem`,
  `build_qem_lod_chain`, `build_spatial_meshlets`, and `build_local_mesh_bvh`.
- `BLEND_MAGIC`, `BlendCompression`, `BlendBlockKind`, `BlendHeader`,
  `BlendInspectionReport`, `BlendInspector`, `inspect_blend_bytes`, and
  `detect_blend_compression`.

The CLI path is `euv blender inspect|import|bake|cook|pack|watch|live-sync`;
see [Blender API](api-blender.md).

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

## Shared `World3D` state

`World3D` stores `mesh_library`, `bvh`, `dynamic_bvh`, and the internal
`mesh_local_bvhs` cache behind `Arc`. Cloning a world shares those allocations
until mutation. The nine public accessors cover the first three stores:

| Store | Immutable | Mutable (copy-on-write) | Replace |
|---|---|---|---|
| Mesh library | `get_mesh_library() -> &Vec<MeshLodChain>` | `get_mut_mesh_library() -> &mut Vec<MeshLodChain>` | `set_mesh_library(Vec<MeshLodChain>) -> &mut Self` |
| Static BVH | `get_bvh() -> &Bvh3D` | `get_mut_bvh() -> &mut Bvh3D` | `set_bvh(Bvh3D) -> &mut Self` |
| Dynamic BVH | `get_dynamic_bvh() -> &Bvh3D` | `get_mut_dynamic_bvh() -> &mut Bvh3D` | `set_dynamic_bvh(Bvh3D) -> &mut Self` |

These methods are infallible. Mutable accessors call `Arc::make_mut`, cloning
only when the allocation is shared; setters install a newly allocated `Arc`
and return the world for chaining. `mesh_local_bvhs` remains internal with no
public accessor. Prefer `register_mesh`, normal world mutation, and
`ensure_bvh` over arbitrary acceleration-structure replacement. UI inspector
summaries read meshes through `get_mesh_library()`.

Evidence: `core/src/game/engine3d/world/struct.rs`,
`core/src/game/engine3d/world/impl.rs`, and
`ui/src/component/viewport3d/impl.rs`.

## Algorithms kit (`game::algorithms`)

- AI: `BehaviorTree`, `Blackboard`, `HierarchicalFsm`, `UtilityAiBrain`,
  `BoidsFlockSolver`, `BtNodeKind`, `BtStatus`, `HfsmTransition`,
  `UtilityConsideration`, `UtilityActionDef`, `BoidsConfig`.
  Entry points include `BehaviorTree::{new,add_node,reset}`,
  `HierarchicalFsm::{new,add_state,add_transition,current_state}`,
  `UtilityAiBrain::{new,add_action,active_action}`, and
  `BoidsFlockSolver::{new,add_agent,add_obstacle,step}`.
- Kinematics: `IkSolver3D::{solve_two_bone,solve_fabrik,solve_ccd}`,
  `GjkEpaSolver3D::{new,intersects,solve_penetration}`,
  `VerletClothSolver::{new,pin_particle,step}`, `VerletRopeSolver`,
  `CameraRig3D`, `CameraRigMode`, `ConvexShape3D`.
- Pathfinding/crowds: `GridPathfinder` (A*, Dijkstra, JPS and multi-goal),
  `NavMesh2D`, `FlowFieldGrid`, `OrcaCrowdSolver`,
  `GridCoord`, `GridConnectivity`, `GridSearchAlgorithm`.
- Procedural generation: `DeterministicRng`, `NoiseField` (Perlin, simplex,
  Worley, FBM, ridged, curl), `WfcSolver2D`, `PoissonDiskSampler`,
  `BspDungeonGenerator`, `BspDungeonMap`, `WfcRuleSet`, `WorleyMetric`.
- Spatial: `Quadtree2D`, `Octree3D`, `SpatialHashGrid2D`,
  `SpatialHashGrid3D`, `Bounds2D`, `SpatialItem2D`, `SpatialItem3D`.

## Modeling, lighting and raytracing

- `modeling` exports primitive generators (`uv_sphere`, `icosphere`,
  `capsule`, `cylinder`, `cone`, `torus`, `rounded_box`, `geodesic_dome`,
  `plane_grid`), mesh operations (`merge_meshes`, `weld_vertices`,
  `decimate_mesh`, `compute_tangents`, `build_lod_chain`), spline tools
  (`Spline3D`, `extrude_profile`, `lathe_revolve`, `sweep_along_spline`,
  `loft_profiles`), `subdivide_catmull_clark`, `subdivide_loop`,
  `marching_cubes_to_mesh`, `SdfNode`, `HeightfieldTerrain`, `TerrainConfig`,
  `TerrainBiome`, `ArchKit`, `VehicleKit`, and procedural foliage helpers.
- `light_rig` exports `LightRig3D`, `RigDirectionalLight3D`,
  `RigPointLight3D`, `RigSpotLight3D`, `RigAreaLight3D`, `CsmCascadeSplits`,
  `ForwardPlusLightGrid`, `LtcAreaLightEvaluator`, `PhysicalSky3D`,
  `DayNightCycle3D`, `PostFxPipeline3D`, `BloomConfig3D`,
  `AutoExposureConfig3D`, `ColorGradingConfig3D`, `ReflectionProbe3D`,
  `Sh9Probe3D`, `LightProbeGrid3D`, and volumetric fog types.
- `raytrace` exports `RaytraceSession`, `RaytraceConfig`, `RaytraceScene`,
  `RaytraceSceneBuilder`, `RtCamera`, `RtMaterial`, `RtLight`, `Blas3D`,
  `Tlas3D`, `RtHit`, `PathTraceIntegrator`, `WhittedIntegrator`,
  `RtaoIntegrator`, `HybridPreviewIntegrator`, `SvgfDenoiser`,
  `RtTonemapMode`, and `tonemap_hdr_to_rgba8`.
  `RaytraceSession::{new,render_progressive_step,render_full_pass,
  render_samples,rgba8_slice,hdr_slice}` is the main execution surface.
- `vehicles` exports `build_sculpted_vehicle`, `build_lamborghini_supercar`,
  `build_mustang_s650_supercar`, `build_npc_sedan`, `build_npc_coupe`,
  `build_npc_suv`, `SculptedVehicleKind`, and `VehicleWheelLayout3D`.
- `city_eco` exports `populate_city_ecosystem_and_furniture`,
  `step_city_ecosystem`, `CityEcosystemState3D`, `TrafficLightPhase3D`,
  `TreeSpecies3D`, and `RoadsideSignKind3D`.
- `jianlai` exports the ink-scene controller and asset builders:
  `JianlaiSceneController`, `JianlaiSceneHandles`, `JianlaiClothSim`,
  `JianlaiAction`, `JianlaiRenderMode`, `build_jianlai_hero_scene`,
  `build_jianlai_sword_gallery_world`, `build_jianlai_stress_vortex_world`.

## Fluid kit

`fluid_kit` glob-re-exports Eulerian, ocean, SPH, surface-mesh and wake modules:
`MacFluidGrid2D`, `MacFluidGrid3D`, `MacFluidConfig`, `OceanSurface3D`,
`OceanConfig`, `OceanOpticalConfig`, `BuoyantHull3D`, `SphLiquidSolver3D`,
`SphSolverConfig`, `SphSolidCollider`, `SphFluidEmitter`, `SphFluidDrain`,
`LiquidSurfaceMesher`, `WaveHeightfield2D`, and their enums/configs.
`SphLiquidSolver3D::{from_config,spawn_particle,spawn_box_block,
spawn_sphere_cluster,step,stats}` is a minimal simulation path.

## Audio output

`AudioOutputConfig`, `AudioOutputMetrics`, `AudioOutputBackend`,
`AudioDriverKind`, `AudioOutputState`, and `AudioOutputError` provide native
pull-mixer output. Key functions are `new_pull_mixer`, `start_native`,
`ingest_bus`, `mix_into_ring`, and `pull_interleaved_f32`; defaults are
48 kHz, two channels, and a bounded ring/voice budget.
