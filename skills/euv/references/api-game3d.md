# Game, 3D, asset and audio API

Source baseline: `euv` `0.73.13` at `f8131536bac6eff5b69c0d9d7957711681d58506`.

`core/src/game/` is a private source group whose public items are glob-re-exported
at the `euv-core` root and then by `euv`. Module names below are source paths,
not public Rust module paths. Names/signatures were checked against source;
GPU, Blender, audio-device, and cross-device execution were not verified.
There are no game-specific Cargo features; target `cfg` selects native drivers
and SIMD implementations.

## Source module map and root re-exports

The `game` group re-exports `algorithms`, `audio`, `audio_output`, `camera`,
`clock`, `deferred`, `ecs`, `engine3d`, `fluid`, `fluid_kit`, `input`, `pacing`,
`particles`, `physics`, `snapshot`, `surface`, `tilemap`, and `viewport`.

The `engine3d` group re-exports `animation`, `asset`, `blend`, `bvh`,
`city_eco`, `environment`, `gltf`, `jianlai`, `light_rig`, `lighting`, `lumen`,
`material`, `math`, `mesh`, `modeling`, `niagara`, `occlusion`, `physics`,
`quality`, `raytrace`, `renderer`, `rhi`, `scene_graph`, `texture`, `tsr`,
`vehicles`, and `world`.

## `.euv3d` assets and Blender inspection

- Package types: `Euv3dPackage`, `Euv3dPackageView`, `Euv3dHeader`,
  `Euv3dSectionEntry`, `Euv3dSectionKind`, `Euv3dBakeConfig`,
  `BakedAssetBundle3D`, `QuantizedVertex3D`, `QuantizedSkinVertex3D`,
  `QuantizedMeshlet3D`, and `Euv3dMipTailEntry`.
- `Euv3dPackageView::{from_bytes,section_entry,section_bytes}` and
  `Euv3dPackage::{bake_from_scene,decode_bytes}`. Both constructors/decoders
  return `Result<_, String>`; validate the error before using borrowed sections.
- Mesh tools: `simplify_mesh_qem`, `build_qem_lod_chain`,
  `build_spatial_meshlets`, and `build_local_mesh_bvh`.
- Format constants: `EUV3D_MAGIC`, `EUV3D_FORMAT_VERSION = 1`,
  `EUV3D_FORMAT_VERSION_V2 = 2`, `EUV3D_HEADER_BYTES = 64`,
  `EUV3D_SECTION_ENTRY_BYTES = 32`, `EUV3D_SECTION_ALIGNMENT = 64`,
  `EUV3D_DEFAULT_LOD_LEVELS = 4`, `EUV3D_LOD_RATIOS`,
  `EUV3D_V2_MESHLET_MAX_TRIS = 64`, `EUV3D_V2_MIP_TAIL_MAX_DIM = 32`,
  `EUV3D_V2_VERTEX_STRIDE_BYTES = 24`,
  `EUV3D_V2_SKIN_STRIDE_BYTES = 16`, and
  `EUV3D_V2_MESHLET_STRIDE_BYTES = 64`.
- `.blend`: `BLEND_MAGIC`, `BlendCompression`, `BlendBlockKind`, `BlendHeader`,
  `BlendBlockSummary`, `BlendDnaSchemaSummary`, `BlendInspectionReport`,
  `BlendInspector`, `BlendSdnaTable`, `inspect_blend_bytes`,
  `parse_blend_bytes`, and `detect_blend_compression`.

The CLI path is `euv blender inspect|import|bake|cook|pack|watch|live-sync`;
see [Blender API](api-blender.md).

## glTF/GLB import

Public types include `GltfBufferResolver`, `MemoryGltfResolver`,
`DirectoryGltfResolver`, `ImportedScene3D`, `ImportedModel3D`,
`ImportedSkin3D`, `ImportedAnimationSampler3D`, `ImportedAnimationChannel3D`,
`ImportedAnimationClip3D`, `ImportedCamera3D`, `ImportedLight3D`,
`GltfMaterialExtensionData`, `GltfInterpolationMode`, `GltfAnimationPath`,
`GltfCameraProjection`, and `GltfLightKind`.

Entry points:

- `parse_gltf_document(json_source, glb_bin_chunk, resolver)`.
- `parse_glb_bytes(bytes)`.
- `parse_gltf_or_glb_bytes(bytes, resolver)`.
- `ModelImporter3D::{import,import_bytes,parse_obj,parse_obj_with_mtl,parse_gltf_json}`.

All return `Result<_, String>`; `.gltf` files with external buffers need a
resolver that can supply those buffers.

## Core game runtime

- Scene/viewport: `GameScene`, `GameEngineHost`, and `GameRenderContext`.
  `GameScene` requires `fixed_update(dt, input)` and `render(alpha, ctx)`;
  `update` is optional. `GameRenderContext` exposes viewport sizing, rect/text/
  image/triangle/sprite drawing, tilemap/world/snapshot/particle rendering,
  debug colliders, GPU composite targets, pooled-frame blits, and GPU scene-pass
  submission. `GameEngineHost::{new,with_resume_defer_frames,set_resume_defer_frames,pending_resume_defer_frames,is_resume_defer_active,freeze,resume_clean,last_gpu_composite,take_last_gpu_composite,set_paused,is_paused,active_viewport_bounds,collect_active_viewport_bounds,ingest_event,step_ns,step_decoupled_ns,step,mark_viewports_dirty,step_paced,set_virtual_stick,press_key,release_key,mount_viewport}`.
- Input: `InputState`, `ActionMap`, `GameAction`, `KeyBitset`, and
  `ButtonBitset`. Use edge-aware queries such as `is_key_just_pressed` only
  after `begin_frame`/event ingestion.
- Clock/pacing: `FrameClock`, `SimPresentFrame`, `FixedTimestep3DSession`,
  `FramePacingController`, `PacingDecision`, `FramePacingStats`,
  `FramePacingTrigger`, and `PacingAction`.
- 2D camera/ECS: `Camera2D`, `EntityId`, `EntityTransform`, `Velocity2D`,
  `RigidBody2D`, `Collider2D`, `Sprite2D`, `EntityRecord`, `EntityColdMeta`, and
  `GameWorld`. `GameWorld` exposes spawn/despawn, entity access, SoA sync,
  lifetime ticking, and tag counts.
- Physics/particles/tilemap: `PhysicsWorld2D`, `PhysicsConfig`,
  `CollisionEvent`, `RaycastQuery2D`, `RaycastHit`, `PhysicsStepStats`,
  `ParticleSystem`, `Particle`, `ParticleEmitterConfig`, `TileMap`,
  `TilePaletteEntry`, `TileRunBatch`, `TileMapChunkBatch`, `SpriteSheet`, and
  `SpriteAnimator`.
- Snapshots: `InterpolatableState`, `DoubleBufferedSnapshot`,
  `World2DSnapshot`, `World3DSnapshot`, `EntityPose2D`, `ObjectPose3D`,
  `SkeletonPoseSnapshot`, `DiscreteGameEvent`, and
  `DiscreteGameEventKind`.
- Surface/composite: `GpuTextureHandle`, `GpuCompositeDescriptor`,
  `GpuCompositeTarget`, `RenderBufferPool`, `PooledFrameRef`,
  `PooledFrameLease`, `GpuSharedSurface`, `SharedGpuCompositeReceipt`,
  `GpuTextureFormat`, and `ViewportPresentPath`.

## Deferred scene hydration

`DeferredGameScene<SceneType, BundleType = SceneType>` wraps a `GameScene` and
defers heavy initialization off Frame 0.

- `DeferredSceneConfig::{default,new,with_entry_defer_frames,with_background_loading,with_loading_colors}`.
- `DeferredGameScene::{new,from_scene_builder,with_fast_ready_check,with_bg_enabled_flag,with_on_state_change,with_loading_renderer,state,is_ready,inner,inner_mut,hydrate_now}`.
- `DeferredSceneState` and callback aliases `DeferredBundleBuilder`,
  `DeferredSceneInstaller`, `DeferredFastReadyCheck`, `DeferredStateCallback`,
  and `DeferredLoadingRenderer`.
- Defaults: `DEFAULT_DEFERRED_ENTRY_FRAMES = 1`,
  `DEFAULT_DEFERRED_RESUME_FRAMES = 1`, and
  `DEFAULT_DEFERRED_LOADING_TITLE`.

`BundleType` must be `Send + 'static`; the installer runs on the UI thread.
Background loading defaults off on `wasm32`.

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
only when shared; setters install a new `Arc` and return the world for chaining.
`mesh_local_bvhs` remains internal. Prefer `register_mesh`, normal world
mutation, and `ensure_bvh` over arbitrary acceleration-structure replacement.

Evidence: `core/src/game/engine3d/world/struct.rs`, `world/impl.rs`, and
`ui/src/component/viewport3d/impl.rs`.

## Materials, lighting, textures and RHI

- `PrincipledMaterial3D`, `TextureSlot3D`, `TextureTransform3D`,
  `GpuMaterialData3D`, `AlphaMode3D`, and
  `PrincipledMaterial3D::from_legacy_pbr` for `PbrMaterial` conversion.
- `PointLight3D`, `SpotLight3D`, `AreaLight3D`, `LightClusterGrid3D`,
  `VsmCascade`, and `VirtualShadowMap`.
- `Texture2D3D`, `TextureSampler3D`, `TextureMipLevel3D`, `TextureColorSpace`,
  `TextureFilterMode`, and `TextureWrapMode`.
- `RenderGraph3D`, `RenderGraphResource3D`, `RenderGraphPass3D`,
  `RenderGraphSchedule3D`, `RenderPassKind3D`, `GpuFramePacket3D`,
  `GpuFramePacketScratch3D`, `GpuMeshDrawBatch3D`, `GpuInstanceData3D`, and
  `GpuShaderLanguage3D`.
- Mesh/math: `Mesh3D`, `MeshLodChain`, `Meshlet3D`, `Vertex3D`, `PbrMaterial`,
  `ModelFormat`, `Vec2`, `Vec3`, `Vec4`, `Quat`, `DualQuat`, `Mat4`,
  `AxisAlignedBox3D`, `Ray3D`, `Frustum3D`, and `Camera3D`.

## Scene graph, animation and advanced rendering

- `SceneGraph3D`, `SceneNode3D`, `CollectionRegistry3D`, `CollectionEntry3D`,
  `SceneColliderShape3D`, and `BlenderExtrasTags3D`.
- Animation: `AnimationClip3D`, `AnimationMixer3D`, `SkeletonRig3D`,
  `Skin3D`, `Keyframe3D`, `JointTrack3D`, `NlaLayer3D`, `SkinningMode`,
  `NlaBlendMode`, and `NlaRepeatMode`.
- Advanced: `EnvironmentIbl3D`, `LumenRadianceCache`, `NiagaraSystem3D`,
  `HiZPyramid`, `NaniteClusterDag`, `TsrUpscaler`, `AdaptiveFrameGovernor`,
  `RenderQualityConfig`, `QualityPreset`, `ResolutionPreset`,
  `RayTracingMode`, and `UpscalerMode`.
- Physics: `PhysicsWorld3D`, `RigidBody3D`, and `RayHitPhysics3D`.

## Algorithms kit (`game::algorithms` source group)

- AI: `BehaviorTree`, `Blackboard`, `HierarchicalFsm`, `UtilityAiBrain`,
  `BoidsFlockSolver`, `BtNodeKind`, `BtStatus`, `BtValue`, `BtParallelPolicy`,
  `BtDecoratorKind`, `HfsmLifecycleEvent`, `HfsmStateDef`, `HfsmTransition`,
  `UtilityCurveKind`, `UtilityConsideration`, `UtilityActionDef`,
  `BoidsAgent3D`, `BoidsObstacle3D`, `BoidsWanderParams`, and `BoidsConfig`.
  Entry points include `BehaviorTree::{new,add_node,tick,reset}`,
  `HierarchicalFsm::{new,add_state,add_transition,start,current_state,trigger_event,update}`,
  `UtilityAiBrain::{new,add_action,active_action,evaluate}`, and
  `BoidsFlockSolver::{new,add_agent,add_obstacle,set_goal,step}`.
- Kinematics: `IkSolver3D::{solve_two_bone,solve_fabrik,solve_ccd}`,
  `GjkEpaSolver3D::{new,intersects,solve_penetration}`,
  `VerletClothSolver::{new,pin_particle,add_sphere_collider,add_plane_collider,step}`,
  `VerletRopeSolver`, `CameraRig3D`, `CameraRigMode`, `CameraRigConfig`,
  `CameraRigState`, and `ConvexShape3D`.
- Pathfinding/crowds: `GridPathfinder` (A*, Dijkstra, JPS and multi-goal),
  `GridPathResult`, `NavMesh2D`, `NavPolygon2D`, `NavPortal2D`, `FlowFieldGrid`,
  `OrcaCrowdSolver`, `OrcaAgent2D`, `OrcaLine2D`, `OrcaCrowdConfig`,
  `GridCoord`, `GridConnectivity`, and `GridSearchAlgorithm`.
- Procedural generation: `DeterministicRng`, `NoiseField` (Perlin, simplex,
  Worley, FBM, ridged, curl), `WfcSolver2D`, `WfcRuleSet`, `WfcResult2D`,
  `WfcDirection`, `PoissonDiskSampler`, `BspDungeonGenerator`,
  `BspDungeonMap`, `BspDungeonConfig`, `BspTileKind`, and `WorleyMetric`.
- Spatial: `Quadtree2D`, `Octree3D`, `SpatialHashGrid2D`,
  `SpatialHashGrid3D`, `Bounds2D`, `SpatialItem2D`, `SpatialItem3D`,
  `QuadtreeConfig`, and `OctreeConfig`.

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
  `CsmCascadeSlice3D`, `ForwardPlusLightGrid`, `LtcAreaLightEvaluator`,
  `PhysicalSky3D`, `DayNightCycle3D`, `PostFxPipeline3D`, `PostFxConfig3D`,
  `BloomConfig3D`, `AutoExposureConfig3D`, `ColorGradingConfig3D`,
  `ReflectionProbe3D`, `Sh9Probe3D`, `LightProbeGrid3D`, and volumetric fog
  types.
- `raytrace` exports `RaytraceSession`, `RaytraceConfig`, `RaytraceStats`,
  `RaytraceScene`, `RaytraceSceneBuilder`, `RtCamera`, `RtMaterial`,
  `RtLight`, `Blas3D`, `Tlas3D`, `RtHit`, `PathTraceIntegrator`,
  `WhittedIntegrator`, `RtaoIntegrator`, `HybridPreviewIntegrator`,
  `SvgfDenoiser`, `SvgfConfig`, `RtTonemapMode`, and `tonemap_hdr_to_rgba8`.
  `RaytraceSession::{new,render_progressive_step,render_full_pass,render_samples,rgba8_slice,hdr_slice}`
  is the main execution surface.
- `vehicles` exports `build_sculpted_vehicle`, `build_lamborghini_supercar`,
  `build_mustang_s650_supercar`, `build_npc_sedan`, `build_npc_coupe`,
  `build_npc_suv`, `SculptedVehicleKind`, and `VehicleWheelLayout3D`.
- `city_eco` exports `populate_city_ecosystem_and_furniture`,
  `step_city_ecosystem`, `CityEcosystemState3D`, `CityEcosystemSummary3D`,
  `TrafficLightPhase3D`, `TreeSpecies3D`, `RoadsideSignKind3D`, and
  `InteractivePropKind3D`.
- `jianlai` exports `JianlaiSceneController`, `JianlaiSceneHandles`,
  `JianlaiClothSim`, `JianlaiRigMetrics`, `JianlaiAction`, `JianlaiRenderMode`,
  `JianlaiDebugChannel`, `JianlaiStagePreset`, `JianlaiCameraPreset`,
  `build_jianlai_hero_scene`, `build_jianlai_sword_gallery_world`, and
  `build_jianlai_stress_vortex_world`.

## Fluid kit and gyro-fluid scene

`fluid_kit` re-exports Eulerian, ocean, SPH, surface-mesh and wake modules:

- `MacFluidGrid2D`, `MacFluidGrid3D`, `MacFluidConfig`,
  `AdvectionScheme`, and `PressureSolverMode`.
- `OceanSurface3D`, `OceanConfig`, `OceanOpticalConfig`, `OceanPreset`,
  `GerstnerWaveComponent`, `OceanPatchDesc`, `BuoyantHull3D`, and
  `BuoyantHullConfig`.
- `SphLiquidSolver3D`, `SphSolverConfig`, `SphSolidCollider`,
  `SphFluidEmitter`, `SphFluidDrain`, `SphParticle`, `SphSolverStats`,
  `FluidDomainMode`, and `SphColliderShape`.
- `LiquidSurfaceMesher`, `LiquidMesherConfig`, `LiquidRaster2DDesc`,
  `WaveHeightfield2D`, and `WaveHeightfieldConfig`.

`SphLiquidSolver3D::{from_config,spawn_particle,spawn_box_block,spawn_sphere_cluster,step,stats}`
is a minimal simulation path. Spawn methods report capacity-limited counts or
`false`; `step` clamps invalid/large delta values.

The `fluid` group exposes `LiquidFluidSolver`, `GyroLiquidGameScene`,
`GyroLiquidConfig`, `GyroLiquidStats`, `FluidSimSnapshot`, `BuoyantBody`,
`FluidBubble`, `FluidSensorMode`, `BuoyantBodyKind`, `LiquidOpticalRenderer`,
and water/material constants.

## Audio

- Command bus: `AudioBus`, `AudioCommand`, `SoundCue`, `AudioListener3D`, and
  `SpatialAudioSource3D`.
- Output: `AudioOutputConfig`, `AudioOutputMetrics`, `AudioOutputBackend`,
  `AudioDriverKind`, `AudioOutputState`, and `AudioOutputError`.
- Functions: `sanitize_pcm_sample`, `soft_limit_pcm_sample`,
  `equal_power_stereo_gains`, `new_pull_mixer`, `start_native`, `ingest_bus`,
  `mix_into_ring`, `pull_interleaved_f32`, and
  `unlock_web_audio_from_user_gesture`. `AudioOutputBackend::set_config` updates
  a running backend and returns `&mut Self`.
- Defaults: `DEFAULT_AUDIO_SAMPLE_RATE_HZ = 48_000`,
  `DEFAULT_AUDIO_CHANNELS = 2`, `DEFAULT_AUDIO_RING_FRAMES = 4_096`, and
  `DEFAULT_AUDIO_MAX_VOICES = 32`.

`start_native` selects CoreAudio AUHAL on macOS, CoreAudio RemoteIO on iOS,
Android AAudio, Linux ALSA, Windows WaveOut, OpenHarmony OHAudio, or browser
Web Audio. Other native targets return `AudioOutputError::DriverUnavailable`.
`new_pull_mixer` is the portable pull path; handle output errors and do not
assume a native driver is present. On Web, call
`unlock_web_audio_from_user_gesture()` synchronously from a user gesture; it is
a harmless `true` no-op on native targets.

Relevant source tests: `core/tests/game/`, `game_audio/`, `pcm_startup/`,
`algorithms_kit/`, `modeling_kit/`, `light_rig/`, `raytrace_engine/`,
`fluid_kit/`, `blender_assets/`, `blender_native/`, and `blender_runtime/`.
