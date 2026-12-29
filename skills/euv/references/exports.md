# Native public export index

Source: `euv` `0.73.13` at `f8131536bac6eff5b69c0d9d7957711681d58506`. This is a lookup index for the macOS ARM64 debug configuration, not a guarantee that a symbol is available on every target. It lists locally defined types, traits, aliases, functions, macros, statics and constants reachable from each library root. It omits associated items and foreign re-exports. Read the linked guides for signatures, examples and gates. Check [platforms](api-platform.md) separately for target-only APIs.

To trace a name, search this file for its exact spelling, open the indicated source directory, and follow the exports in the crate root. Source directories are not import paths. Import UI components from `euv_ui`; use `euv` for core and macros. On `wasm32` the facade additionally exports `console_error_panic_hook`, `js_sys`, `wasm_bindgen`, `wasm_bindgen_futures` and `web_sys`.

To recheck an export or a generated accessor, substitute the owning package in `cargo +nightly rustdoc -p euv-ui --lib -- -Z unstable-options --output-format json`. Start with the `root` entry in `target/doc/euv_ui.json`, follow public module and import edges, and inspect inherent implementations. Do not count unrelated dependency entries in `index` or infer release transport availability from debug metadata.

## euv-core

[Usage and constraints](api-core.md)

### `core/src/app/accounting/`

- const: `ACCOUNTING_DEFAULT_GRACE_MS`
- enum: `ResourceOwnerKind`, `ResourceRetentionClass`, `TrackedResourceKind`
- struct: `LeakedResourceEntry`, `ResourceAccountant`, `ResourceAccountingSnapshot`, `ResourceOwnerId`

### `core/src/app/gesture/`

- enum: `ActiveGesture`

### `core/src/app/prewarm/`

- const: `PREWARM_DEFAULT_MAX_MEMORY_BYTES`, `PREWARM_DEFAULT_MAX_TASKS`, `PREWARM_DEFAULT_MAX_UPLOAD_PER_FRAME`, `PREWARM_DEFAULT_STEP_BUDGET_US`
- enum: `PrewarmWorkKind`
- fn: `cached_window_hardware_probe`
- struct: `BackgroundTask`, `PrewarmContextKey`, `PrewarmedRouteArtifact`, `RoutePrewarmTask`, `RoutePrewarmer`

### `core/src/app/router/`

- const: `DEFAULT_ROUTE_PATH`
- struct: `Router`

### `core/src/app/runner/`

- enum: `FullRedrawReason`
- struct: `App`, `AppConfig`, `FramePhaseMetrics`, `FrameTelemetry`

### `core/src/app/service/`

- struct: `StorageStore`

### `core/src/app/telemetry/`

- const: `STARTUP_TIMESTAMP_UNSET`
- enum: `PresentOutcome`, `StartupStage`
- struct: `StartupTelemetry`

### `core/src/dynamic/contract/`

- const: `PRODUCT_CARD_ACTION_INC`, `PRODUCT_CARD_ACTION_SAVE`, `PRODUCT_CARD_INTERFACE_ID`, `PRODUCT_CARD_INTERFACE_VERSION`, `PRODUCT_CARD_STATE_SCHEMA_VERSION`, `PRODUCT_CARD_WIT_DEF`
- enum: `DynamicBindingSource`, `ProductCardEvent`
- struct: `ComponentInterfaceId`, `DynamicFrameMetrics`, `ProductCardContract`, `ProductCardProps`, `ResolvedContractBinding`, `SlotKey`
- trait: `DynamicComponentContract`

### `core/src/dynamic/crypto/`

- const: `RELEASE_SIGNATURE_PREFIX`, `SHA256_DIGEST_BYTES`, `SHA256_HEX_LEN`
- fn: `constant_time_eq`, `encode_sha256_hex`, `hmac_sha256_bytes`, `hmac_sha256_hex`, `is_valid_sha256_hex`, `sha256_bytes`, `sha256_hex`, `sign_release_payload`, `verify_release_signature`

### `core/src/dynamic/engine/`

- const: `DEFAULT_CANDIDATE_MAILBOX_CAPACITY`, `DEFAULT_HOT_UPDATE_CHANNEL`, `DEFAULT_HOT_UPDATE_SERVER_URL`, `DEFAULT_MAX_ARTIFACT_BYTES`, `DEFAULT_POLL_FALLBACK_SECS`, `DEFAULT_SSE_RECONNECT_MS`, `DEFAULT_UPDATE_HTTP_PORT`, `DEFAULT_UPDATE_HTTP_TIMEOUT_MS`, `ENV_EUV_PROXY_URL`
- const: `ENV_EUV_UPDATE_CACHE_DIR`, `ENV_EUV_UPDATE_CHANNEL`, `ENV_EUV_UPDATE_URL`, `ENV_HTTPS_PROXY`, `ENV_HTTPS_PROXY_LOWER`, `ENV_HTTP_PROXY`, `ENV_HTTP_PROXY_LOWER`, `HOT_UPDATE_CACHE_ACTIVE_MANIFEST`, `HOT_UPDATE_CACHE_BLOBS_DIR`
- const: `HOT_UPDATE_CACHE_PREV_MANIFEST`, `UPDATE_CACHE_RESTORE_SOURCE`, `UPDATE_WORKER_THREAD_NAME`
- enum: `WarmedArtifact`
- fn: `encode_proxy_basic_auth`, `parse_release_manifest_json`, `prepare_verified_release_from_blobs`, `resolve_proxy_env`, `resolve_proxy_env_from`, `start_updates`
- struct: `ActivationReport`, `CandidateMailbox`, `CrossRouteAction`, `DynamicReleaseRuntime`, `HotUpdateLiveStatus`, `HotUpdateProxyConfig`, `HttpReleaseTransport`, `PreparedReleaseCandidate`, `ReleaseGeneration`
- struct: `RoutePinHandle`, `UpdateClientConfig`, `UpdateWorkerHandle`
- trait: `ReleaseTransport`

### `core/src/dynamic/hub/`

- const: `DYNAMIC_BADGE_BG_HEX`, `DYNAMIC_BADGE_FG_HEX`, `DYNAMIC_BUTTON_BG_HEX`, `DYNAMIC_BUTTON_FG_HEX`, `DYNAMIC_CARD_BG_HEX`, `DYNAMIC_CARD_BORDER_HEX`, `DYNAMIC_DEFAULT_BADGE_RADIUS`, `DYNAMIC_DEFAULT_BUTTON_HEIGHT`, `DYNAMIC_DEFAULT_BUTTON_RADIUS`
- const: `DYNAMIC_DEFAULT_CARD_GAP`, `DYNAMIC_DEFAULT_CARD_PADDING`, `DYNAMIC_DEFAULT_CARD_RADIUS`, `DYNAMIC_DEFAULT_FONT_SIZE`, `DYNAMIC_DEFAULT_GRID_COLUMNS`, `DYNAMIC_DIVIDER_HEX`, `DYNAMIC_TEXT_FG_HEX`
- enum: `DynamicNodeKind`, `DynamicUpdateError`, `DynamicUpdateScope`
- fn: `compute_spec_checksum`, `current_dynamic_hub`, `mount_dynamic_spec`, `normalize_dynamic_route`
- struct: `DynamicActionEvent`, `DynamicComponentSlot`, `DynamicComponentUpdate`, `DynamicNodeSpec`, `DynamicPageOutlet`, `DynamicPageSlot`, `DynamicPageUpdate`, `DynamicStyleSpec`, `DynamicTelemetry`
- struct: `DynamicUpdateBundle`, `DynamicUpdateHub`

### `core/src/dynamic/manifest/`

- const: `DEFAULT_TRACK_DATA_V1`, `DEFAULT_TRACK_WASM_V1`, `DYNAMIC_EVENT_SCHEMA_V1`, `DYNAMIC_HOST_ABI_V1`, `DYNAMIC_MANIFEST_SCHEMA_V1`, `DYNAMIC_PROTOCOL_VERSION_V1`, `SSE_EVENT_RELEASE_ACTIVATED`
- enum: `ArtifactKind`, `DeliveryChannelMode`, `DynamicReleaseError`
- fn: `compute_route_transitive_hashes`, `default_track_for`, `format_artifact_key`
- struct: `BlobArtifact`, `ClientNegotiation`, `ReleaseActivatedEvent`, `ReleaseManifest`, `RouteManifest`

### `core/src/dynamic/state/`

- const: `DEFAULT_STATE_DELTA_HISTORY_CAP`, `DEFAULT_SWAP_MIN_FRAME_BUDGET_US`
- enum: `CommandOutcome`
- struct: `BusinessCommand`, `BusinessStateDelta`, `BusinessStateStore`, `ComponentUiStateSnapshot`, `DefaultStateMigrator`, `InFlightOperation`, `InteractionSafePoint`, `NestedStateSnapshot`, `OperationId`
- struct: `StableAddress`, `StateSubscription`
- trait: `StateMigrator`

### `core/src/dynamic/wasm/`

- const: `WASM_ABI_VERSION`, `WASM_BINARY_MAGIC`, `WASM_BINARY_VERSION`, `WASM_CUSTOM_META_SECTION`, `WASM_DEFAULT_MAX_BINARY_BYTES`, `WASM_DEFAULT_MAX_FUEL`, `WASM_DEFAULT_MAX_MEMORY_BYTES`, `WASM_DEFAULT_MAX_RETRIES`, `WASM_DEFAULT_TIMEOUT_MS`
- const: `WASM_EXPORT_ABI`, `WASM_EXPORT_ON_EVENT`, `WASM_EXPORT_RENDER`, `WASM_GLOBAL_ROOT_SLOT`, `WASM_IMPORT_EMIT_BUNDLE`, `WASM_IMPORT_EMIT_UI`, `WASM_IMPORT_LOG`, `WASM_IMPORT_MODULE_ENV`, `WASM_PAGE_BYTES`
- enum: `WasmDynamicError`, `WasmDynamicScope`, `WasmFaultKind`, `WasmLoadState`
- fn: `build_faulty_wasm`, `build_global_app_wasm`, `build_partial_widget_wasm`, `compute_wasm_checksum`, `compute_wasm_signature`, `execute_wasm_export`, `parse_wasm_binary`
- struct: `HttpWasmFetcher`, `RegistryWasmFetcher`, `RegistryWasmRecord`, `WasmCachedEntry`, `WasmDataSegment`, `WasmDownloadRequest`, `WasmDynamicManager`, `WasmDynamicTelemetry`, `WasmExecutionOutput`
- struct: `WasmFetchedPayload`, `WasmFuncSignature`, `WasmGlobalEntry`, `WasmImportEntry`, `WasmModuleBuilder`, `WasmMountedSnapshot`, `WasmParsedFunction`, `WasmParsedModule`, `WasmSandboxConfig`
- trait: `WasmFetcher`

### `core/src/font/atlas/`

- const: `GLYPH_ATLAS_DEFAULT_MAX_PAGES`, `GLYPH_ATLAS_DEFAULT_PAGE_DIM`, `GLYPH_ATLAS_DPI_HYSTERESIS_SLOTS`, `GLYPH_ATLAS_MIN_PAGE_DIM`
- struct: `GlyphAtlas`, `GlyphAtlasPage`, `GlyphPagePlacement`, `PackedMultiPageGlyphAtlas`

### `core/src/font/glyph/`

- const: `BITMAP_GLYPH_HEIGHT`, `BITMAP_GLYPH_WIDTH`, `GLYPH_ANALYTIC_MAX_PHYSICAL_PX`, `GLYPH_DIRECT_RASTER_MAX_PX`, `GLYPH_MIN_PHYSICAL_PX`, `GLYPH_SDF_CANONICAL_PX`, `GLYPH_SDF_DEFAULT_SPREAD_PX`, `MONOSPACE_ADVANCE_RATIO`, `PROPORTIONAL_ADVANCE_RATIO`
- fn: `build_glyph_sdf_field`, `evaluate_glyph_sdf`, `glyph_bitmap_rows`, `is_emoji_modifier`, `is_emoji_presentation_cluster`, `is_regional_indicator`, `is_zero_width_or_combining`, `measure_char_advance`, `measure_grapheme_advance`
- fn: `next_grapheme_boundary`, `prev_grapheme_boundary`, `rasterize_glyph`, `snap_grapheme_boundary`, `text_bold_advance_factor`
- struct: `GlyphKey`, `RasterizedGlyph`, `SdfGlyphField`

### `core/src/font/measurer/`

- struct: `DeterministicTextMeasurer`, `TextLayoutResult`, `TextLine`
- trait: `TextMeasurer`

### `core/src/font/shaping/`

- const: `TEXT_SHAPING_DEFAULT_BUDGET_BYTES`, `TEXT_SHAPING_MIN_BUDGET_BYTES`
- struct: `LineBreakKey`, `ShapedGlyphRun`, `TextShapingCache`, `TextShapingKey`

### `core/src/font/system/`

- const: `FONT_FAMILY_ANDROID_SYSTEM`, `FONT_FAMILY_APPLE_SYSTEM`, `FONT_FAMILY_DETERMINISTIC`, `FONT_FAMILY_HARMONY_SYSTEM`, `FONT_FAMILY_LINUX_SYSTEM`, `FONT_FAMILY_WEB_MONO`, `FONT_FAMILY_WEB_SYSTEM`, `FONT_FAMILY_WINDOWS_SYSTEM`, `FT_PIXEL_MODE_BGRA`
- const: `FT_PIXEL_MODE_GRAY`, `FT_PIXEL_MODE_GRAY2`, `FT_PIXEL_MODE_GRAY4`, `FT_PIXEL_MODE_MONO`, `WEB_GLYPH_STRIP_MAX_WIDTH`
- enum: `FontRenderBackend`
- fn: `decode_and_scale_freetype_color_strike`, `decode_freetype_bitmap_into`, `format_web_css_font`, `is_emoji_unicode`, `is_wide_unicode`, `measure_effective_char_advance`, `measure_effective_glyph_advance_phys`, `measure_effective_grapheme_advance`, `native_text_metrics_enabled`, `native_text_metrics_scale`
- fn: `pack_glyph_strip_placements`, `probe_system_font`, `rasterize_cluster_deterministic`, `rasterize_emoji_deterministic`, `rasterize_native_cluster`, `rasterize_native_glyph`, `rasterize_native_glyph_batch`, `rasterize_native_glyph_into`, `rasterize_unicode_deterministic`
- fn: `register_external_cluster_rasterizer`, `register_external_glyph_rasterizer`, `scale_rgba_bitmap_bilinear`, `set_native_text_metrics_enabled`, `set_native_text_metrics_scale`, `should_accept_native_glyph_bitmap`, `with_native_text_metrics`
- struct: `GlyphStripPlacement`, `NativeSystemFont`, `PackedGlyphAtlas`, `SystemFontInfo`, `WebCssFontCache`, `WebGlyphStripBatch`
- trait: `SystemFontProvider`
- type: `ExternalClusterRasterizerFn`

### `core/src/game/algorithms/ai/`

- enum: `BtDecoratorKind`, `BtNodeKind`, `BtParallelPolicy`, `BtStatus`, `BtValue`, `HfsmLifecycleEvent`, `UtilityCurveKind`
- struct: `BehaviorTree`, `Blackboard`, `BoidsAgent3D`, `BoidsConfig`, `BoidsFlockSolver`, `BoidsObstacle3D`, `BoidsWanderParams`, `HfsmStateDef`, `HfsmTransition`
- struct: `HierarchicalFsm`, `UtilityActionDef`, `UtilityAiBrain`, `UtilityConsideration`

### `core/src/game/algorithms/kinematics/`

- enum: `CameraRigMode`, `ConvexShape3D`
- struct: `CameraRig3D`, `CameraRigConfig`, `CameraRigState`, `CameraSplinePoint`, `GjkEpaContact3D`, `GjkEpaSolver3D`, `IkBoneConstraint`, `IkChainResult`, `IkSolver3D`
- struct: `IkTwoBoneResult`, `VerletClothSolver`, `VerletDistanceConstraint`, `VerletParticle3D`, `VerletPlaneCollider`, `VerletRopeSolver`, `VerletSphereCollider`

### `core/src/game/algorithms/pathfinding/`

- enum: `GridConnectivity`, `GridSearchAlgorithm`
- struct: `FlowFieldGrid`, `GridCoord`, `GridPathResult`, `GridPathfinder`, `NavMesh2D`, `NavPolygon2D`, `NavPortal2D`, `OrcaAgent2D`, `OrcaCrowdConfig`
- struct: `OrcaCrowdSolver`, `OrcaLine2D`

### `core/src/game/algorithms/procgen/`

- enum: `BspTileKind`, `WfcDirection`, `WorleyMetric`, `WorleyOutput`
- struct: `BspCorridorSegment`, `BspDoorway`, `BspDungeonConfig`, `BspDungeonGenerator`, `BspDungeonMap`, `BspRoomRect`, `DeterministicRng`, `NoiseField`, `PoissonDiskSampler`
- struct: `WfcResult2D`, `WfcRuleSet`, `WfcSolver2D`

### `core/src/game/algorithms/spatial/`

- struct: `Bounds2D`, `Octree3D`, `OctreeConfig`, `Quadtree2D`, `QuadtreeConfig`, `SpatialHashGrid2D`, `SpatialHashGrid3D`, `SpatialItem2D`, `SpatialItem3D`

### `core/src/game/audio/`

- enum: `SoundCue`
- struct: `AudioBus`, `AudioCommand`, `AudioListener3D`, `ContinuousAudioBed`, `SpatialAudioSource3D`

### `core/src/game/audio_output/`

- const: `DEFAULT_AUDIO_CHANNELS`, `DEFAULT_AUDIO_MAX_VOICES`, `DEFAULT_AUDIO_RING_FRAMES`, `DEFAULT_AUDIO_SAMPLE_RATE_HZ`
- enum: `AudioDriverKind`, `AudioOutputError`, `AudioOutputState`
- fn: `equal_power_stereo_gains`, `sanitize_pcm_sample`, `soft_limit_pcm_sample`, `unlock_web_audio_from_user_gesture`
- struct: `AudioOutputBackend`, `AudioOutputConfig`, `AudioOutputMetrics`, `GameAudioSession`

### `core/src/game/camera/`

- struct: `Camera2D`

### `core/src/game/clock/`

- const: `CLOCK_DEFAULT_FIXED_STEP_NS`, `CLOCK_DEFAULT_MAX_SUBSTEPS`
- struct: `FixedTimestep3DSession`, `FrameClock`, `SimPresentFrame`

### `core/src/game/deferred/`

- const: `DEFAULT_DEFERRED_ENTRY_FRAMES`, `DEFAULT_DEFERRED_LOADING_TITLE`, `DEFAULT_DEFERRED_RESUME_FRAMES`
- enum: `DeferredSceneState`
- struct: `DeferredGameScene`, `DeferredSceneConfig`
- type: `DeferredBundleBuilder`, `DeferredFastReadyCheck`, `DeferredLoadingRenderer`, `DeferredSceneInstaller`, `DeferredStateCallback`

### `core/src/game/ecs/`

- enum: `BodyKind`, `ColliderShape`, `EntityTag`, `EntityVisualShape`
- struct: `Collider2D`, `EntityColdMeta`, `EntityId`, `EntityRecord`, `EntityTransform`, `GameWorld`, `RigidBody2D`, `Sprite2D`, `Velocity2D`

### `core/src/game/engine3d/animation/`

- const: `SKIN_MAX_BONES`
- enum: `NlaBlendMode`, `NlaRepeatMode`, `SkinningMode`
- fn: `apply_morph_targets_into`, `sample_gltf_sampler_into`, `wrap_animation_time`
- struct: `AnimationClip3D`, `AnimationMixer3D`, `AnimationPoseScratch3D`, `JointTrack3D`, `Keyframe3D`, `NlaLayer3D`, `SkeletonJoint3D`, `SkeletonRig3D`, `Skin3D`
- struct: `SkinPaletteScratch3D`, `SkinWeight3D`

### `core/src/game/engine3d/asset/`

- const: `EUV3D_DEFAULT_LOD_LEVELS`, `EUV3D_FORMAT_VERSION`, `EUV3D_FORMAT_VERSION_V2`, `EUV3D_HEADER_BYTES`, `EUV3D_LOD_RATIOS`, `EUV3D_MAGIC`, `EUV3D_MESHLET_MAX_TRIS`, `EUV3D_MESHLET_MAX_VERTS`, `EUV3D_SECTION_ALIGNMENT`
- const: `EUV3D_SECTION_ENTRY_BYTES`, `EUV3D_V2_MESHLET_MAX_TRIS`, `EUV3D_V2_MESHLET_STRIDE_BYTES`, `EUV3D_V2_MIP_TAIL_MAX_DIM`, `EUV3D_V2_SKIN_STRIDE_BYTES`, `EUV3D_V2_VERTEX_STRIDE_BYTES`
- enum: `Euv3dSectionKind`
- fn: `build_local_mesh_bvh`, `build_qem_lod_chain`, `build_quantized_meshlets_v2`, `build_spatial_meshlets`, `decode_octahedral_i16`, `encode_octahedral_i16`, `f16_to_f32`, `f32_to_f16`, `simplify_mesh_qem`
- struct: `BakedAssetBundle3D`, `Euv3dBakeConfig`, `Euv3dHeader`, `Euv3dMipTailEntry`, `Euv3dPackage`, `Euv3dPackageView`, `Euv3dSectionEntry`, `QuantizedMeshlet3D`, `QuantizedSkinVertex3D`
- struct: `QuantizedVertex3D`

### `core/src/game/engine3d/blend/inspect/`

- const: `BLEND_CLASSIC_BHEAD4_BYTES`, `BLEND_CLASSIC_BHEAD8_BYTES`, `BLEND_CLASSIC_HEADER_BYTES`, `BLEND_LARGE_BHEAD_BYTES`, `BLEND_LARGE_HEADER_BYTES`, `BLEND_MAGIC`
- enum: `BlendBlockKind`, `BlendCompression`
- fn: `detect_blend_compression`, `inspect_blend_bytes`, `parse_blend_dna1`, `parse_blend_header`
- struct: `BlendBlockSummary`, `BlendDnaSchemaSummary`, `BlendHeader`, `BlendInspectionReport`, `BlendInspector`

### `core/src/game/engine3d/blend/scene/`

- fn: `parse_blend_bytes`

### `core/src/game/engine3d/blend/sdna/`

- struct: `BlendSdnaTable`

### `core/src/game/engine3d/blend/zstd/`

- fn: `decompress_zstd_frame`

### `core/src/game/engine3d/bvh/`

- struct: `Bvh3D`, `BvhNode3D`, `BvhTriangle`, `RayHit3D`, `RayPacket4`

### `core/src/game/engine3d/city_eco/`

- const: `CITY_ECO_BOIDS_SEED`, `CITY_ECO_STATIC_CLEARANCE_M`, `RIVER_BANK_CLEAR_HALF_WIDTH_M`, `RIVER_BANK_TOP_HALF_WIDTH_METERS`, `RIVER_BED_FLAT_HALF_WIDTH_METERS`, `RIVER_BED_MAX_DEPTH_ELEV`, `RIVER_BEND_FILLET_RADIUS_M`, `RIVER_ESTUARY_ABS_Z`, `RIVER_FOOTBRIDGE_Z`
- const: `RIVER_JUNCTION_NORTH_X`, `RIVER_JUNCTION_NORTH_Z`, `RIVER_JUNCTION_SOUTH_X`, `RIVER_JUNCTION_SOUTH_Z`, `RIVER_MAIN_BASE_X`, `RIVER_MEANDER_AMP_A`, `RIVER_MEANDER_AMP_B`, `RIVER_MEANDER_FREQ_A`, `RIVER_MEANDER_FREQ_B`
- const: `RIVER_ROAD_BRIDGE_Z`, `RIVER_WATER_HALF_WIDTH_M`, `RIVER_WATER_SURFACE_ELEV`, `TRAFFIC_CYCLE_TOTAL_SECS`, `TRAFFIC_PHASE_AMBER_SECS`, `TRAFFIC_PHASE_GREEN_SECS`, `VEHICLE_WATER_DRAG_RATE`, `VEHICLE_WATER_TOP_SPEED_MPS`
- enum: `InteractivePropKind3D`, `RoadsideSignKind3D`, `TrafficLightPhase3D`, `TreeSpecies3D`
- fn: `build_carved_city_ground_mesh`, `city_ground_mesh_surface_height`, `city_terrain_height`, `city_vehicle_ground_height`, `is_on_river_bridge_deck`, `mountain_terrain_height`, `populate_city_ecosystem_and_furniture`, `river_bed_height`, `river_center_x`
- fn: `river_channel_distance`, `river_signed_distance`, `sample_water_surface_at`, `step_city_ecosystem`
- struct: `CityEcosystemState3D`, `CityEcosystemSummary3D`, `CumulusCloudInstance3D`, `FlockingBirdInstance3D`, `InteractiveProp3D`, `TrafficSignalUnit3D`, `WindSwayProp3D`

### `core/src/game/engine3d/environment/`

- const: `IBL_DEFAULT_BRDF_LUT_SIZE`, `IBL_DEFAULT_SPECULAR_SIZE`, `IBL_SPECULAR_MIP_COUNT`
- fn: `aces_filmic_tonemap`, `agx_tonemap`, `compute_brdf_lut`, `eval_sh_l2_basis`, `hammersley_2d`, `importance_sample_ggx`, `kulla_conty_multiscatter_factor`, `octahedral_decode`, `octahedral_encode`
- fn: `sample_equirectangular_hdr`
- struct: `EnvironmentIbl3D`

### `core/src/game/engine3d/gltf/`

- const: `GLB_CHUNK_BIN`, `GLB_CHUNK_JSON`, `GLB_MAGIC`, `GLB_VERSION_2`
- enum: `GltfAnimationPath`, `GltfCameraProjection`, `GltfInterpolationMode`, `GltfLightKind`
- fn: `decode_meshopt_index_buffer`, `decode_meshopt_index_sequence`, `decode_meshopt_vertex_buffer`, `parse_glb_bytes`, `parse_gltf_document`, `parse_gltf_material_extensions`, `parse_gltf_or_glb_bytes`
- struct: `DirectoryGltfResolver`, `GltfMaterialExtensionData`, `ImportedAnimationChannel3D`, `ImportedAnimationClip3D`, `ImportedAnimationSampler3D`, `ImportedCamera3D`, `ImportedLight3D`, `ImportedScene3D`, `ImportedSkin3D`
- struct: `MemoryGltfResolver`
- trait: `GltfBufferResolver`

### `core/src/game/engine3d/jianlai/`

- const: `JIANLAI_ACTION_COUNT`, `JIANLAI_ACTION_LABELS`, `JIANLAI_BONE_COUNT`, `JIANLAI_BONE_NAMES`, `JIANLAI_BONE_PARENTS`, `JIANLAI_COLLECTION_ARMATURE`, `JIANLAI_COLLECTION_CLIFF`, `JIANLAI_COLLECTION_HERO`, `JIANLAI_COLLECTION_OUTLINES`
- const: `JIANLAI_COLLECTION_PROPS`, `JIANLAI_COLLECTION_VFX`, `JIANLAI_DEBUG_CHANNEL_COUNT`, `JIANLAI_DEBUG_CHANNEL_LABELS`, `JIANLAI_MYRIAD_SWORD_COUNT`, `JIANLAI_RENDER_MODE_COUNT`, `JIANLAI_RENDER_MODE_LABELS`, `JIANLAI_STRESS_VORTEX_COUNT`
- enum: `JianlaiAction`, `JianlaiCameraPreset`, `JianlaiDebugChannel`, `JianlaiRenderMode`, `JianlaiStagePreset`
- fn: `build_freestyle_outline_mesh`, `build_jianlai_bagua_terrace_mesh`, `build_jianlai_bagua_terrace_texture`, `build_jianlai_blade_rune_texture`, `build_jianlai_cliff_ink_texture`, `build_jianlai_cliff_pine_meshes`, `build_jianlai_cliff_terrain_mesh`, `build_jianlai_cloud_ribbon_mesh`, `build_jianlai_crescent_qi_mesh`
- fn: `build_jianlai_hero_mesh`, `build_jianlai_hero_scene`, `build_jianlai_jade_talisman_mesh`, `build_jianlai_karst_spire_mesh`, `build_jianlai_lantern_mesh`, `build_jianlai_lotus_pedestal_mesh`, `build_jianlai_monolith_spire_mesh`, `build_jianlai_nla_clips`, `build_jianlai_pavilion_pillars_mesh`
- fn: `build_jianlai_pavilion_roof_mesh`, `build_jianlai_robe_ink_texture`, `build_jianlai_scabbard_mesh`, `build_jianlai_shockwave_ring_mesh`, `build_jianlai_spirit_sword_mesh`, `build_jianlai_stress_vortex_world`, `build_jianlai_sword_gallery_world`, `build_jianlai_sword_trail_mesh`, `build_octahedral_bone_mesh`
- fn: `build_wireframe_cage_mesh`, `compute_jianlai_rest_world_positions`, `finalize_jianlai_mesh`, `jianlai_bone_parent`
- struct: `JianlaiClothSim`, `JianlaiRigMetrics`, `JianlaiSceneController`, `JianlaiSceneHandles`, `JianlaiStyleMaterialIds`

### `core/src/game/engine3d/light_rig/area_ltc/`

- const: `LTC_LUT_DIM`, `LTC_LUT_ENTRY_COUNT`
- fn: `clip_polygon_to_horizon`, `clip_quad_to_horizon`, `evaluate_ltc_segment_line_integral`, `integrate_edge_vector`, `integrate_ltc_polygon`, `ltc_tangent_frame`, `mul_mat3_vec3`
- struct: `LtcAreaLightEvaluator`, `LtcLutSample`

### `core/src/game/engine3d/light_rig/atmosphere/`

- const: `EARTH_ATMOSPHERE_RADIUS_M`, `EARTH_MIE_SCALE_HEIGHT_M`, `EARTH_OZONE_CENTER_ALT_M`, `EARTH_OZONE_HALF_WIDTH_M`, `EARTH_PLANET_RADIUS_M`, `EARTH_RAYLEIGH_SCALE_HEIGHT_M`
- fn: `cornette_shanks_mie_phase`, `procedural_night_starfield`, `ray_sphere_intersect`, `rayleigh_phase`, `solar_ephemeris_direction`
- struct: `DayNightCycle3D`, `PhysicalSky3D`

### `core/src/game/engine3d/light_rig/postfx/`

- const: `POSTFX_HISTOGRAM_BINS`, `POSTFX_MAX_BLOOM_MIPS`, `POSTFX_MAX_HDR_RADIANCE`
- enum: `ToneMapOperator3D`
- fn: `apply_color_grading`, `apply_tone_map`, `linear_to_srgb_f32`, `postfx_rgb_luminance`, `reinhard_tonemap`, `sanitize_hdr_rgb`, `soft_knee_bloom_prefilter`, `srgb_f32_to_u8`
- struct: `AutoExposureConfig3D`, `BloomConfig3D`, `BloomMipBuffer3D`, `ColorGradingConfig3D`, `PostFxConfig3D`, `PostFxPipeline3D`

### `core/src/game/engine3d/light_rig/probes/`

- const: `REFLECTION_PROBE_DEFAULT_FACE_SIZE`, `REFLECTION_PROBE_DEFAULT_MIP_COUNT`, `SH9_BAND_COUNT`
- fn: `accumulate_sh9_directional`, `cubemap_face_uv_to_dir`, `dir_to_cubemap_face_uv`
- struct: `CubeMapMip3D`, `LightProbeGrid3D`, `ReflectionProbe3D`, `Sh9Probe3D`

### `core/src/game/engine3d/light_rig/rig/`

- const: `CSM_MAX_CASCADES`, `FORWARD_PLUS_DEFAULT_MAX_LIGHTS_PER_CLUSTER`, `FORWARD_PLUS_DEFAULT_MAX_LOCAL_LIGHTS`, `FORWARD_PLUS_DEFAULT_NX`, `FORWARD_PLUS_DEFAULT_NY`, `FORWARD_PLUS_DEFAULT_NZ`
- enum: `ClusteredLightKind`, `RigAreaLightShape3D`, `SpotCookieMask`
- fn: `build_ortho_matrix`, `evaluate_cook_torrance_brdf`, `kelvin_to_linear_rgb`, `lagarde_attenuation`, `light_orthonormal_basis`, `sphere_intersects_aabb`
- struct: `ClusteredLightRef`, `CsmCascadeSlice3D`, `CsmCascadeSplits`, `CubeShadowFace3D`, `EmissiveMeshLight3D`, `EmissiveMeshSample3D`, `EmissiveTriangle3D`, `ForwardPlusLightGrid`, `LightRig3D`
- struct: `RigAreaLight3D`, `RigDirectionalLight3D`, `RigPointLight3D`, `RigSpotLight3D`

### `core/src/game/engine3d/light_rig/volumetric/`

- const: `VOLUMETRIC_DEFAULT_FROXEL_NX`, `VOLUMETRIC_DEFAULT_FROXEL_NY`, `VOLUMETRIC_DEFAULT_FROXEL_NZ`
- fn: `beer_lambert_transmittance`, `beer_powder_transmittance`, `henyey_greenstein_phase`
- struct: `VolumetricFogVolume3D`, `VolumetricScatterResult3D`

### `core/src/game/engine3d/lighting/`

- const: `LIGHT_CLUSTER_GRID_X`, `LIGHT_CLUSTER_GRID_Y`, `LIGHT_CLUSTER_GRID_Z`, `LIGHT_CLUSTER_MAX_LIGHTS`, `LIGHT_CLUSTER_MAX_PER_FROXEL`, `VSM_CASCADE_COUNT`, `VSM_CASCADE_FAR_EXTENT_M`, `VSM_CASCADE_NEAR_EXTENT_M`, `VSM_CSM_LAMBDA`
- const: `VSM_CSM_MAX_DISTANCE_M`, `VSM_DEFAULT_CASCADE_RES`
- enum: `AreaLightShape3D`
- struct: `AreaLight3D`, `LightClusterGrid3D`, `PointLight3D`, `SpotLight3D`, `VirtualShadowMap`, `VsmCascade`

### `core/src/game/engine3d/lumen/`

- struct: `LumenCacheCell`, `LumenCacheStats`, `LumenRadianceCache`, `LumenReprojectedProbe`

### `core/src/game/engine3d/material/`

- const: `GPU_MATERIAL_DATA_STRIDE_BYTES`, `GPU_MATERIAL_FLAG_ALPHA_BLEND`, `GPU_MATERIAL_FLAG_ALPHA_MASK`, `GPU_MATERIAL_FLAG_DOUBLE_SIDED`, `GPU_MATERIAL_FLAG_UNLIT`, `GPU_MATERIAL_NO_TEXTURE`, `PRINCIPLED_DEFAULT_ALPHA_CUTOFF`, `PRINCIPLED_DEFAULT_IOR`
- enum: `AlphaMode3D`
- fn: `dielectric_f0_from_ior`
- struct: `GpuMaterialData3D`, `PrincipledMaterial3D`, `TextureSlot3D`, `TextureTransform3D`

### `core/src/game/engine3d/math/`

- struct: `AxisAlignedBox3D`, `Camera3D`, `DualQuat`, `Frustum3D`, `Mat4`, `Quat`, `Ray3D`, `Vec2`, `Vec3`
- struct: `Vec4`

### `core/src/game/engine3d/mesh/`

- const: `VERTEX3D_STRIDE_BYTES`
- enum: `ModelFormat`, `SurfaceDetailMode`
- struct: `BoxMeshDesc`, `GroundPlaneDesc`, `ImportedModel3D`, `Mesh3D`, `MeshLodChain`, `MeshSkinInfluence3D`, `Meshlet3D`, `ModelImporter3D`, `MorphTarget3D`
- struct: `PbrMaterial`, `Vertex3D`

### `core/src/game/engine3d/modeling/arch_kit/`

- enum: `ArchStyle`, `VehicleBodyStyle`
- struct: `ArchKit`, `ArchwayConfig`, `BalconyConfig`, `BridgeConfig`, `ColumnConfig`, `CourtyardConfig`, `SkyscraperConfig`, `StaircaseConfig`, `VehicleConfig`
- struct: `VehicleKit`

### `core/src/game/engine3d/modeling/foliage/`

- enum: `TreeSpecies`
- fn: `generate_procedural_tree`, `generate_tree_from_grammar`
- struct: `LSystemGrammar`, `LSystemRule`, `ProceduralTreeConfig`, `ProceduralTreeResult`

### `core/src/game/engine3d/modeling/mesh_ops/`

- fn: `build_lod_chain`, `compute_tangents`, `decimate_mesh`, `generate_box_projected_uvs`, `merge_meshes`, `recompute_flat_normals`, `recompute_smooth_normals`, `transform_mesh`, `weld_vertices`

### `core/src/game/engine3d/modeling/primitives/`

- fn: `capsule`, `cone`, `cylinder`, `geodesic_dome`, `icosphere`, `plane_grid`, `prism`, `rounded_box`, `torus`
- fn: `uv_sphere`

### `core/src/game/engine3d/modeling/sdf_csg/`

- enum: `SdfNode`
- fn: `marching_cubes_to_mesh`

### `core/src/game/engine3d/modeling/spline_ops/`

- enum: `SplineKind`
- fn: `extrude_profile`, `lathe_revolve`, `loft_profiles`, `sweep_along_spline`, `triangulate_polygon_2d`
- struct: `Spline3D`, `SplineFrame3D`

### `core/src/game/engine3d/modeling/subdiv/`

- fn: `subdivide_catmull_clark`, `subdivide_loop`

### `core/src/game/engine3d/modeling/terrain/`

- enum: `TerrainBiome`
- struct: `HeightfieldTerrain`, `TerrainConfig`

### `core/src/game/engine3d/niagara/`

- struct: `NiagaraEmitterConfig3D`, `NiagaraSystem3D`

### `core/src/game/engine3d/occlusion/`

- struct: `HiZPyramid`, `NaniteClusterDag`, `NaniteClusterNode`, `NaniteCutContext`, `NaniteCutStats`

### `core/src/game/engine3d/physics/`

- struct: `PhysicsWorld3D`, `RayHitPhysics3D`, `RigidBody3D`

### `core/src/game/engine3d/quality/`

- enum: `AntiAliasingMode`, `QualityPreset`, `RayTracingMode`, `ResolutionPreset`, `UpscalerMode`
- struct: `RenderQualityConfig`

### `core/src/game/engine3d/raytrace/accel/`

- const: `RT_PRIMITIVE_INSTANCE_ID`, `RT_RAY_T_MAX`, `RT_RAY_T_MIN`
- enum: `RtPrimitiveShape`, `RtSdfOp`
- fn: `build_orthonormal_basis`, `intersect_triangle_moller_trumbore`, `orient_hit_normals`
- struct: `Blas3D`, `BlasNode3D`, `RtHit`, `RtInstance`, `RtLocalHit`, `RtPrimitive`, `RtTriangle`, `SdfSphereTracer`, `Tlas3D`
- struct: `TlasNode3D`

### `core/src/game/engine3d/raytrace/denoiser/`

- const: `SVGF_DEFAULT_ITERATIONS`, `SVGF_DEFAULT_PHI_DEPTH`, `SVGF_DEFAULT_PHI_LUMA`, `SVGF_DEFAULT_PHI_NORMAL`, `SVGF_MAX_ITERATIONS`
- fn: `compute_image_luminance_variance`, `svgf_edge_stopping_weight`
- struct: `RtGBuffer`, `SvgfConfig`, `SvgfDenoiser`, `TemporalAccumulator`

### `core/src/game/engine3d/raytrace/integrator/`

- const: `RT_DEFAULT_FIREFLY_CLAMP`, `RT_DEFAULT_MAX_BOUNCES`, `RT_DEFAULT_WHITTED_DEPTH`, `RT_SKY_DEPTH`
- enum: `RtIntegratorMode`
- fn: `fresnel_dielectric`, `fresnel_schlick`, `ggx_d`, `ggx_g1`, `ggx_g2`, `ggx_lambda`, `ggx_vndf_pdf`, `mis_weight_balance`, `mis_weight_power`
- fn: `refract_snell`, `rgb_luminance`, `sample_cosine_hemisphere`, `sample_ggx_vndf`, `sanitize_radiance`, `wang_hash`
- struct: `HybridPreviewIntegrator`, `PathTraceIntegrator`, `RtRayCounter`, `RtRng`, `RtSampleOutput`, `RtaoIntegrator`, `WhittedIntegrator`

### `core/src/game/engine3d/raytrace/scene/`

- const: `RT_DEFAULT_FOV_DEG`, `RT_DEFAULT_GLASS_IOR`, `RT_DEFAULT_WATER_IOR`
- enum: `RtEnvironment`, `RtLightKind`, `RtMaterialKind`
- fn: `concentric_sample_disk`, `halton_sequence`, `r2_subpixel_jitter`
- struct: `RaytraceScene`, `RaytraceSceneBuilder`, `RtCamera`, `RtLight`, `RtLightSample`, `RtMaterial`

### `core/src/game/engine3d/raytrace/session/`

- const: `RT_DEFAULT_EXPOSURE`, `RT_DEFAULT_SEED`, `RT_DEFAULT_TILE_SIZE`, `RT_DEFAULT_VIEWPORT_HEIGHT`, `RT_DEFAULT_VIEWPORT_WIDTH`
- enum: `RtTonemapMode`
- fn: `linear_to_srgb_u8`, `tonemap_hdr_to_rgba8`, `tonemap_pixel`
- struct: `RaytraceConfig`, `RaytraceSession`, `RaytraceStats`

### `core/src/game/engine3d/renderer/`

- struct: `RenderStats3D`, `Renderer3D`

### `core/src/game/engine3d/rhi/`

- const: `GLSL_ES3_ENGINE3D_COMPUTE_SHADER`, `GLSL_ES3_ENGINE3D_FRAGMENT_SHADER`, `GLSL_ES3_ENGINE3D_VERTEX_SHADER`, `GLSL_ES3_PBR_SCENE_FRAG_SHADER`, `GLSL_ES3_PBR_SCENE_VERT_SHADER`, `GLSL_ES3_PBR_SKY_FRAG_SHADER`, `GLSL_ES3_PBR_SKY_VERT_SHADER`, `HLSL_ENGINE3D_COMPUTE_SHADER`, `HLSL_ENGINE3D_PBR_SHADER`
- const: `HLSL_PBR_SCENE_SHADER`, `MSL_ENGINE3D_COMPUTE_SHADER`, `MSL_ENGINE3D_PBR_SHADER`, `MSL_PBR_SCENE_SHADER`, `PBR_DEBUG_VIEW_LIT`, `PBR_DEBUG_VIEW_LOD_HEATMAP`, `PBR_DEBUG_VIEW_MESHLETS`, `PBR_DEBUG_VIEW_MIP_RESIDENCY`, `PBR_INST_FLAG_ALPHA_BLEND`
- const: `PBR_INST_FLAG_DQS`, `PBR_INST_FLAG_MORPHED`, `PBR_INST_FLAG_SKINNED`, `PBR_MAX_LOCAL_LIGHTS`, `PBR_PSO_VARIANT_ALPHA_BLEND`, `PBR_PSO_VARIANT_OPAQUE`, `PBR_PSO_VARIANT_SKINNED`, `PBR_SCENE_UNIFORM_BYTES`, `WGSL_ENGINE3D_COMPUTE_SHADER`
- const: `WGSL_ENGINE3D_PBR_SHADER`, `WGSL_PBR_SCENE_SHADER`
- enum: `GpuShaderLanguage3D`, `RenderPassKind3D`
- fn: `build_pbr_scene_uniform_block`, `coalesce_pbr_batches_into`, `cull_aabb_batch4_simd`, `cull_meshlet_cones_batch4_simd`, `cull_meshlets_simd`, `decode_f16_to_f32`, `decode_oct_normal_i16`, `dequantize_vertex_3d`, `encode_f32_to_f16`
- fn: `encode_oct_normal_i16`, `pack_pbr_sort_key`, `pbr_scene_shader_source_pair`, `quantize_skin_vertex_3d`, `quantize_vertex_3d`
- struct: `GpuFramePacket3D`, `GpuFramePacketScratch3D`, `GpuInstanceData3D`, `GpuMeshDrawBatch3D`, `GpuPbrBatcherScratch3D`, `PbrSceneUniformBlock`, `PbrSortEntry3D`, `RenderGraph3D`, `RenderGraphPass3D`
- struct: `RenderGraphResource3D`, `RenderGraphSchedule3D`, `SimdAabbBatch4`, `SimdMeshletConeBatch4`

### `core/src/game/engine3d/scene_graph/`

- const: `SCENE_GRAPH_MAX_COLLECTIONS`
- enum: `SceneColliderShape3D`
- fn: `compute_scene_topo_order`
- struct: `BlenderExtrasTags3D`, `CollectionEntry3D`, `CollectionRegistry3D`, `SceneGraph3D`, `SceneNode3D`

### `core/src/game/engine3d/texture/`

- const: `TEXTURE_MAX_MIP_LEVELS`
- enum: `TextureColorSpace`, `TextureFilterMode`, `TextureWrapMode`
- fn: `downsample_mip_level`, `srgb_u8_to_linear`, `wrap_texture_coord`
- struct: `Texture2D3D`, `TextureMipLevel3D`, `TextureSampler3D`

### `core/src/game/engine3d/tsr/`

- struct: `AdaptiveFrameGovernor`, `FramePacingTelemetry3D`, `TsrFrameParams`, `TsrUpscaler`

### `core/src/game/engine3d/vehicles/`

- const: `LAMBORGHINI_EXHAUST_TIPS_XYZ`, `MUSTANG_S650_EXHAUST_TIPS_XYZ`
- enum: `SculptedVehicleKind`
- fn: `build_lamborghini_chassis_mesh`, `build_lamborghini_supercar`, `build_lamborghini_wheel_mesh`, `build_mustang_s650_chassis_mesh`, `build_mustang_s650_supercar`, `build_mustang_s650_wheel_mesh`, `build_npc_chassis_mesh`, `build_npc_coupe`, `build_npc_sedan`
- fn: `build_npc_suv`, `build_npc_wheel_mesh`, `build_sculpted_vehicle`, `lamborghini_exhaust_tips_local`, `lamborghini_wheel_layout`, `mustang_s650_exhaust_tips_local`, `mustang_s650_wheel_layout`, `npc_wheel_layout`
- struct: `VehicleWheelLayout3D`

### `core/src/game/engine3d/world/`

- const: `CAMERA_LABEL_AERIAL`, `CAMERA_LABEL_CHASE`, `CAMERA_LABEL_CINEMATIC_DOLLY`, `CAMERA_LABEL_CITY_DOWNTOWN`, `CAMERA_LABEL_CITY_DRONE`, `CAMERA_LABEL_CITY_RIVERFRONT`, `CAMERA_LABEL_CITY_SKYLINE`, `CAMERA_LABEL_COCKPIT`, `CAMERA_LABEL_FREE_FLY`
- const: `CAMERA_LABEL_HOOD`, `CAMERA_LABEL_ORBIT`, `CITY_EAST_OCEAN_MIN_X`, `CITY_GROUND_X_MAX`, `CITY_GROUND_X_MIN`, `CITY_GROUND_Z_MAX`, `CITY_GROUND_Z_MIN`, `CITY_LOOP_CENTER_X`, `CITY_LOOP_RADIUS`
- const: `CITY_LOOP_ROAD_HALF_WIDTH`, `CITY_LOOP_SIDEWALK_HALF_WIDTH`, `CITY_LOOP_STRAIGHT_HALF_Z`, `CITY_LOOP_TOTAL_LENGTH`, `DENSE_TOWER_MESH_NAME`, `LAMBORGHINI_EXHAUST_TIPS_LOCAL`, `MUSTANG_S650_EXHAUST_TIPS_LOCAL`, `TIME_LABEL_BRIGHT_NOON`, `TIME_LABEL_GOLDEN_SUNSET`
- const: `TIME_LABEL_MORNING_SUNRISE`, `TIME_LABEL_NEON_MIDNIGHT`, `WEATHER_LABEL_CLEAR_SUNNY`, `WEATHER_LABEL_MISTY_FOG`, `WEATHER_LABEL_PARTLY_CLOUDY`, `WEATHER_LABEL_RAINSTORM`
- enum: `BlenderLiveDelta3D`, `CameraMode3D`, `HeroVehicleStyle`, `TimeOfDayPreset3D`, `WeatherPreset3D`
- struct: `DirectionalLight3D`, `ImportModelDesc`, `MeshCollisionHit3D`, `OrientedBox3D`, `SceneCamera3D`, `SceneObject3D`, `ScenePickHit3D`, `SpawnObjectDesc`, `Transform3D`
- struct: `World3D`

### `core/src/game/fluid/renderer/`

- struct: `LiquidOpticalRenderer`

### `core/src/game/fluid/scene/`

- struct: `GyroLiquidGameScene`

### `core/src/game/fluid/sim/`

- const: `DEFAULT_VESSEL_HEIGHT_M`, `DEFAULT_VESSEL_WIDTH_M`, `FLOATING_ORB_DENSITY_KGM3`, `FLUID_DEFAULT_FILL_RATIO`, `FLUID_MAX_BUBBLES`, `FLUID_MAX_BUOYANT_BODIES`, `FLUID_MAX_FILL_RATIO`, `FLUID_MAX_PARTICLES`, `FLUID_MIN_FILL_RATIO`
- const: `ICE_DENSITY_KGM3`, `WATER_DYNAMIC_VISCOSITY_PAS`, `WATER_REFRACTIVE_INDEX`, `WATER_REST_DENSITY_KGM3`, `WATER_SURFACE_TENSION_NPM`
- enum: `BuoyantBodyKind`, `FluidSensorMode`
- struct: `BuoyantBody`, `FluidBubble`, `FluidSimSnapshot`, `GyroLiquidConfig`, `GyroLiquidStats`, `LiquidFluidSolver`

### `core/src/game/fluid_kit/eulerian/`

- const: `MAC_DEFAULT_CELL_SIZE_M`, `MAC_DEFAULT_DYE_DISSIPATION`, `MAC_DEFAULT_DYE_GRAVITY`, `MAC_DEFAULT_PRESSURE_ITERS`, `MAC_DEFAULT_TEMP_DISSIPATION`, `MAC_DEFAULT_THERMAL_BUOYANCY`, `MAC_DEFAULT_VORTICITY_EPSILON`, `MAC_MAX_GRID_DIM_2D`, `MAC_MAX_GRID_DIM_3D`
- const: `MAC_MIN_GRID_DIM`
- enum: `AdvectionScheme`, `PressureSolverMode`
- struct: `MacFluidConfig`, `MacFluidGrid2D`, `MacFluidGrid3D`

### `core/src/game/fluid_kit/ocean/`

- const: `OCEAN_DEFAULT_ABSORPTION_RGB`, `OCEAN_DEFAULT_CASCADES`, `OCEAN_DEFAULT_SEED`, `OCEAN_FRESNEL_F0`, `OCEAN_GRAVITY_MPS2`, `OCEAN_SEAWATER_DENSITY_KGM3`
- enum: `OceanPreset`
- struct: `BuoyantHull3D`, `BuoyantHullConfig`, `GerstnerWaveComponent`, `OceanConfig`, `OceanOpticalConfig`, `OceanOpticalSample`, `OceanPatchDesc`, `OceanSurface3D`, `OceanSurfaceSample`
- struct: `PontoonSamplePoint`

### `core/src/game/fluid_kit/sph3d/`

- const: `SPH_DEFAULT_GRAVITY_Y`, `SPH_DEFAULT_HASH_TABLE_SIZE`, `SPH_DEFAULT_MAX_PARTICLES`, `SPH_DEFAULT_REST_DENSITY`, `SPH_DEFAULT_SMOOTHING_RADIUS_2D`, `SPH_DEFAULT_SMOOTHING_RADIUS_3D`
- enum: `FluidDomainMode`, `SphColliderShape`
- struct: `SphFluidDrain`, `SphFluidEmitter`, `SphLiquidSolver3D`, `SphParticle`, `SphSolidCollider`, `SphSolverConfig`, `SphSolverStats`

### `core/src/game/fluid_kit/surface_mesh/`

- const: `LIQUID_MESHER_DEFAULT_INFLUENCE_RADIUS`, `LIQUID_MESHER_DEFAULT_ISO_LEVEL`, `LIQUID_MESHER_DEFAULT_VOXEL_SIZE`, `LIQUID_MESHER_MAX_GRID_DIM`
- struct: `LiquidMesherConfig`, `LiquidRaster2DDesc`, `LiquidSurfaceMesher`

### `core/src/game/fluid_kit/wake/`

- const: `WAKE_DEFAULT_CELL_SIZE_M`, `WAKE_DEFAULT_DAMPING`, `WAKE_DEFAULT_FOAM_DECAY`, `WAKE_DEFAULT_SPONGE_STRENGTH`, `WAKE_DEFAULT_SPONGE_WIDTH`, `WAKE_DEFAULT_WAVE_SPEED_MPS`, `WAKE_MAX_GRID_DIM`, `WAKE_MIN_GRID_DIM`
- struct: `WaveHeightfield2D`, `WaveHeightfieldConfig`

### `core/src/game/input/`

- enum: `GameAction`
- struct: `ActionMap`, `ButtonBitset`, `InputState`, `KeyBitset`

### `core/src/game/pacing/`

- const: `PACING_DEFAULT_DISPLAY_HZ`, `PACING_DEFAULT_FIXED_STEP_NS`, `PACING_DEFAULT_MAX_IN_FLIGHT`, `PACING_MAX_DISPLAY_HZ`, `PACING_MAX_FRAME_DT_SECS`, `PACING_MIN_DISPLAY_HZ`
- enum: `FramePacingTrigger`, `PacingAction`
- struct: `FramePacingController`, `FramePacingStats`, `PacingDecision`

### `core/src/game/particles/`

- struct: `Particle`, `ParticleEmitterConfig`, `ParticleSystem`

### `core/src/game/physics/`

- const: `COLLISION_LAYER_ALL`, `COLLISION_LAYER_ENEMY`, `COLLISION_LAYER_PICKUP`, `COLLISION_LAYER_PLAYER`, `COLLISION_LAYER_PROJECTILE`, `COLLISION_LAYER_WORLD`, `COLLISION_MASK_PLAYER_DEFAULT`, `DEFAULT_SPATIAL_CELL_SIZE`
- struct: `CollisionEvent`, `PhysicsConfig`, `PhysicsStepStats`, `PhysicsWorld2D`, `RaycastHit`, `RaycastQuery2D`

### `core/src/game/snapshot/`

- enum: `DiscreteGameEventKind`
- struct: `DiscreteGameEvent`, `DoubleBufferedSnapshot`, `EntityPose2D`, `ObjectPose3D`, `SkeletonPoseSnapshot`, `World2DSnapshot`, `World3DSnapshot`
- trait: `InterpolatableState`

### `core/src/game/surface/`

- const: `RENDER_POOL_DEFAULT_SLOTS`, `RENDER_POOL_MAX_SLOTS`, `RENDER_POOL_MIN_SLOTS`
- enum: `GpuTextureFormat`, `ViewportPresentPath`
- struct: `GpuCompositeDescriptor`, `GpuCompositeTarget`, `GpuSharedSurface`, `GpuTextureHandle`, `PooledFrameLease`, `PooledFrameRef`, `PooledRenderBufferSlot`, `RenderBufferPool`, `RenderBufferPoolStats`
- struct: `SharedGpuCompositeReceipt`

### `core/src/game/tilemap/`

- struct: `SpriteAnimator`, `SpriteSheet`, `TileMap`, `TileMapChunkBatch`, `TilePaletteEntry`, `TileRunBatch`

### `core/src/game/viewport/`

- fn: `take_recycled_ocean_scene_pass`, `take_recycled_pbr_scene_pass`, `take_recycled_world3d_scene_pass`
- struct: `GameEngineHost`, `GameRenderContext`
- trait: `GameScene`

### `core/src/layout/cache/`

- struct: `AvailableSpace`, `LayoutStats`, `LayoutTelemetry`, `SplitCacheStats`

### `core/src/layout/engine/`

- fn: `hit_test`
- struct: `LayoutEngine`

### `core/src/layout/parallel/`

- const: `PARALLEL_LAYOUT_MIN_CHILDREN`, `PARALLEL_LAYOUT_MIN_SUBTREE_NODES`, `PARALLEL_LAYOUT_TREE_THRESHOLD`
- fn: `simd_cull_pack_primitives_4x`, `simd_measure_ascii_advance`, `simd_translate_rect`, `simd_translate_rects_contiguous_4x`, `simd_translate_subtree_4x`
- struct: `ParallelLayoutSolver`, `ParallelLayoutStats`, `WorkerLayoutScratch`

### `core/src/layout/partition/`

- const: `DEFAULT_MAX_GPU_SUBTREE_DEPTH`, `DEFAULT_MAX_GPU_TEXT_WRAP_RATIO`, `DEFAULT_MIN_GPU_SUBTREE_NODES`
- enum: `GpuSubtreeRejectReason`, `LayoutBoundaryHint`, `SubtreeLane`
- fn: `build_gpu_compute_scene_from_subtree`, `evaluate_subtree_gpu_eligibility`, `is_node_gpu_layout_supported`, `is_wrapping_text_node`, `measure_subtree_metrics`
- struct: `LayoutBoundary`, `SubtreePartitionConfig`, `SubtreePartitionEntry`, `SubtreePartitionMetrics`, `SubtreePartitionPlan`, `SubtreePartitionPlanner`

### `core/src/layout/soa/`

- const: `DIRTY_SPAN_MERGE_GAP_BYTES`, `GPU_LAYOUT_FLAG_IS_PORTAL`, `GPU_LAYOUT_FLAG_IS_SCROLL`, `GPU_LAYOUT_FLAG_PREMEASURED_LEAF`, `GPU_LAYOUT_FLAG_WRAPPING_TEXT`, `GPU_LAYOUT_HEIGHT_MODE_SHIFT`, `GPU_LAYOUT_INDEX_NONE`, `GPU_LAYOUT_NODE_INPUT_BYTES`, `GPU_LAYOUT_NODE_OUTPUT_BYTES`
- const: `GPU_LAYOUT_WIDTH_MODE_SHIFT`, `GPU_SIZE_MODE_AUTO`, `GPU_SIZE_MODE_PERCENT`, `GPU_SIZE_MODE_PX`, `GPU_SIZE_MODE_VIEWPORT`, `GPU_SOA_FLAG_DIRTY`, `GPU_VISUAL_STYLE_INPUT_BYTES`
- enum: `SoaNodeKindTag`, `SoaSyncMode`
- fn: `encode_gpu_length`, `pack_gpu_layout_node_input`, `pack_gpu_visual_style_input`, `soa_kind_from_node_kind`
- struct: `DirtyBufferSpan`, `DirtySpanCoalescer`, `FlatBfsTopology`, `GpuLayoutNodeInput`, `GpuLayoutNodeOutput`, `GpuVisualStyleInput`, `SceneLayoutSoa`, `SoaTextSlice`

### `core/src/media/gif/`

- const: `GIF_DEFAULT_MAX_CACHE_BYTES`, `GIF_DEFAULT_MAX_CANVAS_BYTES`, `GIF_DEFAULT_MAX_PREDECODE_FRAMES`, `GIF_DEFAULT_MIN_DELAY_MS`, `GIF_DEFAULT_ZERO_DELAY_FALLBACK_MS`
- enum: `GifDisposalMethod`, `GifPlaybackStatus`, `GifVisibilityPolicy`
- struct: `GifDecodeConfig`, `GifDecodedFrame`, `GifDecoder`, `GifDirtyRect`, `GifEncodeFrameInput`, `GifEncoder`, `GifFrameDescriptor`, `GifStreamPlayer`

### `core/src/media/image/`

- const: `IMAGE_MAX_DECOMPRESSED_BYTES`, `IMAGE_MAX_DIMENSION`, `OPENEXR_SIGNATURE`, `PNG_SIGNATURE`
- enum: `DecodedImageFormat`
- fn: `build_srgb_to_linear_lut`, `compute_adler32`, `compute_crc32`, `decode_base64`, `decode_jpeg_rgba`, `decode_openexr_hdr`, `decode_png_rgba`, `decode_radiance_hdr`, `decode_raster_image_rgba`
- fn: `encode_jpeg_rgba`, `encode_png_rgba`, `f16_bits_to_f32`, `f32_to_f16_bits`, `inflate_deflate_raw`, `inflate_gzip`, `inflate_zlib`, `linear_f64_to_srgb_u8`, `resize_rgba_lanczos3`
- struct: `DecodedHdrImage`, `DecodedRgbaImage`

### `core/src/media/types/`

- enum: `AudioCodec`, `HtmlNodeKind`, `ImageFormat`, `MediaFit`, `MediaKind`, `PlaybackState`, `VideoCodec`
- struct: `AudioTrack`, `GifAnimation`, `HtmlBlock`, `HtmlDocument`, `ImageAsset`, `LivePhotoAsset`, `MediaCodecRegistry`, `MediaFrame`, `MediaMetadata`
- struct: `MediaSource`, `PdfDocument`, `PdfPage`, `SvgDocument`, `VideoTrack`

### `core/src/media/video/`

- const: `VIDEO_DEFAULT_MAX_LATE_US`, `VIDEO_DEFAULT_POOL_CAPACITY`, `VIDEO_DEFAULT_QUEUE_CAPACITY`, `VIDEO_MICROS_PER_SEC`, `VIDEO_PRESENT_TOLERANCE_US`, `VIDEO_SW_FRAME_MAGIC`, `VIDEO_SW_PACKET_DELTA_XOR`, `VIDEO_SW_PACKET_INTRA_RGBA`, `VIDEO_SW_PACKET_INTRA_YUV420P`
- enum: `AvSyncClockSource`, `ColorPrimaries`, `ColorRange`, `HardwareDecoderKind`, `MatrixCoefficients`, `TransferCharacteristics`, `VideoFrameBacking`, `VideoPixelFormat`, `VideoPresentDecision`
- enum: `VideoPresentOutcome`
- struct: `AvSyncScheduler`, `DecodedVideoFrame`, `EncodedVideoPacket`, `HardwareDecoderCapabilities`, `HardwareDecoderProbe`, `HardwareZeroCopyDecoder`, `Mp4BuilderSample`, `Mp4ContainerBuilder`, `Mp4Demuxer`
- struct: `Mp4Sample`, `Mp4TrackInfo`, `PooledVideoFrame`, `PtsFrameQueue`, `SoftwareVideoDecoder`, `VideoColorInfo`, `VideoDecoderConfig`, `VideoFramePool`, `VideoFramePoolStats`
- struct: `VideoGpuSurfaceHandle`, `VideoPlaybackPipeline`
- trait: `VideoDecoderBackend`

### `core/src/panic_forensics/`

- const: `ENV_EUV_PANIC_REPORT_PATH`, `PANIC_BREADCRUMB_RING_CAPACITY`, `PANIC_FORENSICS_RING_CAPACITY`, `PANIC_FORENSICS_STDERR_PREFIX`
- fn: `all_panic_forensics`, `drain_panic_forensics`, `format_unix_secs_utc`, `format_utc_timestamp_now`, `install_panic_forensics_hook`, `is_panic_forensics_installed`, `is_terminal_panic_restore_enabled`, `latest_panic_forensics`, `panic_forensics_count`
- fn: `record_runtime_breadcrumb`, `reset_runtime_breadcrumbs`, `set_terminal_panic_restore_enabled`, `snapshot_runtime_breadcrumbs`, `snapshot_runtime_context`, `update_runtime_context`
- struct: `PanicForensicsRecord`, `PanicRuntimeContext`, `RuntimeEventBreadcrumb`

### `core/src/parallel/`

- const: `ENGINE_WORKER_MAX_THREADS`, `ENGINE_WORKER_SPIN_LIMIT_ACTIVE`, `ENGINE_WORKER_SPIN_LIMIT_IDLE`
- enum: `EnginePoolState`
- fn: `engine_worker_active_spin_limit`, `engine_worker_pool_state`, `global_engine_worker_pool`, `is_engine_worker_pool_ready`, `set_engine_worker_spin_active`, `try_get_ready_engine_worker_pool`, `warm_engine_worker_pool_async`
- struct: `AlignedAtomicUsize`, `EngineWorkerPool`

### `core/src/platform/backend/`

- const: `ENV_EUV_PREFS_PATH`, `ENV_EUV_SYSTEM_THEME`, `GLSL_ES3_SCENE_3D_MESH_FRAG`, `GLSL_ES3_SCENE_3D_MESH_VERT`, `GLSL_ES3_SCENE_3D_SKY_FRAG`, `GLSL_ES3_SCENE_BOAT_FRAG`, `GLSL_ES3_SCENE_BOAT_VERT`, `GLSL_ES3_SCENE_FULLSCREEN_VERT`, `GLSL_ES3_SCENE_OCEAN_FRAG`
- enum: `DirectGpuScenePass`, `NativeEventWait`, `NativeLiveResizeAction`, `NativeModalToken`, `PlatformError`
- fn: `coalesce_window_events`, `compute_clamped_scissor_rect`, `create_native_platform`, `create_platform_for_kind`, `decode_utf16_wm_char`, `detect_current_platform`, `detect_linux_system_theme`, `detect_terminal_system_theme`, `dispatch_native_modal_tokens`, `drain_events_preserving_capacity`
- fn: `flatten_gpu_batches_into`, `install_live_resize_trampoline`, `load_prefs_json_map`, `normalize_damage_rects_into`, `notify_native_live_resize`, `pack_pbr_bone_matrices_into`, `pack_pbr_morph_deltas_into`, `pack_rgba_subrect_to_bgra_into`, `parse_colorfgbg_theme`
- fn: `parse_gtk_settings_ini_theme`, `parse_linux_theme_hints`, `parse_macos_appearance_name`, `parse_theme_mode_token`, `parse_windows_light_theme_registry`, `resolve_default_prefs_path`, `resolve_default_prefs_path_for`, `save_prefs_json_map_atomic`, `should_upload_atlas`
- struct: `GpuFrameSubmission`, `GpuOceanBoatVertex`, `GpuOceanScenePass`, `GpuPackedLocalLight`, `GpuPbrCullStats`, `GpuPbrDrawBatch`, `GpuPbrInstance3D`, `GpuPbrMeshBuffer`, `GpuPbrScenePass`
- struct: `GpuPresentReceipt`, `GpuTextureMipUpload`, `GpuWorld3dInstance`, `GpuWorld3dMeshBuffer`, `GpuWorld3dMeshRange`, `GpuWorld3dScenePass`, `GpuWorld3dVertex`, `LiveResizeTrampolineGuard`, `NativeEventBatch`
- struct: `PlatformStorageHandle`
- trait: `PlatformBackend`, `PlatformHostAdapter`, `PlatformLifecycleBridge`, `PlatformNavigation`, `PlatformStorage`

### `core/src/platform/harmony/`

- const: `HARMONY_DEVICE_AUTOMOTIVE`, `HARMONY_DEVICE_FOLDABLE`, `HARMONY_DEVICE_PC_2IN1`, `HARMONY_DEVICE_PHONE`, `HARMONY_DEVICE_TABLET`, `HARMONY_DEVICE_TV`, `HARMONY_DEVICE_WATCH`, `HARMONY_KEYCODE_0`, `HARMONY_KEYCODE_9`
- const: `HARMONY_KEYCODE_A`, `HARMONY_KEYCODE_ALT_LEFT`, `HARMONY_KEYCODE_ALT_RIGHT`, `HARMONY_KEYCODE_BACK`, `HARMONY_KEYCODE_CTRL_LEFT`, `HARMONY_KEYCODE_CTRL_RIGHT`, `HARMONY_KEYCODE_DEL`, `HARMONY_KEYCODE_DPAD_CENTER`, `HARMONY_KEYCODE_DPAD_DOWN`
- const: `HARMONY_KEYCODE_DPAD_LEFT`, `HARMONY_KEYCODE_DPAD_RIGHT`, `HARMONY_KEYCODE_DPAD_UP`, `HARMONY_KEYCODE_ENTER`, `HARMONY_KEYCODE_ESCAPE`, `HARMONY_KEYCODE_FORWARD_DEL`, `HARMONY_KEYCODE_META_LEFT`, `HARMONY_KEYCODE_META_RIGHT`, `HARMONY_KEYCODE_MOVE_END`
- const: `HARMONY_KEYCODE_MOVE_HOME`, `HARMONY_KEYCODE_PAGE_DOWN`, `HARMONY_KEYCODE_PAGE_UP`, `HARMONY_KEYCODE_SHIFT_LEFT`, `HARMONY_KEYCODE_SHIFT_RIGHT`, `HARMONY_KEYCODE_SPACE`, `HARMONY_KEYCODE_TAB`, `HARMONY_KEYCODE_Z`, `HARMONY_LIB_ACE_NAPI`
- const: `HARMONY_LIB_ACE_NDK`, `HARMONY_LIB_NATIVE_VSYNC`, `HARMONY_LIB_NATIVE_WINDOW`, `HARMONY_MEMORY_CRITICAL`, `HARMONY_MEMORY_LOW`, `HARMONY_MEMORY_MODERATE`, `HARMONY_MOUSE_BUTTON_LEFT`, `HARMONY_MOUSE_BUTTON_MIDDLE`, `HARMONY_MOUSE_BUTTON_RIGHT`
- const: `HARMONY_MOUSE_CANCEL`, `HARMONY_MOUSE_MOVE`, `HARMONY_MOUSE_PRESS`, `HARMONY_MOUSE_RELEASE`, `HARMONY_NW_OPT_GET_BUFFER_GEOMETRY`, `HARMONY_NW_OPT_SET_BUFFER_GEOMETRY`, `HARMONY_NW_OPT_SET_FORMAT`, `HARMONY_PIXEL_FMT_RGBA_8888`, `HARMONY_POINTER_STYLE_CROSSHAIR`
- const: `HARMONY_POINTER_STYLE_DEFAULT`, `HARMONY_POINTER_STYLE_FORBIDDEN`, `HARMONY_POINTER_STYLE_HAND_GRABBING`, `HARMONY_POINTER_STYLE_HAND_OPEN`, `HARMONY_POINTER_STYLE_HAND_POINTING`, `HARMONY_POINTER_STYLE_MOVE`, `HARMONY_POINTER_STYLE_NORTH_SOUTH`, `HARMONY_POINTER_STYLE_TEXT_CURSOR`, `HARMONY_POINTER_STYLE_WEST_EAST`
- const: `HARMONY_TOUCH_CANCEL`, `HARMONY_TOUCH_DOWN`, `HARMONY_TOUCH_MOVE`, `HARMONY_TOUCH_UP`
- enum: `HarmonyDeviceType`, `HarmonyFoldState`, `HarmonyGraphicsApi`, `HarmonyHostCommand`, `HarmonyLifecycleHook`, `HarmonyWindowMode`, `HostRenderChannel`
- fn: `harmony_copy_rgba_to_strided_buffer`, `harmony_cursor_to_pointer_style`, `harmony_keycode_to_euv`, `harmony_memory_level_to_pressure`, `harmony_mouse_button_to_euv`, `resolve_harmony_avoid_area`
- struct: `HarmonyAvoidArea`, `HarmonyDeviceProfile`, `HarmonyPlatform`, `HarmonyWindowRecord`, `HostChannelCapabilities`, `HostChannelSelection`, `HostVisualEquivalenceGate`, `OhBufferHandle`, `OhNapiEnv`
- struct: `OhNapiValue`, `OhNativeVSync`, `OhNativeWindow`, `OhNativeWindowBuffer`, `OhNativeXComponent`, `OhNativeXComponentCallback`, `OhNativeXComponentMouseCallback`, `OhNativeXComponentMouseEvent`, `OhNativeXComponentTouchEvent`
- struct: `OhNativeXComponentTouchPoint`, `OhRegion`, `OhRegionRect`

### `core/src/platform/headless/`

- struct: `HeadlessPlatform`, `HeadlessWindowRecord`

### `core/src/platform/info/`

- const: `ANDROID_ACTION_CANCEL`, `ANDROID_ACTION_DOWN`, `ANDROID_ACTION_MOVE`, `ANDROID_ACTION_POINTER_DOWN`, `ANDROID_ACTION_POINTER_UP`, `ANDROID_ACTION_UP`, `FALLBACK_REFRESH_RATE_HZ`, `FULLSCREEN_ACTION_OFF`, `FULLSCREEN_ACTION_ON`
- const: `HIGH_REFRESH_DEFAULT_HZ`, `MAX_REFRESH_RATE_HZ`, `MIN_REFRESH_RATE_HZ`, `PLATFORM_NAME_ANDROID`, `PLATFORM_NAME_HARMONY_OS`, `PLATFORM_NAME_HEADLESS`, `PLATFORM_NAME_IOS`, `PLATFORM_NAME_IPADOS`, `PLATFORM_NAME_LINUX`
- const: `PLATFORM_NAME_MACOS`, `PLATFORM_NAME_MINIAPP`, `PLATFORM_NAME_QUICKAPP`, `PLATFORM_NAME_TERMINAL`, `PLATFORM_NAME_TERMINAL_CLI`, `PLATFORM_NAME_WEARABLE`, `PLATFORM_NAME_WEB`, `PLATFORM_NAME_WINDOWS`, `PRO_MOTION_MIN_ACTIVE_HZ`
- enum: `DeviceFormFactor`, `PlatformKind`, `RawWindowHandle`
- fn: `compute_frame_pacing`, `parse_css_safe_area_px`, `parse_web_safe_area_css`, `resolve_mobile_safe_area`, `resolve_safe_area_from_px`, `sanitize_web_safe_area_insets`, `select_highest_refresh_mode`
- struct: `DisplayModeInfo`, `FramePacingConfig`, `MobileSessionLifecycle`, `PlatformCapabilities`, `TouchPointerTracker`

### `core/src/platform/macos/`

- enum: `MacOsPresentTimingSource`, `MacOsPresentationPath`
- fn: `macos_backing_scale_factor`, `macos_cf_string_preference`, `macos_display_link_tick_count`, `macos_display_refresh_rate_hz`, `macos_notify_system_theme_changed`, `macos_point_inside_content_bounds`, `macos_pointer_event_targets_unoccluded_window`, `macos_system_theme`, `macos_window_number_is_unoccluded`
- struct: `MacOsPlatform`, `MacOsPresentTelemetry`, `MacOsWindowRecord`

### `core/src/platform/miniapp/`

- const: `MINIAPP_CAPSULE_BOTTOM_GAP_DP`, `MINIAPP_GLOBAL_ALIPAY`, `MINIAPP_GLOBAL_BAIDU`, `MINIAPP_GLOBAL_DINGTALK`, `MINIAPP_GLOBAL_DOUYIN`, `MINIAPP_GLOBAL_FEISHU`, `MINIAPP_GLOBAL_HARMONY_ATOMIC`, `MINIAPP_GLOBAL_JD`, `MINIAPP_GLOBAL_KUAISHOU`
- const: `MINIAPP_GLOBAL_MEITUAN`, `MINIAPP_GLOBAL_QQ`, `MINIAPP_GLOBAL_TAOBAO`, `MINIAPP_GLOBAL_WECHAT`, `MINIAPP_GLOBAL_XHS`, `MINIAPP_VENDOR_ALIPAY`, `MINIAPP_VENDOR_BAIDU`, `MINIAPP_VENDOR_DINGTALK`, `MINIAPP_VENDOR_DOUYIN`
- const: `MINIAPP_VENDOR_FEISHU`, `MINIAPP_VENDOR_HARMONY_ATOMIC`, `MINIAPP_VENDOR_JD`, `MINIAPP_VENDOR_KUAISHOU`, `MINIAPP_VENDOR_MEITUAN`, `MINIAPP_VENDOR_QQ`, `MINIAPP_VENDOR_TAOBAO`, `MINIAPP_VENDOR_WECHAT`, `MINIAPP_VENDOR_XHS`
- enum: `MiniAppCanvasMode`, `MiniAppHostCommand`, `MiniAppLifecycleHook`, `MiniAppVendor`
- fn: `miniapp_memory_level_to_pressure`, `resolve_miniapp_safe_area`
- struct: `MiniAppCapsuleRect`, `MiniAppPlatform`, `MiniAppSystemInfo`, `MiniAppWindowRecord`

### `core/src/platform/quickapp/`

- const: `QUICKAPP_DESIGN_WIDTH_PX`, `QUICKAPP_FEATURE_CLIPBOARD`, `QUICKAPP_FEATURE_DEVICE`, `QUICKAPP_FEATURE_NETWORK`, `QUICKAPP_FEATURE_PROMPT`, `QUICKAPP_FEATURE_ROUTER`, `QUICKAPP_FEATURE_SENSOR`, `QUICKAPP_FEATURE_SHARE`, `QUICKAPP_FEATURE_STORAGE`
- const: `QUICKAPP_FEATURE_VIBRATOR`, `QUICKAPP_VENDOR_ALLIANCE`, `QUICKAPP_VENDOR_HUAWEI`
- enum: `QuickAppFeatureModule`, `QuickAppHostCommand`, `QuickAppLifecycleHook`, `QuickAppVendor`
- fn: `quickapp_design_px_to_dp`, `resolve_quickapp_safe_area`
- struct: `QuickAppDeviceMetrics`, `QuickAppPlatform`, `QuickAppWindowRecord`

### `core/src/platform/terminal/`

- const: `TERMINAL_DEFAULT_CELL_HEIGHT`, `TERMINAL_DEFAULT_CELL_WIDTH`, `TERMINAL_DEFAULT_COLS`, `TERMINAL_DEFAULT_ROWS`, `TERMINAL_SEQ_DISABLE_MOUSE`, `TERMINAL_SEQ_DISABLE_PASTE`, `TERMINAL_SEQ_ENABLE_MOUSE`, `TERMINAL_SEQ_ENABLE_PASTE`, `TERMINAL_SEQ_ENTER_ALT_SCREEN`
- const: `TERMINAL_SEQ_HIDE_CURSOR`, `TERMINAL_SEQ_LEAVE_ALT_SCREEN`, `TERMINAL_SEQ_RESET_SGR`, `TERMINAL_SEQ_SHOW_CURSOR`, `TERMINAL_VENDOR_CLI`, `TERMINAL_VENDOR_TUI`, `TERMINAL_WHEEL_SCROLL_STEP_PX`
- enum: `TerminalColorCapability`, `TerminalHostMode`, `TerminalStreamKind`
- fn: `terminal_fd_is_tty`, `terminal_install_sigwinch_handler`, `terminal_probe_tty`, `terminal_query_pty_size`, `terminal_read_pty_bytes`, `terminal_signal_sigwinch_wakeup`, `terminal_take_sigwinch_resized`, `terminal_wait_pty_event`
- struct: `TerminalCellMetrics`, `TerminalInputParser`, `TerminalPlatform`, `TerminalRawGuard`, `TerminalTtyProbe`, `TerminalWindowRecord`

### `core/src/platform/viewport/`

- const: `DEFAULT_MAX_SURFACE_AREA`, `DEFAULT_MAX_TEXTURE_DIM`, `MIN_SURFACE_TILE_DIM`, `VIEWPORT_LOGICAL_EPSILON`, `VIEWPORT_SCALE_MAX`, `VIEWPORT_SCALE_MIN`
- fn: `clamp_viewport_scale`, `compute_effective_tile_dims`, `compute_lossless_physical_dim`
- struct: `SurfaceTileLimit`, `SurfaceTileRect`, `TileHitResult`, `TiledSurfacePlan`, `ViewportMetrics`

### `core/src/platform/wearable/`

- const: `WEARABLE_AOD_REFRESH_HZ`, `WEARABLE_CROWN_PIXELS_PER_DETENT`, `WEARABLE_INTERACTIVE_REFRESH_HZ`, `WEARABLE_MAX_COMPACT_SCALE`, `WEARABLE_MIN_COMPACT_SCALE`, `WEARABLE_REF_DIAL_DP`, `WEARABLE_VENDOR_GARMIN`, `WEARABLE_VENDOR_GENERIC`, `WEARABLE_VENDOR_HARMONY_WATCH`
- const: `WEARABLE_VENDOR_HYPEROS_VELA`, `WEARABLE_VENDOR_OPPO_WATCH`, `WEARABLE_VENDOR_VIVO_WATCH`, `WEARABLE_VENDOR_WATCH_OS`, `WEARABLE_VENDOR_WEAR_OS`, `WEARABLE_VENDOR_ZEPP_OS`
- enum: `WearableAmbientMode`, `WearableCrownMode`, `WearableHardwareGesture`, `WearableShape`, `WearableVendor`
- fn: `compute_wearable_compact_scale`, `compute_wearable_safe_area`
- struct: `WearableCrownInput`, `WearablePlatform`, `WearableProfile`, `WearableWindowRecord`

### `core/src/reactive/effect/`

- struct: `Effect`

### `core/src/reactive/event_bus/`

- struct: `EventBus`
- trait: `CustomEvent`

### `core/src/reactive/id/`

- struct: `EffectId`, `MemoId`, `ScopeId`, `SignalId`, `SlotId`

### `core/src/reactive/memo/`

- struct: `Memo`

### `core/src/reactive/runtime/`

- enum: `DependencyId`, `NodeState`, `SubscriberId`
- fn: `batch`, `flush_effects`, `on_cleanup`, `reactive_graph_metrics`, `reactive_stats`, `reset_reactive_runtime`, `untracked`
- struct: `ReactiveGraphMetrics`, `ReactiveRuntime`, `ReactiveStats`

### `core/src/reactive/scope/`

- struct: `Scope`

### `core/src/reactive/selector/`

- struct: `Selector`

### `core/src/reactive/signal/`

- struct: `Signal`

### `core/src/reactive/state/`

- struct: `GlobalState`, `LocalState`

### `core/src/render/adaptive/`

- const: `DEFAULT_CONSECUTIVE_WINS_REQUIRED`, `DEFAULT_COOLDOWN_MS`, `DEFAULT_HANDOFF_PER_FRAME_BUDGET_MS`, `DEFAULT_HANDOFF_TIMEOUT_MS`, `DEFAULT_HANDOFF_WARMUP_STEPS`, `DEFAULT_INPUT_LATENCY_DEGRADE_RATIO`, `DEFAULT_MIN_DWELL_MS`, `DEFAULT_POST_COMMIT_FENCE_FRAMES`, `DEFAULT_PROBE_MIN_HEADROOM_RATIO`
- const: `DEFAULT_SUSTAINED_MISS_THRESHOLD`, `DEFAULT_SWITCH_COST_MS`, `DEFAULT_TELEMETRY_QUEUE_CAPACITY`, `DEFAULT_WINNER_CACHE_CAPACITY`, `EXEC_BACKOFF_BASE_MS`, `EXEC_BACKOFF_MAX_MS`, `EXEC_EWMA_ALPHA`, `EXEC_MIN_DWELL_MS`, `EXEC_PROBE_HEADROOM_RATIO`
- const: `EXEC_PROBE_MISS_STREAK`, `EXEC_REQUIRED_STREAK`, `EXEC_SWITCH_GAIN_RATIO`, `FRAME_BUDGET_MIN_SCALE_GPU`, `FRAME_BUDGET_MIN_SCALE_SOFTWARE`, `FRAME_BUDGET_SCALE_STEP`, `FRAME_BUDGET_WINDOW_SAMPLES`
- enum: `AdaptiveDecisionKind`, `AdaptiveSwitchMode`, `ExecutionLane`, `FaultEventKind`, `HandoffAbortReason`, `HandoffStage`, `ProbeTriggerReason`, `RenderBackendCandidate`, `SceneProfile`
- enum: `VisualEquivalenceFailure`
- fn: `compute_candidate_composite_cost_ms`, `hz_to_millihz`
- struct: `AdaptiveDecision`, `AdaptiveExecutionRouter`, `AdaptiveRenderRouter`, `AdaptiveRouterConfig`, `AdaptiveRouterSnapshot`, `AggregatedTelemetryWindow`, `BoundedTelemetryQueue`, `CandidateCapabilities`, `CandidateScore`
- struct: `ExecutionCostEstimate`, `ExecutionCostModel`, `ExecutionRouterDecision`, `ExecutionWorkloadFeatures`, `FrameBudgetStabilizer`, `HandoffBudgetConfig`, `HandoffCoordinator`, `HandoffFrameDescriptor`, `HostCapabilityProfile`
- struct: `RuntimeStateSnapshot`, `TelemetrySample`, `VisualEquivalenceContract`, `WinnerCache`, `WinnerCacheEntry`, `WinnerCacheKey`

### `core/src/render/buffer/`

- struct: `DamageRegion`, `Framebuffer`, `PixelBand`

### `core/src/render/command/`

- const: `INPUT_LEADING_CARET_CLEARANCE_PX`
- enum: `DrawCommand`
- struct: `DisplayList`, `PaintFragmentCache`, `PaintPass`

### `core/src/render/compute/`

- const: `GLSL_ES31_COMPUTE_LAYOUT_SHADER`, `GPU_COMPUTE_WORKGROUP_SIZE`, `GPU_DRAW_INDIRECT_ARGS_BYTES`, `GPU_HIT_TEST_MISS`, `GPU_INDIRECT_QUAD_VERTEX_COUNT`, `GPU_LAYOUT_ALIGN_SHIFT`, `GPU_LAYOUT_FLAG_CLIPS_CHILDREN`, `GPU_LAYOUT_FLAG_DIRTY`, `GPU_LAYOUT_FLAG_EMIT_VISUAL`
- const: `GPU_LAYOUT_FLAG_PREMEASURED`, `GPU_LAYOUT_FLAG_VISIBLE`, `GPU_LAYOUT_JUSTIFY_SHIFT`, `GPU_LAYOUT_MODE_MASK`, `GPU_LAYOUT_NO_PARENT`, `GPU_LEVEL_UNIFORM_BYTES`, `MSL_COMPUTE_LAYOUT_SHADER`, `WGSL_COMPUTE_LAYOUT_SHADER`
- enum: `GpuAlignMode`, `GpuComputeBackendKind`, `GpuJustifyMode`, `GpuLayoutMode`
- fn: `completed_gpu_fence`, `execute_cpu_reference_compute`, `last_gpu_compute_ns`, `last_gpu_render_ns`, `max_layout_output_error_px`, `pack_gpu_layout_flags`, `submitted_gpu_fence`
- struct: `GpuComputeDispatchResult`, `GpuComputeLayoutEngine`, `GpuComputeSceneInput`, `GpuDrawIndirectArgs`, `GpuLevelUniform`

### `core/src/render/config/`

- const: `DEFAULT_MAX_FPS`, `DEFAULT_MAX_FRAMES_IN_FLIGHT`, `DEFAULT_TILE_SIZE`, `MAX_ALLOWED_FRAMES_IN_FLIGHT`, `PIPELINED_MAX_FRAMES_IN_FLIGHT`
- enum: `AntialiasingMode`, `ColorSpace`, `GraphicsBackend`, `PresentMode`, `RenderMode`
- struct: `FrameStats`, `RenderConfig`

### `core/src/render/fallback/`

- const: `FALLBACK_CADENCE_TIERS_HZ`, `FALLBACK_DEFAULT_MIN_DWELL_MS`, `FALLBACK_DEFAULT_OVERRUN_STREAK`, `FALLBACK_DEFAULT_RECOVERY_RATIO`, `FALLBACK_DEFAULT_RECOVERY_STREAK`, `FALLBACK_MAX_RECOVERY_ATTEMPTS`
- enum: `FallbackAction`, `FallbackCpuReason`, `FallbackLadderStep`, `FallbackTrigger`, `FrameSubmitOutcome`, `RenderResourceKind`
- struct: `FallbackPolicyConfig`, `FallbackPolicyEngine`, `RenderResourceHandle`, `RenderSemanticsContract`, `SurfacePresentState`

### `core/src/render/gpu/`

- const: `GLSL_ES3_BACKDROP_BLUR_VERTEX_SHADER`, `GLSL_ES3_FLUID_OCEAN_FRAGMENT_SHADER`, `GPU_DEVICE_D3D12`, `GPU_DEVICE_FALLBACK`, `GPU_DEVICE_VULKAN`, `GPU_DEVICE_WEB`, `GPU_DRIVER_RING_SLOTS`, `HLSL_FLUID_OCEAN_SHADER`, `MOBILE_MAX_MULTI_UPLOAD_RECTS`
- const: `MOBILE_TIMING_UNOBSERVABLE_REASON_SIMULATOR`, `MOBILE_TIMING_UNOBSERVABLE_REASON_UNSUPPORTED`, `MOBILE_UPLOAD_COALESCE_PAD_PX`, `MOBILE_UPLOAD_FULL_FRAME_COVERAGE_THRESHOLD`, `MOBILE_UPLOAD_PER_RECT_OVERHEAD_BYTES`, `MSL_FLUID_OCEAN_SHADER`, `MSL_GPU_SCENE_SHADER`, `WEB_GL2_BLIT_FRAG_SHADER`, `WEB_GL2_BLIT_VERT_SHADER`
- const: `WGSL_FLUID_OCEAN_SHADER`
- enum: `MobileFailoverAction`, `MobilePresentPath`, `MobilePresentTimingSource`, `MobileSurfaceFault`, `MobileUploadStrategy`, `ShaderCompileState`, `ShaderProgramId`
- fn: `build_direct_gpu_frame_batch_from_batches`, `compile_display_list_direct_gpu_batch`, `damage_region_to_pixel_dirty_rects`, `default_native_gpu_backend`, `gles3_scissor_from_top_down`, `gles3_ui_instance_attribs`, `is_shader_precompile_in_flight`, `metal_binary_archive_allowed`, `metal_preferred_display_sync_enabled_for_mode`
- fn: `native_gpu_last_exec_ns`, `native_gpu_last_presented_ns`, `precompile_shaders`, `precompile_shaders_async`, `probe_native_gpu`, `release_native_gpu_handles`, `select_adaptive_upload_plan`, `shader_precompile_status`, `shader_program_cache_hash`
- fn: `submit_native_gpu_batches`
- struct: `AdaptiveUploadPlan`, `DirectGpuAtlasUpload`, `DirectGpuBatchRange`, `DirectGpuFrameBatch`, `Gles3InstanceAttribSpec`, `GpuAdapterInfo`, `MobileFailoverController`, `MobilePresentTelemetry`, `NativeGpuDriver`
- struct: `NativeGpuRingSlot`, `PixelDirtyRect`, `ShaderPrecompileReport`, `ShaderProgramCacheEntry`

### `core/src/render/graph/`

- const: `GPU_GLYPH_ATLAS_INITIAL_HEIGHT`, `GPU_GLYPH_ATLAS_INITIAL_WIDTH`, `GPU_GLYPH_ATLAS_MAX_DIM`, `GPU_GLYPH_ATLAS_PAD_PX`, `GPU_IMAGE_ATLAS_DEFAULT_SLOT_MAX_DIM`, `GPU_IMAGE_ATLAS_INITIAL_HEIGHT`, `GPU_IMAGE_ATLAS_INITIAL_WIDTH`, `GPU_IMAGE_ATLAS_MAX_DIM`, `GPU_IMAGE_ATLAS_PAD_PX`
- const: `RENDER_GRAPH_DEFAULT_MAX_IN_FLIGHT`, `RENDER_GRAPH_DIRTY_SPAN_GAP_BYTES`, `RENDER_GRAPH_MAX_BLUR_PASSES`
- enum: `RenderGraphPassKind`
- fn: `coalesce_dirty_buffer_spans`
- struct: `GpuGlyphPlacement`, `GpuImagePlacement`, `IncrementalGpuGlyphAtlas`, `IncrementalGpuImageAtlas`, `RenderGraph`, `RenderGraphExecutionReceipt`, `RenderGraphFramePlan`, `RenderGraphFrameTarget`, `RenderGraphPlanCounts`

### `core/src/render/hardware/`

- const: `GLSL_ES3_BACKDROP_BLUR_FRAGMENT_SHADER`, `GLSL_ES3_UI_FRAGMENT_SHADER`, `GLSL_ES3_UI_VERTEX_SHADER`, `GPU_BLUR_PASS_MODE_COPY`, `GPU_BLUR_PASS_MODE_DOWN`, `GPU_BLUR_PASS_MODE_UP`, `GPU_BLUR_UNIFORMS_BYTES`, `GPU_LAYER_UNIFORM_BYTES`, `GPU_PRIMITIVE_INSTANCE_BYTES`
- const: `GPU_QUAD_INSTANCE_BYTES`, `HLSL_BACKDROP_BLUR_SHADER`, `HLSL_UI_SHADER`, `MAX_QUADS_PER_BATCH`, `MSL_BACKDROP_BLUR_SHADER`, `MSL_UI_SHADER`, `WGSL_BACKDROP_BLUR_SHADER`, `WGSL_UI_SHADER`
- enum: `GpuPrimitiveKind`, `PrimKind`, `VectorSubKind`
- struct: `GpuBackdropBlurPass`, `GpuBatch`, `GpuBlurUniforms`, `GpuLayerUniform`, `GpuPrimitiveInstance`, `GpuQuadInstance`, `HardwareRenderer`, `RecordingGpuDriver`
- trait: `GpuDriver`

### `core/src/render/hybrid/`

- const: `HYBRID_MAX_SPARSE_COVERAGE_RATIO`, `HYBRID_MIN_COMPOSITE_OVERHEAD_MS`, `HYBRID_RGBA8_BYTES_PER_PIXEL`
- fn: `estimate_hybrid_net_gain`
- struct: `HybridCommandPartition`, `HybridNetGainEstimate`, `HybridRenderer`

### `core/src/render/pipeline/`

- enum: `ActiveRenderBackend`
- struct: `FontAtlasService`, `FrameRenderParams`, `Renderer`

### `core/src/render/ring/`

- const: `GPU_RING_DEFAULT_MAX_TOTAL_BYTES`, `GPU_RING_DEFAULT_SLOTS`, `GPU_RING_DEFAULT_SLOT_BYTES`, `GPU_TILE_CACHE_DEFAULT_BUDGET_BYTES`, `GPU_TILE_CACHE_MIN_BUDGET_BYTES`
- enum: `GpuAtlasPixelFormat`, `GpuRingAcquireResult`, `GpuUploadPriority`
- struct: `DeferredGpuReclaim`, `GpuResourceRing`, `GpuScrollTileEntry`, `GpuScrollTileKey`, `GpuStagingSlot`, `GpuTextureUploadRect`

### `core/src/render/software/`

- const: `BAND_WORKER_SPIN_LIMIT_ACTIVE`
- fn: `band_worker_active_spin_limit`, `circle_supersampled_coverage`, `composite_fill_and_border`, `fast_gaussian_shadow_falloff`, `gaussian_shadow_falloff`, `interleaved_gradient_noise`, `is_band_worker_pool_ready`, `quadrant_corner_radius`, `rounded_box_sdf`
- fn: `rounded_box_supersampled_coverage`, `sdf_coverage`, `snap_physical_rect`, `triangle_supersampled_coverage`, `warm_band_worker_pool_async`
- struct: `SoftwareRenderer`

### `core/src/render/staging/`

- const: `GPU_UPLOAD_BELT_MAX_BYTES_PER_FRAME`, `GPU_UPLOAD_BELT_MAX_TIME_US_PER_FRAME`, `GPU_UPLOAD_BELT_RING_SLOTS`, `GPU_UPLOAD_BELT_RING_SLOT_BYTES`
- enum: `GpuUploadKind`
- struct: `GpuStagedMipSlice`, `GpuStagingRingSlot`, `GpuUploadBelt`, `GpuUploadBeltTelemetry`, `GpuUploadTicket`

### `core/src/render/telemetry/`

- const: `TARGET_FRAME_INTERVAL_120HZ_MS`, `TARGET_FRAME_INTERVAL_144HZ_MS`, `TARGET_FRAME_INTERVAL_240HZ_MS`, `TARGET_FRAME_INTERVAL_60HZ_MS`, `UNOBSERVABLE_NOT_COLLECTED`, `UNOBSERVABLE_NO_COMPOSITOR_TIMING`, `UNOBSERVABLE_NO_CPU_RASTER_TIMING`, `UNOBSERVABLE_NO_GPU_TIMING`, `UNOBSERVABLE_NO_INPUT_CORRELATION`
- const: `UNOBSERVABLE_NO_OS_THROTTLE_SIGNAL`, `UNOBSERVABLE_SIMULATOR_NO_COMPOSITOR`, `UNOBSERVABLE_TERMINAL_NON_HZ`
- enum: `ObservableMetric`, `PresentTimingSource`, `SurfacePresentOutcome`, `UploadStrategy`
- struct: `AdaptiveFrameMetrics`

### `core/src/render/terminal/`

- const: `ANSI_CLEAR_AND_HOME`, `ANSI_ENTER_ALT_SCREEN`, `ANSI_ENTER_RAW_MODES`, `ANSI_HIDE_CURSOR`, `ANSI_LEAVE_ALT_SCREEN`, `ANSI_LEAVE_RAW_MODES`, `ANSI_RESET_STYLE`, `ANSI_SHOW_CURSOR`, `ANSI_SYNC_UPDATE_BEGIN`
- const: `ANSI_SYNC_UPDATE_END`, `TERMINAL_CELL_TAIL_CAPACITY`
- enum: `CliWriteStatus`, `TerminalNavAction`, `TerminalRenderMode`
- fn: `detect_stdout_is_tty`, `grapheme_display_width`, `is_tag_extend`, `is_wide_char`, `is_zero_width_combining`, `next_grapheme_cluster`, `render_static_plain_text`, `resolve_cli_render_mode`, `terminal_char_width`
- fn: `terminal_str_width`, `write_cli_batched_output`, `write_cli_streams`
- struct: `TerminalCell`, `TerminalCellGrid`, `TerminalDiffStats`, `TerminalFrameFingerprint`, `TerminalNonGpuTelemetry`, `TerminalRenderer`, `TerminalSessionGuard`, `TerminalWriteResult`

### `core/src/resource/`

- const: `RESOURCE_ACTIVITY_DECODING`, `RESOURCE_ACTIVITY_IDLE`, `RESOURCE_ACTIVITY_LOADING`, `RESOURCE_ACTIVITY_PLAYING`, `RESOURCE_ACTIVITY_RECORDING`, `RESOURCE_DEFAULT_FRAME_COMMIT_BUDGET_US`, `RESOURCE_DEFAULT_MAX_EVENTS_PER_FRAME`, `RESOURCE_DEFAULT_POLL_INTERVAL_MS`, `RESOURCE_ISOLATION_MAX_WORKERS`
- enum: `ResourcePriority`
- fn: `apply_background_thread_qos`, `recommended_background_worker_count`
- struct: `BudgetedEventChannel`, `CachedResourceSnapshot`, `FramePollPacer`, `ResourceActivityFlag`, `ResourceDrainReceipt`, `ResourceIsolationPool`
- type: `ResourceJob`

### `core/src/runtime/assets/`

- const: `DEFAULT_ASSET_RAM_BUDGET_BYTES`, `DEFAULT_ASSET_VRAM_BUDGET_BYTES`
- enum: `AssetError`, `AssetLoadState`, `AssetStorageKind`
- struct: `AssetBudgetConfig`, `AssetHandle`, `AssetManager`, `AssetManagerStats`

### `core/src/runtime/dispatcher/`

- const: `DEFAULT_DISPATCHER_BATCH_LIMIT`, `DEFAULT_DISPATCHER_CAPACITY`
- enum: `DispatchBackpressurePolicy`, `DispatchError`, `DispatchPriority`
- struct: `UiDispatchMetrics`, `UiDispatcher`, `UiDrainSummary`

### `core/src/runtime/fault/`

- const: `DEFAULT_FAULT_HISTORY_LIMIT`, `DEFAULT_MAX_CONSECUTIVE_FAULTS`
- enum: `ErrorBoundaryState`, `FaultOrigin`
- fn: `extract_panic_message`, `run_isolated`
- struct: `ErrorBoundary`, `ErrorBoundaryTelemetry`, `FaultRecord`

### `core/src/runtime/streaming/decoder/`

- enum: `StreamExecutionMode`
- fn: `encode_euvtex_mip_payload`
- struct: `AssetStreamCoordinator`

### `core/src/runtime/streaming/prefetch/`

- struct: `SpatialAssetAnchor`, `SpatialPrefetchGrid`, `SpatialPrefetchVolume`

### `core/src/runtime/streaming/queue/`

- enum: `StreamJobKind`, `StreamPriority`
- struct: `CancelToken`, `PriorityStreamQueue`, `StreamRequestHandle`, `StreamWorkItem`

### `core/src/runtime/streaming/residency/`

- const: `ASSET_STREAM_DEFAULT_MAX_DECODE_US`, `ASSET_STREAM_DEFAULT_RAM_BUDGET_BYTES`, `ASSET_STREAM_DEFAULT_VRAM_BUDGET_BYTES`
- enum: `ResidencyAssetKind`, `TextureResidencyTier`
- struct: `AssetStreamBudget`, `ProgressiveResidencyPool`, `TextureMipSpec`

### `core/src/runtime/streaming/telemetry/`

- struct: `StreamingTelemetryCounters`, `StreamingTelemetrySnapshot`

### `core/src/runtime/vfs/format/`

- const: `EUVPAK_ALIGNMENT_BYTES`, `EUVPAK_FORMAT_VERSION`, `EUVPAK_MAGIC`
- enum: `EuvPakEntryKind`
- fn: `euvpak_crc32`, `hash_euvpak_path`, `lz4_compress_block`, `lz4_decompress_block`
- struct: `EuvPakArchive`, `EuvPakEntryMeta`, `EuvPakSlice`, `EuvPakWriter`, `Lz4StreamDecoder`

### `core/src/runtime/vfs/mapping/`

- struct: `EuvPakMapping`

### `core/src/scene/animation/`

- enum: `Easing`
- struct: `NodeTransition`

### `core/src/scene/damage/`

- const: `DIRTY_RECT_FULL_FRAME_THRESHOLD`, `DIRTY_RECT_MERGE_WASTE_RATIO`, `DIRTY_RECT_OVERLAP_PAD_PX`, `DIRTY_RECT_SET_CAPACITY`, `EFFECT_BLUR_HALO_MULTIPLIER`
- enum: `DirtyRectStrategy`
- struct: `DirtyRectSet`, `EffectDamageReport`, `PortalBackdropRegion`

### `core/src/scene/dsl/view_elements/canvas/`

- struct: `CanvasElement`

### `core/src/scene/dsl/view_elements/column/`

- struct: `ColumnElement`

### `core/src/scene/dsl/view_elements/fragment/`

- struct: `FragmentElement`

### `core/src/scene/dsl/view_elements/grid/`

- struct: `GridElement`

### `core/src/scene/dsl/view_elements/image/`

- struct: `ImageElement`

### `core/src/scene/dsl/view_elements/input/`

- struct: `InputElement`

### `core/src/scene/dsl/view_elements/page_slot/`

- struct: `PageSlotElement`

### `core/src/scene/dsl/view_elements/portal/`

- struct: `PortalElement`

### `core/src/scene/dsl/view_elements/row/`

- struct: `RowElement`

### `core/src/scene/dsl/view_elements/scroll/`

- struct: `ScrollElement`

### `core/src/scene/dsl/view_elements/slot/`

- struct: `SlotElement`

### `core/src/scene/dsl/view_elements/text/`

- struct: `TextElement`

### `core/src/scene/dsl/view_elements/view/`

- struct: `ViewElement`

### `core/src/scene/dsl/view_runtime/`

- fn: `append_view_child`, `append_view_children`, `apply_node_init_patch`, `bind_node_on_click`, `empty_slot_fallback`, `extend_spread_into`, `finish_node_child`, `finish_node_children`, `finish_node_on_click`
- fn: `finish_node_patch`, `into_canvas_painter`, `into_ui_event_handler`, `mount_canvas_node`, `mount_column`, `mount_column_default`, `mount_dynamic_page_slot`, `mount_dynamic_slot`, `mount_fragment`
- fn: `mount_grid`, `mount_grid_default`, `mount_image_node`, `mount_input_node`, `mount_plain_text_str`, `mount_portal`, `mount_portal_default`, `mount_row`, `mount_row_default`
- fn: `mount_scroll`, `mount_scroll_default`, `mount_slot_fallback_column`, `mount_spread_into`, `mount_text_str`, `mount_view`, `mount_view_default`
- struct: `NodeInitPatch`
- type: `DynamicSlotFallback`

### `core/src/scene/event/`

- const: `KEYBOARD_INPUT_BOTTOM_CLEARANCE_DP`, `KEYBOARD_INPUT_TOP_CLEARANCE_DP`
- enum: `EventKind`
- struct: `Event`, `EventHandlers`
- type: `CanvasDrawCallback`, `EventHandler`

### `core/src/scene/flags/`

- const: `DIRTY_ALL`, `DIRTY_CHILDREN`, `DIRTY_COMPOSITE`, `DIRTY_LAYOUT`, `DIRTY_NONE`, `DIRTY_PAINT`, `DIRTY_SCROLL`, `DIRTY_SUBTREE_COMPOSITE`, `DIRTY_SUBTREE_LAYOUT`
- const: `DIRTY_SUBTREE_PAINT`, `DIRTY_TEXT`, `NODE_FLAG_ALIVE`, `NODE_FLAG_HAS_EXTRAS`, `NODE_FLAG_HAS_LIFECYCLE`, `NODE_FLAG_HAS_NONZERO_Z_CHILD`, `NODE_FLAG_HAS_SCOPE`, `NODE_FLAG_IS_PORTAL`, `NODE_FLAG_IS_SCROLL_CONTAINER`
- struct: `DirtyFlags`

### `core/src/scene/focus/`

- struct: `FocusManager`

### `core/src/scene/id/`

- struct: `NodeId`

### `core/src/scene/kind/`

- enum: `CanvasCaching`, `NodeKind`
- struct: `ImageBuffer`, `InputNodeState`

### `core/src/scene/lifecycle/`

- const: `PAGE_DEFAULT_MAX_FROZEN`, `PAGE_DEFAULT_MAX_RETAINED_BYTES`, `PAGE_DEFAULT_MAX_SNAPSHOT_BYTES`, `PAGE_SNAPSHOT_SCHEMA_VERSION`
- enum: `LifecycleBoundaryEvent`, `LifecyclePhase`, `PageRetention`
- fn: `dispatch_lifecycle_activate`, `dispatch_lifecycle_freeze`, `dispatch_lifecycle_resume`, `dispatch_lifecycle_system_event`, `dispatch_lifecycle_update`, `finalize_disposed_subtree`, `mount_component`
- struct: `PageBudgetPolicy`, `PageEvictionReport`, `PageGenerationToken`, `PageLifecycleController`, `PageLifecycleEntry`, `PageSnapshot`
- trait: `Component`, `ComponentProps`, `Lifecycle`

### `core/src/scene/node/`

- struct: `InteractionState`, `LayoutBox`, `SceneNode`, `ThemeBaseline`

### `core/src/scene/retained/`

- const: `PREWARM_PAGE_ESTIMATED_BYTES`, `PREWARM_PAGE_ESTIMATED_US`, `RETAINED_LAYER_MAX_ENTRIES`, `RETAINED_NESTED_SCROLL_CAP`, `RETAINED_TRANSITION_CAP`
- struct: `PagePrewarmReport`, `RetainedLayerRegistry`, `RetainedScrollLayer`

### `core/src/scene/selection/`

- enum: `TouchSelectionHandleKind`, `TouchSelectionToolbarAction`
- struct: `SelectionState`, `TouchSelectionOverlayGeometry`, `TouchSelectionToolbarTheme`

### `core/src/scene/tree/`

- fn: `bind_children_current`, `bind_style_current`, `cache_network_image`, `cached_network_image`, `clear_frame_wakeup`, `clear_network_image_cache`, `complete_network_image_load`, `current_context`, `current_platform`
- fn: `has_context`, `into_text`, `is_frame_needed`, `mount_reactive_text`, `notify_frame_needed`, `register_frame_wakeup`, `request_cancel_scroll_inertia`, `request_network_image`, `take_cancel_scroll_inertia_request`
- fn: `take_frame_needed`, `with_context`, `with_current_context`
- struct: `Context`, `ContextGuard`, `SceneChildIter`, `SceneHandle`, `SceneTree`
- trait: `NodeRefTarget`, `TextNodeContent`
- type: `ContextTimeoutCallback`, `DeferredSceneWrite`, `DisposedSubtreePayload`, `NetworkImageCallback`, `SubtreeLifecycleTargets`

### `core/src/style/color/`

- const: `COLOR_BLACK`, `COLOR_TRANSPARENT`, `COLOR_WHITE`
- struct: `Color`

### `core/src/style/effect/`

- const: `COMPACT_PAINT_HAS_BACKGROUND`, `COMPACT_PAINT_STOP_EVENT`, `COMPACT_PAINT_STOP_SCROLL`, `EFFECT_ID_NONE`
- struct: `CompactPaintStyle`, `EffectTable`, `PaintEffectEntry`

### `core/src/style/layout_prop/`

- enum: `AlignItems`, `AlignSelf`, `Breakpoint`, `Display`, `FlexDirection`, `FlexWrap`, `JustifyContent`, `Overflow`, `Position`
- struct: `LayoutStyle`

### `core/src/style/length/`

- enum: `Length`
- struct: `CornerRadius`, `Edges`, `Point`, `Rect`, `Size`

### `core/src/style/paint_prop/`

- enum: `CursorIcon`, `PointerEvents`
- struct: `Border`, `LinearGradient`, `PaintStyle`, `Shadow`, `Transform2D`

### `core/src/style/sheet/`

- enum: `Aspect`, `Flex`, `FlexFactor`, `GridTracks`, `Height`, `Interact`, `Layout`, `LineHeight`, `Opacity`
- enum: `Paint`, `Ratio`, `Space`, `Text`, `ThemeMode`, `Toggle`, `Width`, `ZIndex`
- struct: `Inset`, `ResponsiveStyle`, `Style`
- trait: `StyleApply`

### `core/src/style/text_prop/`

- enum: `FontFamily`, `FontWeight`, `TextAlign`, `TextOverflow`, `TextSelectMode`
- struct: `TextStyle`

### `core/src/sync_lock/`

- fn: `safe_clamp_f32`, `safe_clamp_f64`, `safe_rwlock_read`, `safe_rwlock_write`, `safe_utf8_prefix`, `try_safe_rwlock_read`, `try_safe_rwlock_write`

### `core/src/system/a11y/`

- enum: `A11yAction`, `A11yLiveRegion`, `A11yRole`
- struct: `A11yAnnouncement`, `A11yNode`, `A11yProps`, `A11yTree`

### `core/src/system/capabilities/`

- const: `NATIVE_ACTION_CLIPBOARD`, `NATIVE_ACTION_EXIT`, `NATIVE_ACTION_FULLSCREEN`, `NATIVE_ACTION_HAPTIC`, `NATIVE_ACTION_IME`, `NATIVE_ACTION_ISLAND`, `NATIVE_ACTION_NOTIFY`, `NATIVE_ACTION_OPEN_URL`, `NATIVE_ACTION_PERMISSION`
- const: `NATIVE_ACTION_PROTOCOL`, `NATIVE_ACTION_TOAST`, `NATIVE_ACTION_WEBVIEW`, `WEBVIEW_ACTION_CLOSE`, `WEBVIEW_ACTION_FRAME`, `WEBVIEW_ACTION_RELOAD`
- enum: `BiometricKind`, `HapticStyle`, `IslandPresentationMode`
- fn: `active_webview_sheet_target`, `cache_clipboard_text`, `cancel_pending_webview_sheet_open`, `clear_clipboard_cache`, `clear_clipboard_read_bridge`, `clear_link_action_history`, `clear_theme_query_bridge`, `close_webview_sheet_bridge`, `dispatch_native_action`, `has_pending_webview_sheet_open`
- fn: `is_valid_external_url`, `is_webview_sheet_native_attached`, `last_opened_external_url`, `last_webview_sheet_frame`, `open_external_url`, `open_webview_sheet_bridge`, `open_webview_sheet_bridge_deferred`, `parse_colorfgbg_theme_hint`, `parse_linux_theme_hint`
- fn: `parse_windows_apps_use_light_theme`, `query_system_theme_mode`, `read_system_clipboard`, `register_clipboard_read_bridge`, `register_native_action_bridge`, `register_theme_query_bridge`, `reload_webview_sheet_bridge`, `request_system_clipboard`, `sync_webview_sheet_frame`, `webview_sheet_native_dispatch_counts`
- fn: `write_system_clipboard`
- struct: `LiveActivityContent`, `LiveActivityHandle`, `PlatformServiceHub`, `SharePayload`, `SystemNotification`, `SystemTrayConfig`
- type: `ClipboardReadCallback`

### `core/src/system/event/`

- const: `STANDARD_GRAVITY_MPS2`
- enum: `AppState`, `MemoryPressure`, `NetworkStatus`, `ScreenOrientation`, `SystemEvent`
- fn: `latest_device_motion`, `on_appear`, `on_background`, `on_clipboard_change`, `on_deep_link`, `on_device_motion`, `on_disappear`, `on_focus_change`, `on_foreground`
- fn: `on_inactive`, `on_keyboard_change`, `on_locale_change`, `on_low_power_change`, `on_memory_warning`, `on_network_change`, `on_orientation_change`, `on_resize`, `on_safe_area_change`
- fn: `on_system_back`, `on_system_event`, `on_terminate`, `on_theme_change`, `request_web_motion_permission`, `use_app_state`, `use_device_motion`, `use_keyboard_height`, `use_network_status`
- fn: `use_safe_area`, `use_system_theme`
- struct: `DeviceMotionSample`, `SystemEventNormalizer`, `SystemEventSubscription`

### `core/src/system/permissions/`

- enum: `PermissionStatus`, `SystemPermission`
- struct: `PermissionDescriptor`, `PermissionManager`

### `core/src/system/protocol/`

- struct: `DeepLinkEvent`, `ProtocolManifestEntry`, `ProtocolRegistration`, `ProtocolRegistry`

### `core/src/system/text_edit/`

- const: `DEFAULT_TEXT_COALESCE_WINDOW_MS`, `DEFAULT_TEXT_HISTORY_LIMIT`
- enum: `ImeUnderlineStyle`, `TextEditKind`
- fn: `clamp_utf8_boundary`, `is_word_char`, `next_char_boundary`, `next_word_boundary`, `prev_char_boundary`, `prev_word_boundary`
- struct: `ImePreeditState`, `ImeUnderlineSpan`, `TextEditHistory`, `TextEditSnapshot`, `TextSelection`

### `core/src/window/config/`

- const: `DEFAULT_REFRESH_RATE_HZ`, `DEFAULT_WINDOW_HEIGHT`, `DEFAULT_WINDOW_TITLE`, `DEFAULT_WINDOW_WIDTH`
- enum: `FullscreenMode`, `OrientationLock`, `StatusBarStyle`
- struct: `DisplayInfo`, `SafeAreaInsets`, `WindowConfig`, `WindowId`, `WindowState`

### `core/src/window/control/`

- enum: `WindowCommand`
- struct: `WindowCommandQueue`
- trait: `WindowController`

### `core/src/window/input/`

- enum: `GestureEventKind`, `ImeEvent`, `KeyCode`, `LifecycleEvent`, `PointerButton`, `PointerDevice`, `WindowEvent`
- struct: `GestureEvent`, `KeyEvent`, `Modifiers`, `PointerEvent`

## euv-ui

[Usage and constraints](api-ui.md)

### `ui/src/brand/`

- const: `EUV_BRAND_LOGO_DATA_URI`, `EUV_BRAND_LOGO_SIZE`, `EUV_BRAND_LOGO_URL`
- fn: `draw_euv_brand_logo`, `euv_brand_logo_image`, `euv_brand_logo_image_for_scale`, `euv_brand_logo_image_ref`

### `ui/src/chrome_policy/`

- const: `CHROME_FULLSCREEN_CORNER_H_MIN`, `CHROME_FULLSCREEN_CORNER_V_MIN`, `CHROME_LANDSCAPE_CORNER_H_PAD`, `CHROME_LANDSCAPE_CORNER_TOP_PAD`, `CHROME_LANDSCAPE_DRAWER_TOP_PAD`, `CHROME_SIDE_RAIL_BOTTOM_CORNER_GAP`, `CHROME_SIDE_RAIL_CAMERA_CLEARANCE`, `CHROME_SIDE_RAIL_EDGE_INSET`, `CHROME_SIDE_RAIL_SIGNAL_CLEARANCE_PORTRAIT`
- const: `CHROME_SIDE_SAFE_RAIL_ASYMMETRY_MIN`, `CHROME_SIDE_SAFE_RAIL_MIN_HEIGHT`, `CHROME_SIDE_SAFE_RAIL_MIN_WIDTH`, `CHROME_SPLIT_CORNER_H_PAD`, `CHROME_SPLIT_CORNER_MIN_H_PAD`, `CHROME_TOP_SAFE_HEADER_MIN_HEIGHT`, `CHROME_TOP_SAFE_HEADER_MIN_WIDTH`, `CHROME_TOP_SAFE_LEFT_CORNER_PAD`, `CHROME_TOP_SAFE_RIGHT_AVOIDANCE`
- const: `CHROME_WATCH_DOCK_HEIGHT`, `CHROME_WATCH_VIEWPORT_MAX`
- enum: `ChromePosture`, `NavDockOrientation`, `NavDockPlacement`
- fn: `compute_side_rail_signal_clearance`, `compute_side_rail_vertical_bounds`, `resolve_fullscreen_safe_layout`, `resolve_nav_dock_presentation`
- struct: `EuvChromeLayoutPolicy`, `FullscreenSafeLayout`, `NavDockPresentation`, `ResolvedChromeLayout`, `ShellViewportMetrics`

### `ui/src/component/ai_dev/chat/`

- enum: `ChatFeedbackKind`, `ChatRole`, `ChatToolStatus`
- fn: `compute_composer_height`
- struct: `ChatAttachment`, `ChatMessageData`, `ChatToolCall`, `EuvChatComposer`, `EuvChatMessage`, `EuvChatThread`
- type: `ChatActionCallback`, `ChatFeedbackCallback`, `ChatMessageIdCallback`, `ChatSendCallback`

### `ui/src/component/ai_dev/diff/`

- enum: `DiffLineKind`, `DiffViewMode`
- fn: `compute_line_diff`, `compute_word_diff`, `diff_line_colors`, `group_diff_hunks`, `intersect_diff_syntax_and_words`, `resolve_effective_diff_mode`, `summarize_diff`
- struct: `DiffHunk`, `DiffLine`, `DiffSummary`, `DiffWordSpan`, `EuvDiffViewer`

### `ui/src/component/ai_dev/json_tree/`

- enum: `JsonNodeValue`, `JsonValueKind`
- fn: `flatten_json_tree`, `format_json_path`, `parse_json_value`, `serialize_json_compact`
- struct: `EuvJsonTree`, `JsonFlatRow`

### `ui/src/component/ai_dev/log_viewer/`

- enum: `LogLevel`
- fn: `compute_log_window`, `filter_log_entries`, `format_filtered_logs_text`, `log_level_index`, `log_level_meta`
- struct: `EuvLogViewer`, `LogEntry`
- type: `LogActionCallback`

### `ui/src/component/ai_dev/rich_toolbar/`

- enum: `RichFormatAction`
- fn: `apply_markdown_format`, `rich_format_action_labels`
- struct: `EuvRichTextToolbar`
- type: `RichFormatCallback`

### `ui/src/component/ai_dynamic/`

- const: `AI_DYNAMIC_DEFAULT_CHART_H`, `AI_DYNAMIC_DEFAULT_EXPLORER_H`, `AI_DYNAMIC_DEFAULT_GAP`, `AI_DYNAMIC_DEFAULT_GRID_COLS`, `AI_DYNAMIC_DEFAULT_HEADING_LEVEL`, `AI_DYNAMIC_DEFAULT_INCREMENT`, `AI_DYNAMIC_DEFAULT_INDEX_VAR`, `AI_DYNAMIC_DEFAULT_ITEM_VAR`, `AI_DYNAMIC_DEFAULT_SCROLL_MAX_H`
- const: `AI_DYNAMIC_DEFAULT_SLIDER_MAX`, `AI_DYNAMIC_DEFAULT_SLIDER_STEP`, `AI_DYNAMIC_DEFAULT_SPACER_PX`, `AI_DYNAMIC_DEFAULT_TABLE_PAGE_SIZE`, `AI_DYNAMIC_MAX_DEPTH`, `AI_DYNAMIC_MAX_EXPR_DEPTH`, `AI_DYNAMIC_MAX_GRID_COLS`, `AI_DYNAMIC_MAX_NODES`, `AI_DYNAMIC_MAX_OPS_PER_HANDLER`
- const: `AI_DYNAMIC_MAX_REPEAT_ITEMS`, `AI_DYNAMIC_PROMPT_CONTRACT`, `AI_DYNAMIC_SCHEMA_VERSION`
- enum: `AiDynamicAlign`, `AiDynamicButtonVariant`, `AiDynamicChartKind`, `AiDynamicHostEvent`, `AiDynamicNode`, `AiDynamicOp`, `AiDynamicParseError`, `AiDynamicSource`, `AiDynamicTextStyle`
- enum: `AiDynamicTone`
- fn: `ai_dynamic_ui_json_schema`, `ai_dynamic_ui_prompt_contract`, `eval_ai_dynamic_bool`, `eval_ai_dynamic_expr`, `execute_ai_dynamic_ops`, `interpolate_ai_dynamic_template`, `parse_ai_dynamic_spec`, `parse_streaming_ai_dynamic_spec`
- struct: `AiDynamicChartDatum`, `AiDynamicEvalScope`, `AiDynamicFileNode`, `AiDynamicKeyValue`, `AiDynamicSpec`, `AiDynamicTabPane`, `AiDynamicToastState`, `EuvAiDynamicUi`
- type: `AiDynamicHostCallback`, `AiDynamicStateMap`

### `ui/src/component/button/`

- enum: `EuvButtonSize`, `EuvButtonVariant`
- struct: `EuvButton`

### `ui/src/component/card/`

- struct: `EuvCard`, `EuvHeader`, `EuvStatCard`

### `ui/src/component/chart/engine/`

- fn: `apply_magic_type`, `compute_chart_min_content_size`, `extract_data_view_table`, `hit_test_chart`, `render_echart_in_viewport`, `render_echart_to_display_list`
- struct: `EuvChartDataViewTable`, `EuvChartDatumHit`, `EuvChartLegendHit`, `EuvChartRenderResult`, `EuvChartSliderRects`, `EuvChartState`

### `ui/src/component/chart/model/`

- const: `ECHART_CANDLE_BEAR_HEX`, `ECHART_CANDLE_BULL_HEX`, `ECHART_DEFAULT_HEIGHT`, `ECHART_DEFAULT_WIDTH`, `ECHART_PALETTE_DARK`, `ECHART_PALETTE_LIGHT`, `ECHART_VISUAL_RAMP_DARK`, `ECHART_VISUAL_RAMP_LIGHT`
- enum: `EuvChartAlign`, `EuvChartAxisPointerType`, `EuvChartAxisType`, `EuvChartCell`, `EuvChartCoordinateSystem`, `EuvChartDataZoomKind`, `EuvChartFunnelSort`, `EuvChartGeoMapPreset`, `EuvChartGraphLayout`
- enum: `EuvChartMagicType`, `EuvChartMarkLineKind`, `EuvChartMarkPointKind`, `EuvChartOrient`, `EuvChartPosition`, `EuvChartRadarShape`, `EuvChartRoseType`, `EuvChartSeriesData`, `EuvChartStepMode`
- enum: `EuvChartSymbol`, `EuvChartTooltipTrigger`, `EuvChartTreeLayout`, `EuvChartVisualMapKind`
- struct: `EuvChartAnnotations`, `EuvChartAxis`, `EuvChartBarSeries`, `EuvChartBoxplotItem`, `EuvChartBoxplotSeries`, `EuvChartCalendar`, `EuvChartCandlestickSeries`, `EuvChartCustomDrawContext`, `EuvChartCustomSeries`
- struct: `EuvChartDataZoom`, `EuvChartDataset`, `EuvChartEncode`, `EuvChartFlowArc`, `EuvChartFunnelSeries`, `EuvChartFunnelStage`, `EuvChartGaugeSegment`, `EuvChartGaugeSeries`, `EuvChartGeo`
- struct: `EuvChartGeoDatum`, `EuvChartGeoMapSeries`, `EuvChartGeoRegion`, `EuvChartGraphEdge`, `EuvChartGraphNode`, `EuvChartGraphSeries`, `EuvChartGrid`, `EuvChartHeatmapCell`, `EuvChartHeatmapSeries`
- struct: `EuvChartHierarchyNode`, `EuvChartLegend`, `EuvChartLineSeries`, `EuvChartLinesSeries`, `EuvChartMarkArea`, `EuvChartMarkLine`, `EuvChartMarkPoint`, `EuvChartOhlcPoint`, `EuvChartOption`
- struct: `EuvChartParallelAxis`, `EuvChartParallelRow`, `EuvChartParallelSeries`, `EuvChartPictorialBarSeries`, `EuvChartPieSeries`, `EuvChartPieSlice`, `EuvChartPolar`, `EuvChartRadar`, `EuvChartRadarIndicator`
- struct: `EuvChartRadarItem`, `EuvChartRadarSeries`, `EuvChartSankeyLink`, `EuvChartSankeyNode`, `EuvChartSankeySeries`, `EuvChartScatterPoint`, `EuvChartScatterSeries`, `EuvChartSeries`, `EuvChartSingleAxis`
- struct: `EuvChartSunburstSeries`, `EuvChartThemeRiverPoint`, `EuvChartThemeRiverSeries`, `EuvChartTitle`, `EuvChartToolbox`, `EuvChartTooltip`, `EuvChartTreeSeries`, `EuvChartTreemapSeries`, `EuvChartVisualMap`
- struct: `EuvChartVisualPiece`
- type: `EuvChartCustomPainter`, `EuvChartHitCallback`, `EuvChartLegendCallback`, `EuvChartOptionLoader`

### `ui/src/component/chart/scale/`

- fn: `build_axis_scale`, `build_visual_evaluator`, `compute_nice_step`, `compute_zoom_slice`, `dataset_extract_labels`, `dataset_extract_numbers`, `dataset_extract_scatter`, `format_chart_number`, `format_chart_time`
- struct: `EuvChartAxisScale`, `EuvChartVisualEvaluator`, `EuvChartZoomSlice`

### `ui/src/component/chart/widget/`

- enum: `ChartToolboxIcon`
- fn: `draw_chart_toolbox_icon`, `euv_chart_data_view_build_count`, `euv_chart_lazy_materialize_count`, `euv_chart_paint_build_count`
- struct: `EuvEChart`

### `ui/src/component/data_display/`

- enum: `EuvIconName`, `EuvTypographyVariant`
- fn: `draw_disclosure_chevron`, `draw_euv_icon`
- struct: `EuvAvatar`, `EuvEmpty`, `EuvIcon`, `EuvKbd`, `EuvList`, `EuvSkeleton`, `EuvSpinner`, `EuvTag`, `EuvTimeline`
- struct: `EuvTimelineItem`, `EuvTree`, `EuvTreeNode`, `EuvTypography`

### `ui/src/component/data_kit/board/`

- enum: `EuvKanbanPriority`
- struct: `EuvKanbanBoard`, `EuvKanbanCard`, `EuvKanbanColumn`
- type: `EuvKanbanMoveCallback`, `EuvKanbanSelectCallback`

### `ui/src/component/data_kit/datagrid/`

- enum: `EuvDataGridSortDir`
- struct: `EuvDataGrid`, `EuvDataGridColumn`, `EuvDataGridSort`

### `ui/src/component/data_kit/feedback/`

- enum: `EuvResultStatus`
- struct: `EuvDescriptionItem`, `EuvDescriptions`, `EuvEmptyState`, `EuvNotificationCenter`, `EuvNotificationEntry`, `EuvResult`, `EuvTour`, `EuvTourStep`
- type: `EuvFeedbackStrCallback`, `EuvFeedbackVoidCallback`

### `ui/src/component/data_kit/inspector/`

- enum: `EuvPropertyField`
- struct: `EuvPropertyGroup`, `EuvPropertyInspector`

### `ui/src/component/display/`

- enum: `EuvTone`
- struct: `EuvAlert`, `EuvBadge`, `EuvProgress`, `EuvTable`, `EuvVirtualList`, `EuvVirtualListHandle`, `FenwickHeightTree`

### `ui/src/component/doc_kit/`

- struct: `EuvDocMetaBar`, `EuvDocPager`, `EuvDocPagerLink`, `EuvDocSectionGroup`, `EuvDocSectionNav`, `EuvDocToc`, `EuvDocTocItem`

### `ui/src/component/form/`

- const: `CHECKBOX_BOX_SIZE`, `CHECKBOX_MARK`, `CHECKBOX_MAX_RADIUS`, `SWITCH_THUMB_SIZE`, `SWITCH_TRACK_HEIGHT`, `SWITCH_TRACK_INSET`, `SWITCH_TRACK_WIDTH`
- enum: `EuvInputSize`
- struct: `EuvCheckbox`, `EuvField`, `EuvInput`, `EuvSegmented`, `EuvSwitch`

### `ui/src/component/form_extra/`

- struct: `EuvColorPicker`, `EuvForm`, `EuvLabel`, `EuvNumberInput`, `EuvRadioGroup`, `EuvRating`, `EuvSelect`, `EuvSlider`, `EuvTagInput`
- struct: `EuvTextarea`, `EuvTimePicker`

### `ui/src/component/forms_kit/inputs/`

- struct: `EuvAutocomplete`, `EuvMentionCandidate`, `EuvMentionInput`, `EuvSearchBar`
- type: `EuvInputStrCallback`

### `ui/src/component/forms_kit/pickers/`

- enum: `EuvDateRangePreset`, `EuvRangeThumbPick`, `EuvUploadStatus`
- struct: `EuvCalendarDate`, `EuvDateRange`, `EuvDateRangePicker`, `EuvFileUpload`, `EuvRangeSlider`, `EuvUploadFileItem`
- type: `EuvFileItemCallback`

### `ui/src/component/forms_kit/selectors/`

- struct: `EuvCascader`, `EuvCascaderOption`, `EuvMultiSelect`, `EuvRichSelect`, `EuvRichSelectOption`, `EuvTransfer`, `EuvTransferItem`
- type: `EuvFormsStrCallback`

### `ui/src/component/forms_kit/validation/`

- enum: `EuvValidationRule`, `EuvValidationState`
- struct: `EuvFormField`, `EuvFormValidator`
- type: `EuvValidationPredicate`

### `ui/src/component/fullscreen_btn/`

- const: `COPY_FEEDBACK_RESET_MS`, `FULLSCREEN_BTN_ENTER_LABEL`, `FULLSCREEN_BTN_EXIT_LABEL`, `FULLSCREEN_BTN_ICON_SIZE`, `FULLSCREEN_PORTAL_ENTER_SCALE`, `FULLSCREEN_PORTAL_EXIT_SCALE`, `FULLSCREEN_PORTAL_TRANSITION_SECS`
- enum: `EuvFullscreenButtonMode`
- fn: `animate_fullscreen_portal_enter`, `animate_fullscreen_portal_exit`, `draw_fullscreen_collapse_icon`, `draw_fullscreen_expand_icon`, `draw_fullscreen_icon`, `fullscreen_button_base_style`, `fullscreen_button_default_label`, `game_viewport_frame_style`, `mount_toolbar_icon_button`
- fn: `mount_toolbar_icon_button_in_tree`, `mount_toolbar_label_button`, `resolve_fullscreen_button_surface`, `resolve_fullscreen_corner_insets`, `resolve_toolbar_action_surface`, `resolve_toolbar_header_surface`, `resolve_toolbar_success_icon_color`, `schedule_copy_feedback_reset`, `sync_toolbar_header_theme`
- fn: `toolbar_action_badge_style`, `toolbar_action_button_style`
- struct: `EuvFullscreenButton`

### `ui/src/component/layout/`

- const: `DESKTOP_LAYOUT_BREAKPOINT`, `DESKTOP_WIDE_LAYOUT_BREAKPOINT`, `DOCS_PROSE_MAX_WIDTH`, `DOCS_SHELL_MAX_WIDTH`, `DOCS_TOC_WIDTH`, `SHELL_BRAND_PAD_H`, `SHELL_BRAND_PAD_V`, `SHELL_BRAND_TARGET_HEIGHT`, `SHELL_CONTENT_MAX_WIDTH`
- const: `SHELL_DESKTOP_HEADER_HEIGHT`, `SHELL_DESKTOP_SIDEBAR_WIDTH`, `SHELL_TOPBAR_CONTROL_HEIGHT`, `SHELL_TOPBAR_SAFE_BOTTOM_GAP`, `SHELL_TOPBAR_SAFE_TOP_GAP`, `SIDEBAR_BOTTOM_SPACER_PX`
- enum: `EuvShellLayoutMode`
- fn: `resolve_shell_fps_bucket`, `resolve_shell_hz_bucket`
- struct: `EuvActionRow`, `EuvAppShell`, `EuvDivider`, `EuvPage`, `EuvStatGrid`

### `ui/src/component/layout_kit/chrome/`

- struct: `EuvActionBar`, `EuvAffix`, `EuvAnchorItem`, `EuvAnchorNav`, `EuvBackToTop`, `EuvToolbar`, `EuvWatermark`
- type: `EuvAnchorSelectCallback`

### `ui/src/component/layout_kit/containers/`

- enum: `EuvSplitOrientation`
- struct: `EuvMasonry`, `EuvResponsiveGrid`, `EuvSplitPane`, `EuvStack`

### `ui/src/component/layout_kit/scaffold/`

- struct: `EuvGameViewportFrame`, `EuvPageScaffold`, `EuvSection`, `EuvSettingRow`

### `ui/src/component/markdown/`

- const: `EVA_DARK_BG`, `EVA_DARK_BORDER`, `EVA_DARK_BRACKETS_RGB`, `EVA_DARK_COMMENT`, `EVA_DARK_CONSTANT`, `EVA_DARK_CONTROL`, `EVA_DARK_DIFF_ADD`, `EVA_DARK_DIFF_ADD_LINE_ALPHA`, `EVA_DARK_DIFF_ADD_TEXT_ALPHA`
- const: `EVA_DARK_DIFF_DEL`, `EVA_DARK_DIFF_DEL_LINE_ALPHA`, `EVA_DARK_DIFF_DEL_TEXT_ALPHA`, `EVA_DARK_DIFF_DIAGONAL`, `EVA_DARK_DIFF_GUTTER_ADD`, `EVA_DARK_DIFF_HEADER`, `EVA_DARK_DIFF_UNCHANGED_BG`, `EVA_DARK_DIFF_UNCHANGED_FG`, `EVA_DARK_ESCAPE`
- const: `EVA_DARK_FG`, `EVA_DARK_FUNCTION`, `EVA_DARK_HEADER_BG`, `EVA_DARK_INLINE_CODE_BG`, `EVA_DARK_INLINE_CODE_FG`, `EVA_DARK_KEYWORD`, `EVA_DARK_LINE_HL`, `EVA_DARK_LINE_NUM`, `EVA_DARK_LINE_NUM_ACTIVE`
- const: `EVA_DARK_LINK`, `EVA_DARK_NUMBER`, `EVA_DARK_OPERATOR`, `EVA_DARK_PARAM`, `EVA_DARK_PRIMITIVE`, `EVA_DARK_PROPERTY`, `EVA_DARK_PUNCT`, `EVA_DARK_PUNCT_COLON`, `EVA_DARK_PUNCT_DOT`
- const: `EVA_DARK_PUNCT_SEMI`, `EVA_DARK_QUOTE_BG`, `EVA_DARK_QUOTE_BORDER`, `EVA_DARK_SELF`, `EVA_DARK_STRING`, `EVA_DARK_TYPE`, `EVA_LIGHT_BG`, `EVA_LIGHT_BORDER`, `EVA_LIGHT_BRACKETS_RGB`
- const: `EVA_LIGHT_COMMENT`, `EVA_LIGHT_CONSTANT`, `EVA_LIGHT_CONTROL`, `EVA_LIGHT_DIFF_ADD`, `EVA_LIGHT_DIFF_ADD_LINE_ALPHA`, `EVA_LIGHT_DIFF_ADD_TEXT_ALPHA`, `EVA_LIGHT_DIFF_DEL`, `EVA_LIGHT_DIFF_DEL_LINE_ALPHA`, `EVA_LIGHT_DIFF_DEL_TEXT_ALPHA`
- const: `EVA_LIGHT_DIFF_DIAGONAL`, `EVA_LIGHT_DIFF_HEADER`, `EVA_LIGHT_DIFF_UNCHANGED_BG`, `EVA_LIGHT_DIFF_UNCHANGED_FG`, `EVA_LIGHT_ESCAPE`, `EVA_LIGHT_FG`, `EVA_LIGHT_FUNCTION`, `EVA_LIGHT_HEADER_BG`, `EVA_LIGHT_INLINE_CODE_BG`
- const: `EVA_LIGHT_INLINE_CODE_FG`, `EVA_LIGHT_KEYWORD`, `EVA_LIGHT_LINE_HL`, `EVA_LIGHT_LINE_NUM`, `EVA_LIGHT_LINE_NUM_ACTIVE`, `EVA_LIGHT_LINK`, `EVA_LIGHT_NUMBER`, `EVA_LIGHT_OPERATOR`, `EVA_LIGHT_PARAM`
- const: `EVA_LIGHT_PRIMITIVE`, `EVA_LIGHT_PROPERTY`, `EVA_LIGHT_PUNCT`, `EVA_LIGHT_PUNCT_ALPHA`, `EVA_LIGHT_PUNCT_COLON`, `EVA_LIGHT_PUNCT_DOT`, `EVA_LIGHT_PUNCT_DOT_ALPHA`, `EVA_LIGHT_PUNCT_SEMI`, `EVA_LIGHT_QUOTE_BG`
- const: `EVA_LIGHT_QUOTE_BORDER`, `EVA_LIGHT_SELF`, `EVA_LIGHT_STRING`, `EVA_LIGHT_TYPE`
- enum: `CodeLang`, `CodeTokenKind`, `EuvCodeBlockSizeMode`, `EuvCodeLanguage`, `EuvMarkdownAlertKind`, `EuvMarkdownAlign`, `EuvMarkdownBlock`, `EuvMarkdownInline`
- fn: `format_latex_math`, `markdown_heading_slug`, `parse_code_fence_info`, `parse_markdown_blocks`, `parse_markdown_echart_option`, `parse_markdown_inlines`, `resolve_emoji_shortcode`, `resolve_markdown_asset_url`, `tokenize_code_line`
- fn: `tokenize_code_line_stateful`, `tokenize_code_line_with_lang`
- struct: `CodeSpan`, `CodeThemePalette`, `CodeTokenizerState`, `EuvCodeBlock`, `EuvCodeBlockAction`, `EuvMarkdown`, `EuvMarkdownDefItem`, `EuvMarkdownDefList`, `EuvMarkdownDetails`, `EuvMarkdownDivider`
- struct: `EuvMarkdownFootnote`, `EuvMarkdownFootnotes`, `EuvMarkdownHeading`, `EuvMarkdownImage`, `EuvMarkdownInlineCode`, `EuvMarkdownList`, `EuvMarkdownListItem`, `EuvMarkdownMath`, `EuvMarkdownParagraph`
- struct: `EuvMarkdownQuote`, `EuvMarkdownTable`
- type: `CodeBlockActionCallback`, `MarkdownStrCallback`

### `ui/src/component/media/`

- fn: `paint_svg_document_lossless`, `resolve_svg_physical_dimensions`
- struct: `EuvAudioPlayer`, `EuvGifPlayer`, `EuvHtmlView`, `EuvImage`, `EuvLivePhoto`, `EuvPdfViewer`, `EuvSvgView`, `EuvVideoPlayer`
- type: `HtmlLinkCallback`

### `ui/src/component/mermaid/model/`

- enum: `MermaidClassRelKind`, `MermaidDiagram`, `MermaidEdgeStyle`, `MermaidFlowDirection`, `MermaidGanttStatus`, `MermaidNodeShape`, `MermaidSeqBlockKind`, `MermaidSeqNotePlacement`
- struct: `EuvMermaid`, `MermaidClassBox`, `MermaidClassDef`, `MermaidClassDiagram`, `MermaidClassRelation`, `MermaidErDiagram`, `MermaidErEntity`, `MermaidErRelation`, `MermaidFlowEdge`
- struct: `MermaidFlowNode`, `MermaidFlowchart`, `MermaidGanttChart`, `MermaidGanttTask`, `MermaidGitCommit`, `MermaidGitGraph`, `MermaidMindmap`, `MermaidMindmapNode`, `MermaidPieChart`
- struct: `MermaidPieSlice`, `MermaidSeqActivation`, `MermaidSeqBlock`, `MermaidSeqBlockDivider`, `MermaidSequence`, `MermaidSequenceMessage`, `MermaidSubgraph`, `MermaidTimeline`, `MermaidTimelineEvent`
- struct: `MermaidXyChart`, `MermaidXySeries`

### `ui/src/component/mermaid/parser/`

- fn: `parse_mermaid_diagram`

### `ui/src/component/mermaid/widget/`

- fn: `draw_mermaid_diagram`, `measure_mermaid_diagram`

### `ui/src/component/nav_extra/`

- struct: `EuvAccordion`, `EuvAccordionItem`, `EuvBreadcrumb`, `EuvPagination`, `EuvSteps`, `EuvToc`

### `ui/src/component/navigation/`

- struct: `EuvBottomNav`, `EuvNavItem`, `EuvSidebarNav`, `EuvTabs`

### `ui/src/component/overlay/`

- struct: `EuvModal`, `EuvToast`

### `ui/src/component/overlay_extra/`

- struct: `EuvDrawer`, `EuvDropdown`, `EuvExternalLink`, `EuvLoading`, `EuvNotification`, `EuvPopover`, `EuvSheet`, `EuvTooltip`, `EuvWebViewSheet`
- type: `EuvExternalOpenCallback`

### `ui/src/component/scene_studio/fluid_vp/`

- enum: `EuvFluidSolverKind`
- fn: `compute_fluid_target_dims`, `fluid_solver_label`
- struct: `EuvFluidViewport`

### `ui/src/component/scene_studio/raytrace_vp/`

- enum: `EuvRaytracePreset`
- fn: `build_raytrace_preset_scene`, `compute_raytrace_target_dims`, `format_raytrace_hud_line`, `next_raytrace_integrator`, `raytrace_integrator_label`, `raytrace_preset_label`
- struct: `EuvRaytraceViewport`

### `ui/src/component/scene_studio/sandbox/`

- struct: `EuvSceneStudio`

### `ui/src/component/shadcn_complete/`

- enum: `EuvChartKind`, `EuvTextDirection`
- struct: `EuvAttachment`, `EuvBubble`, `EuvChart`, `EuvChartPoint`, `EuvCombobox`, `EuvContextMenu`, `EuvDataTable`, `EuvDatePicker`, `EuvDirection`
- struct: `EuvInputGroup`, `EuvItem`, `EuvMarker`, `EuvNativeSelect`, `EuvNavigationMenu`, `EuvQuestionnaire`, `EuvResizable`, `EuvSeparator`, `EuvSonner`
- struct: `EuvTrace`, `EuvTraceSpan`

### `ui/src/component/shadcn_extra/`

- struct: `EuvAlertDialog`, `EuvAspectRatio`, `EuvCalendar`, `EuvCarousel`, `EuvCollapsible`, `EuvCommand`, `EuvHoverCard`, `EuvInputOtp`, `EuvMenubar`
- struct: `EuvToggleGroup`

### `ui/src/component/streaming_md/healer/`

- fn: `heal_streaming_markdown`, `is_diagram_fence_lang`
- struct: `HealedMarkdownTail`

### `ui/src/component/streaming_md/math_layout/`

- enum: `MathBracketKind`, `MathNode`, `MathOperatorKind`
- fn: `layout_math_boxes`, `measure_math_node`, `paint_math_node`, `parse_latex_math`
- struct: `EuvMathCanvas`, `MathBoxMetrics`, `MathPaintBox`

### `ui/src/component/streaming_md/parser/`

- enum: `StreamingMdBlockKind`, `StreamingMdInline`
- fn: `parse_streaming_inlines`
- struct: `CitationSource`, `StreamingFootnote`, `StreamingMarkdownParser`, `StreamingMdBlock`, `StreamingMdListItem`, `StreamingParseDelta`

### `ui/src/component/streaming_md/widget/`

- fn: `format_thinking_header`
- struct: `EuvStreamingMarkdown`
- type: `StreamingCitationCallback`

### `ui/src/component/surface/`

- struct: `EuvButtonGroup`, `EuvFooter`, `EuvGrid`, `EuvNavbar`, `EuvPageContainer`, `EuvPanel`, `EuvScrollArea`, `EuvSpace`, `EuvSplitter`
- struct: `EuvToggle`

### `ui/src/component/viewport3d/`

- const: `VIEWPORT3D_DEFAULT_DISTANCE`, `VIEWPORT3D_DEFAULT_FOV_DEG`, `VIEWPORT3D_DEFAULT_HEIGHT`, `VIEWPORT3D_DEFAULT_LIVE_LINK_URL`, `VIEWPORT3D_DEFAULT_PITCH_RAD`, `VIEWPORT3D_DEFAULT_YAW_RAD`, `VIEWPORT3D_INSPECTOR_WIDTH`
- enum: `EuvViewport3DDebugView`, `EuvViewport3DInspectorTab`, `EuvViewport3DLiveLinkStatus`, `EuvViewport3DMode`, `EuvViewport3DNavigationMode`
- fn: `draw_viewport3d_studio_grid`, `format_viewport3d_camera_readout`, `project_world_point_to_viewport`, `render_viewport3d_world_frame`, `viewport3d_status_label`, `viewport3d_status_tone`
- struct: `EuvViewport3D`, `EuvViewport3DAnimState`, `EuvViewport3DCameraState`, `EuvViewport3DCollectionItem`, `EuvViewport3DFrameOptions`, `EuvViewport3DLiveLinkState`, `EuvViewport3DMaterialItem`, `EuvViewport3DNodeItem`, `EuvViewport3DSceneSummary`
- type: `Viewport3DAnimCallback`, `Viewport3DCameraSwitchCallback`, `Viewport3DCollectionCallback`, `Viewport3DDebugViewCallback`, `Viewport3DKeyCallback`, `Viewport3DLiveLinkCallback`, `Viewport3DLiveLinkReloadCallback`, `Viewport3DMaterialCallback`, `Viewport3DNodeCallback`
- type: `Viewport3DPainter`, `Viewport3DPickCallback`

### `ui/src/component/vscode_explorer/`

- const: `VSCODE_DEFAULT_DARK_THEME_NAME`, `VSCODE_DEFAULT_ICON_THEME_ID`, `VSCODE_DEFAULT_LIGHT_THEME_NAME`, `VSCODE_EVA_DARK_ACTIVE_FG`, `VSCODE_EVA_DARK_BORDER`, `VSCODE_EVA_DARK_CHEVRON`, `VSCODE_EVA_DARK_FG`, `VSCODE_EVA_DARK_GIT_ADDED`, `VSCODE_EVA_DARK_GIT_CONFLICTING`
- const: `VSCODE_EVA_DARK_GIT_DELETED`, `VSCODE_EVA_DARK_GIT_IGNORED`, `VSCODE_EVA_DARK_GIT_MODIFIED`, `VSCODE_EVA_DARK_GIT_RENAMED`, `VSCODE_EVA_DARK_GIT_STAGE_MODIFIED`, `VSCODE_EVA_DARK_GIT_UNTRACKED`, `VSCODE_EVA_DARK_HOVER_ALPHA`, `VSCODE_EVA_DARK_HOVER_RGB`, `VSCODE_EVA_DARK_INACTIVE_SEL_BG`
- const: `VSCODE_EVA_DARK_SECTION_BG`, `VSCODE_EVA_DARK_SECTION_FG`, `VSCODE_EVA_DARK_SIDEBAR_BG`, `VSCODE_EVA_LIGHT_BORDER`, `VSCODE_EVA_LIGHT_CHEVRON`, `VSCODE_EVA_LIGHT_FG`, `VSCODE_EVA_LIGHT_GIT_ADDED`, `VSCODE_EVA_LIGHT_GIT_CONFLICTING`, `VSCODE_EVA_LIGHT_GIT_DELETED`
- const: `VSCODE_EVA_LIGHT_GIT_IGNORED`, `VSCODE_EVA_LIGHT_GIT_MODIFIED`, `VSCODE_EVA_LIGHT_GIT_RENAMED`, `VSCODE_EVA_LIGHT_GIT_STAGE_MODIFIED`, `VSCODE_EVA_LIGHT_GIT_UNTRACKED`, `VSCODE_EVA_LIGHT_HOVER_ALPHA`, `VSCODE_EVA_LIGHT_HOVER_RGB`, `VSCODE_EVA_LIGHT_INACTIVE_SEL_BG`, `VSCODE_EVA_LIGHT_MUTED`
- const: `VSCODE_EVA_LIGHT_SECTION_BG`, `VSCODE_EVA_LIGHT_SIDEBAR_BG`, `VSCODE_EXPLORER_BADGE_FONT_SIZE`, `VSCODE_EXPLORER_BADGE_SLOT_W`, `VSCODE_EXPLORER_BASE_PAD_LEFT`, `VSCODE_EXPLORER_CHEVRON_GAP`, `VSCODE_EXPLORER_COLLAPSE_ALL_LABEL`, `VSCODE_EXPLORER_DEFAULT_MAX_HEIGHT`, `VSCODE_EXPLORER_DOT_ALPHA`
- const: `VSCODE_EXPLORER_DOT_SIZE`, `VSCODE_EXPLORER_EXPAND_ALL_LABEL`, `VSCODE_EXPLORER_FILTER_PLACEHOLDER`, `VSCODE_EXPLORER_FONT_SIZE`, `VSCODE_EXPLORER_HEADER_FONT_SIZE`, `VSCODE_EXPLORER_HEADER_TITLE`, `VSCODE_EXPLORER_ICON_GAP`, `VSCODE_EXPLORER_ICON_MAX_RASTER_PX`, `VSCODE_EXPLORER_ICON_MIN_RASTER_PX`
- const: `VSCODE_EXPLORER_ICON_RASTER_PX`, `VSCODE_EXPLORER_ICON_SIZE`, `VSCODE_EXPLORER_IGNORED_ICON_ALPHA`, `VSCODE_EXPLORER_INDENT_STEP`, `VSCODE_EXPLORER_MAX_INDENT_DEPTH`, `VSCODE_EXPLORER_NO_MATCHES_LABEL`, `VSCODE_EXPLORER_ROW_HEIGHT`, `VSCODE_EXPLORER_ROW_INSET_X`, `VSCODE_EXPLORER_ROW_RADIUS`
- const: `VSCODE_GIT_BADGE_A`, `VSCODE_GIT_BADGE_CONFLICT`, `VSCODE_GIT_BADGE_D`, `VSCODE_GIT_BADGE_M`, `VSCODE_GIT_BADGE_R`, `VSCODE_GIT_BADGE_U`, `VSCODE_ICONS_BUNDLE_BYTES`, `VSCODE_ICONS_BUNDLE_MAGIC`, `VSCODE_ICONS_BUNDLE_VERSION`
- const: `VSCODE_ICONS_EXPECTED_SVG_COUNT`
- enum: `VscodeGitStatus`
- fn: `active_vscode_explorer_palette`, `active_vscode_icon_theme`, `collect_file_tree_dir_paths`, `count_file_tree_entries`, `decode_embedded_vscode_icons_bundle_into`, `draw_vscode_indent_guides`, `embedded_vscode_file_raster_icon`, `embedded_vscode_folder_raster_icon`, `embedded_vscode_icon_theme`
- fn: `embedded_vscode_icons_bundle`, `flatten_file_tree_nodes`, `mount_vscode_explorer_rows`, `normalize_rel_path`, `parse_vscode_git_porcelain`, `parse_vscode_hex_color`, `rasterize_vscode_svg_bytes`, `rasterize_vscode_svg_icon`, `rasterize_vscode_svg_icon_for_mode`
- fn: `resolve_vscode_icon_raster_px`, `strip_jsonc`
- struct: `EmbeddedVscodeIconsBundle`, `EuvFileExplorer`, `EuvFileTreeNode`, `EuvVscodeExplorerRow`, `VscodeExplorerPalette`, `VscodeIconManifestTier`, `VscodeIconTheme`, `VscodeRasterIcon`
- type: `EuvFileExplorerCallback`, `EuvFileExplorerToggleCallback`, `VscodeRasterIconKey`, `VscodeRasterIconMap`

### `ui/src/hook/context/`

- fn: `active_theme_state`, `bind_fullscreen_context`, `clear_provided_theme`, `enter_fullscreen`, `enter_fullscreen_for_portal`, `exit_fullscreen`, `is_fullscreen_active`, `is_fullscreen_portal_visible`, `live_tokens_untracked`
- fn: `mark_theme_owned`, `provide_theme`, `remap_subtree_theme_excluding`, `remap_subtree_theme_in_place`, `remap_theme_color`, `request_shell_chrome_reveal`, `reset_fullscreen_state`, `sync_external_fullscreen_exit`, `use_fullscreen_active`
- fn: `use_live_tokens`, `use_shell_chrome_reveal_epoch`
- struct: `UiThemeState`

### `ui/src/hook/gesture/`

- const: `SWIPE_MIN_DISTANCE_PX`, `TAP_MAX_DISPLACEMENT_PX`, `TAP_MAX_PATH_LENGTH_PX`
- enum: `GestureKind`
- struct: `GestureRecognizer`

### `ui/src/hook/i18n/`

- struct: `I18nCatalog`

### `ui/src/hook/runtime/`

- fn: `use_breakpoint`, `use_gesture`, `use_gesture_events`, `use_i18n`, `use_router`, `use_theme`, `use_viewport_size`, `use_window`

### `ui/src/overlay_stack/`

- struct: `EuvOverlayStack`, `OverlayStackEntry`

### `ui/src/router/`

- const: `DOUBLE_BACK_EXIT_PROMPT`
- struct: `EuvLink`, `EuvResolvedRoute`, `EuvRouteBuilderFn`, `EuvRouteDef`, `EuvRouteLifecycleEntry`, `EuvRouteMatch`, `EuvRouter`, `EuvRouterOutlet`

### `ui/src/theme/scheme/`

- const: `SCHEME_NAME_ANTDESIGN`, `SCHEME_NAME_BOOTSTRAP`, `SCHEME_NAME_CUPERTINO`, `SCHEME_NAME_DAISYUI`, `SCHEME_NAME_FLUENT`, `SCHEME_NAME_GEIST`, `SCHEME_NAME_HEROUI`, `SCHEME_NAME_LINEAR`, `SCHEME_NAME_MANTINE`
- const: `SCHEME_NAME_MATERIAL`, `SCHEME_NAME_MONOCHROME`, `SCHEME_NAME_NOTION`, `SCHEME_NAME_PARK`, `SCHEME_NAME_RADIX`, `SCHEME_NAME_SHADCN`, `SCHEME_NAME_STRIPE`, `SCHEME_NAME_SUPABASE`
- enum: `DesignScheme`

### `ui/src/theme/token/`

- const: `CONTENT_MAX_WIDTH`, `CONTRAST_MIN_MUTED`, `CONTRAST_MIN_TEXT`, `CONTROL_INSET`, `MOBILE_HEADER_HEIGHT`, `MOTION_EASE_ENTER`, `MOTION_EASE_EXIT`, `MOTION_EMPHASIZED_SECS`, `MOTION_MICRO_SECS`
- const: `MOTION_REDUCED_SECS`, `MOTION_STANDARD_SECS`, `NAV_SIDEBAR_WIDTH`, `RADIUS_PILL`, `SEGMENTED_PILL_FROM_OPACITY`, `SEGMENTED_PILL_FROM_SCALE`, `SEGMENTED_PILL_SLIDE_OFFSET_PX`, `SPACE_2XL`, `SPACE_LG`
- const: `SPACE_MD`, `SPACE_SM`, `SPACE_XL`, `SPACE_XS`, `THEME_CANONICAL_GEOMETRY_METRICS`, `THEME_DROPDOWN_CLOSED_SCALE`, `THEME_DROPDOWN_FROM_OPACITY`, `THEME_DROPDOWN_SLIDE_OFFSET_Y`, `THEME_ICON_FROM_OPACITY`
- const: `THEME_ICON_FROM_SCALE`, `THEME_TRANSITION_FROM_OPACITY`, `UI_PREFS_DEFAULT_STORAGE_KEY`, `Z_INDEX_CHROME`, `Z_INDEX_CONTENT`, `Z_INDEX_DRAWER`, `Z_INDEX_FLOATING`, `Z_INDEX_FULLSCREEN`, `Z_INDEX_MODAL`
- const: `Z_INDEX_OVERLAY`, `Z_INDEX_TOAST`, `Z_INDEX_TOOLTIP`
- enum: `InteractionRole`, `SurfaceRole`, `ThemeModePreference`
- fn: `blend_over`, `cancel_theme_transition`, `concentric_radius`, `contrast_ratio`, `contrast_ratio_hex`, `is_reduced_motion`, `mix_rgb_const`, `motion_duration`, `relative_luminance`
- fn: `segmented_pill_transition`, `set_reduced_motion`, `start_theme_dropdown_enter_transition`, `start_theme_icon_transition`, `start_theme_surface_transition`, `theme_dropdown_enter_transition`, `theme_icon_transition`, `theme_surface_transition`, `use_reduced_motion`
- static: `THEME_TOKENS_LUT`
- struct: `SurfaceColors`, `ThemeGeometry`, `ThemeKey`, `ThemePalette`, `ThemeTokens`, `UiPersistedPrefs`

## euv-macros

[Usage and constraints](api-macros.md)

### `macros/src/`

- macro: `Props`, `component`, `computed`, `emit`, `euv`, `event`, `on`, `state`, `store`
- macro: `style`, `var`, `view`, `watch`

## euv-automation

[Usage and constraints](api-automation.md)

### `automation/src/anomaly/`

- const: `ANOMALY_DEFAULT_CLIP_OVERFLOW_TOLERANCE`, `ANOMALY_DEFAULT_EDGE_PROTRUSION_TOLERANCE`, `ANOMALY_DEFAULT_MAX_CONTROL_HEIGHT_DELTA`, `ANOMALY_DEFAULT_MIN_CONTRAST_ERROR`, `ANOMALY_DEFAULT_MIN_CONTRAST_NORMAL_TEXT`, `ANOMALY_DEFAULT_MIN_NESTED_INSET`, `ANOMALY_DEFAULT_PAINTED_TEXT_OVERLAP_TOLERANCE`, `ANOMALY_DEFAULT_SAFE_AREA_TOLERANCE`, `ANOMALY_DEFAULT_SIBLING_OVERLAP_TOLERANCE`
- const: `UI_ANOMALY_RULE_COUNT`
- enum: `UiAnomalyRule`, `UiAnomalySeverity`
- struct: `UiAnomalyAuditConfig`, `UiAnomalyAuditor`, `UiAnomalyFinding`, `UiAnomalyReport`

### `automation/src/dev_gate/`

- const: `DEV_AI_INSPECTOR_ADDR`, `DEV_BRIDGE_DEFAULT_BUDGET_US`, `DEV_BRIDGE_ERR_ACTION_FORBIDDEN`, `DEV_BRIDGE_ERR_BACKPRESSURE`, `DEV_BRIDGE_ERR_SESSION_EXPIRED`, `DEV_BRIDGE_ERR_UNAUTHORIZED`, `DEV_BRIDGE_HEADER_SESSION_TOKEN`, `DEV_BRIDGE_QUEUE_CAPACITY`
- enum: `DevBridgeCapability`
- struct: `AiObservationFrame`, `DevAutomationBridge`, `DevBridgeSession`

### `automation/src/driver/`

- enum: `AutomationError`, `UiTestStep`
- struct: `UiAutomator`, `UiStepResult`, `UiTestReport`, `UiTestScript`

### `automation/src/e2e/`

- const: `AI_PARITY_SCHEMA_V1`, `E2E_ADAPTER_LIVE_PLATFORM`, `E2E_ERR_AMBIGUOUS_LOCATOR`, `E2E_ERR_ASSERTION_FAILED`, `E2E_ERR_ASSERTION_MUTATION_FORBIDDEN`, `E2E_ERR_DISABLED`, `E2E_ERR_ENVIRONMENT_BLOCKED`, `E2E_ERR_FLOW_RETIRED`, `E2E_ERR_LOCATOR_NOT_FOUND`
- const: `E2E_ERR_OCCLUDED`, `E2E_ERR_RUNTIME_ERROR`, `E2E_ERR_TIMEOUT`, `E2E_ERR_UNSUPPORTED_ADAPTER`, `E2E_ERR_UNSUPPORTED_SCHEMA`, `E2E_ERR_WAIT_TIMEOUT`, `UI_E2E_DEFAULT_FRAME_SAFETY_CAP`, `UI_E2E_DEFAULT_TIMEOUT_MS`, `UI_E2E_DEFAULT_VIRTUAL_FRAME_MS`
- const: `UI_E2E_FLOW_SCHEMA_V1`, `UI_E2E_MAX_RETRIES`, `UI_E2E_MAX_TIMEOUT_MS`, `UI_E2E_MIGRATION_SCHEMA_V1`, `UI_E2E_RESULT_SCHEMA_V1`
- enum: `UiE2eActionKind`, `UiE2eAdapterStatus`, `UiE2eAssertKind`, `UiE2eExecutionMode`, `UiE2eFailureCategory`, `UiE2eLocator`, `UiE2eMigrationStatus`, `UiE2ePlatform`, `UiE2eStepOp`
- enum: `UiE2eStepStatus`, `UiE2eVerdict`, `UiE2eWaitKind`
- struct: `AiCrossPlatformParityVerifier`, `AiParityAuditReport`, `AiPlatformParityEntry`, `AiPlatformProfile`, `DeclaredPlatformAdapter`, `HeadlessE2eAdapter`, `LivePlatformAiSession`, `TerminalCliPipeAdapter`, `TerminalTuiGridAdapter`
- struct: `UiE2eAdapterCapabilities`, `UiE2eAttemptRecord`, `UiE2eEnvironmentMeta`, `UiE2eEventLogEntry`, `UiE2eFixtureMeta`, `UiE2eFlowV1`, `UiE2eHtmlReport`, `UiE2eLocatorChange`, `UiE2eMigrationProposal`
- struct: `UiE2ePlatformMatrixReport`, `UiE2ePlatformRunReport`, `UiE2eRecorder`, `UiE2eReplayer`, `UiE2eResultV1`, `UiE2eRetirementRecord`, `UiE2eStepEvidence`, `UiE2eStepResultV1`, `UiE2eStepV1`
- struct: `UiE2eTargetV1`, `UiE2eVirtualClock`
- trait: `UiE2ePlatformAdapter`

### `automation/src/fixture/`

- const: `ORDER_FIXTURE_NAME`, `ORDER_FLOW_ID_EDIT_QTY`, `ORDER_HEADING_LOADING`, `ORDER_HEADING_READY`, `ORDER_ROUTE_EDIT`, `ORDER_ROUTE_LIST`, `ORDER_STATUS_IDLE`, `ORDER_STATUS_INVALID`, `ORDER_STATUS_SAVED`
- const: `ORDER_STATUS_SAVING`, `ORDER_TEST_ID_API_TOKEN`, `ORDER_TEST_ID_EDITOR_BACK`, `ORDER_TEST_ID_EDITOR_HEADING`, `ORDER_TEST_ID_EDITOR_QTY_INPUT`, `ORDER_TEST_ID_EDITOR_SAVE`, `ORDER_TEST_ID_EDITOR_STATUS`, `ORDER_TEST_ID_HEADING`, `ORDER_TEST_ID_LIST`
- const: `ORDER_TEST_ID_MODAL_BLOCKER`, `ORDER_TEST_ID_ROW_DEMO_001`, `ORDER_TEST_ID_ROW_DEMO_001_OPEN`, `ORDER_TEST_ID_ROW_DEMO_001_QTY`, `ORDER_TEST_ID_ROW_UNMOUNTED`
- struct: `OrderFixtureConfig`, `OrderRecord`, `OrderStoreHandle`, `OrderWorkspaceFixture`

### `automation/src/schema/`

- const: `AI_ACTIONABILITY_AMBIGUOUS`, `AI_ACTIONABILITY_DISABLED`, `AI_ACTIONABILITY_NOT_FOUND`, `AI_ACTIONABILITY_OCCLUDED`, `AI_ACTIONABILITY_OK`, `AI_ACTIONABILITY_UNMEASURED`, `AI_CAPTURE_SOURCE_GPU_READBACK`, `AI_CAPTURE_SOURCE_OS_WINDOW`, `AI_CAPTURE_SOURCE_SOFTWARE_BUFFER`
- const: `AI_CAPTURE_SOURCE_UNSYNCED`, `AI_SCHEMA_JSON_SPEC`, `AI_SCHEMA_PROTOCOL_VERSION`, `AI_SCHEMA_REDACTED_VALUE`, `AI_SCHEMA_V2_PROTOCOL_VERSION`
- enum: `AiAction`, `AiAnomalyKind`, `AiCaptureSource`, `AiGestureKind`, `AiLayoutState`, `AiSchemaRequest`
- struct: `AiA11yNode`, `AiActionabilityReport`, `AiAppHooks`, `AiBatchReport`, `AiBatchStepResult`, `AiDeltaTracker`, `AiEdgesSummary`, `AiFontSummary`, `AiHitTestResult`
- struct: `AiInteractionInfo`, `AiLayoutAnomaly`, `AiLayoutConstraints`, `AiLayoutNode`, `AiLogicalNode`, `AiNodeDigest`, `AiPaintNode`, `AiPerfInfo`, `AiReactiveInfo`
- struct: `AiRect`, `AiRedactedRegion`, `AiRevisionDelta`, `AiRuntimeMeta`, `AiRuntimeSnapshot`, `AiSameFrameCapture`, `AiSchemaProtocol`, `AiSchemaResponse`, `AiStyleSummary`
- struct: `AiSubtreeResult`, `AiTransformSummary`, `AiVirtualListMeta`, `AiWindowInfo`
- type: `AiConfigHandler`, `AiConfigReader`, `AiGameControlHandler`, `AiNavigateHandler`, `AiThemeHandler`

### `automation/src/selector/`

- enum: `UiSelector`

### `automation/src/verify_protocol/`

- const: `VERIFY_BASELINE_SCHEMA_V1`, `VERIFY_DEFAULT_LATENCY_REGRESSION_PCT`, `VERIFY_DEFAULT_MAX_IDLE_CPU_PERCENT`, `VERIFY_DEFAULT_MAX_IDLE_FPS`, `VERIFY_DEFAULT_MAX_SCROLLBAR_GRAB_JUMP_PX`, `VERIFY_DEFAULT_MAX_SHARPNESS_DROP_PCT`, `VERIFY_DEFAULT_MAX_STEADY_STATE_ALLOCS`, `VERIFY_DEFAULT_MAX_TEMPORAL_3D_FLICKER_VAR`, `VERIFY_DEFAULT_MIN_HIDPI_SHARPNESS_SCORE`
- const: `VERIFY_DEFAULT_MIN_REFERENCE_PSNR_DB`, `VERIFY_DEFAULT_MIN_REFERENCE_SSIM`, `VERIFY_DEFAULT_MIN_WCAG_CONTRAST`, `VERIFY_DISPLAY_SNAPSHOT_SCHEMA_V1`, `VERIFY_EVENT_TRACE_SCHEMA_V1`, `VERIFY_PANIC_FORENSICS_SCHEMA_V1`, `VERIFY_PROTOCOL_SCHEMA_V1`, `VERIFY_RUNTIME_TELEMETRY_SCHEMA_V1`
- enum: `MeasuredValue`, `VerifyExecutionMode`, `VerifySeverity`, `VerifySuiteFilter`, `VerifySuiteStatus`, `VerifyVerdict`
- fn: `apply_baseline_evaluation`, `capture_display_snapshot`, `capture_event_trace`, `capture_panic_forensics_report`, `capture_runtime_telemetry`, `compute_framebuffer_sharpness`, `compute_rgba_ssim_psnr`, `dispatch_ai_protocol_json`, `dispatch_headless_ai_protocol_json`
- fn: `euv_ai_protocol_dispatch_json`, `euv_ai_protocol_free_string`, `evaluate_against_baseline`, `evaluate_hidpi_visual_reference_probe`, `evaluate_visual_reference_against_probe`, `host_platform_tag`, `install_wasm_ai_protocol_bridge`, `is_verify_allocator_installed`, `render_hidpi_visual_reference_framebuffer`
- fn: `run_headless_verify_protocol`, `run_live_verify_protocol`, `run_live_verify_protocol_with_config`, `validate_verify_report_structure`
- struct: `InteractionLogicSuiteReport`, `PerfNonRegressionSuiteReport`, `UiConsistencySuiteReport`, `VerifyAllocGuard`, `VerifyBaselineMetrics`, `VerifyBaselineTolerances`, `VerifyBaselineV1`, `VerifyCountingAllocator`, `VerifyDisplayCommandSummary`
- struct: `VerifyDisplayNodeSummary`, `VerifyDisplaySnapshotV1`, `VerifyEventTraceV1`, `VerifyFailure`, `VerifyPanicForensicsReportV1`, `VerifyProtocolReportV1`, `VerifyRunConfig`, `VerifyRuntimeTelemetryV1`, `VerifySuitesReport`
- struct: `VisualQualitySuiteReport`

## euv-cli

[Usage and constraints](api-cli.md)

### `cli/src/args/`

- enum: `BlenderAction`, `Commands`, `DevTargetArg`, `DocsAction`, `HarmonyFormFactorArg`, `ProjectTemplateArg`, `RenderArg`, `ShellKindArg`, `TargetArg`
- enum: `UpdateAction`, `VerifySuiteArg`
- struct: `Cli`, `DocsBuildArgs`, `ServerBindArgs`

### `cli/src/blender/`

- const: `BLENDER_LIVE_LINK_ADDON_FILENAME`, `BLENDER_ROUTE_ASSET`, `BLENDER_ROUTE_DELTA`, `BLENDER_ROUTE_EVENTS`, `BLENDER_ROUTE_HEALTHZ`, `BLENDER_ROUTE_STATUS`, `BLENDER_SSE_EVENT_ASSET`, `BLENDER_SSE_EVENT_DELTA`, `DEFAULT_BLENDER_BAKE_LODS`
- const: `DEFAULT_BLENDER_EVENT_REPLAY_CAP`, `DEFAULT_BLENDER_HEARTBEAT_MS`, `DEFAULT_BLENDER_MAX_ASSET_BYTES`, `DEFAULT_BLENDER_MCP_PORT`, `DEFAULT_BLENDER_SYNC_HOST`, `DEFAULT_BLENDER_SYNC_PORT`, `DEFAULT_BLENDER_WATCH_POLL_MS`, `ENV_EUV_BLENDER_BIN`, `EUV_LIVE_LINK_ADDON_PY`
- const: `EXPORT_BLEND_TO_GLB_PY`
- enum: `BlenderAssetFormat`, `BlenderBinarySource`, `BlenderLiveEventKind`
- fn: `bake_blender_asset`, `build_headless_blend_export_argv`, `cook_blender_asset`, `detect_blender_asset_format`, `detect_blender_doctor`, `discover_blender_addon_dirs`, `export_blend_file_to_glb`, `format_blender_doctor_report`, `format_blender_inspect_report`
- fn: `import_blender_asset`, `inspect_blender_asset`, `install_blender_addon`, `pack_blender_bundle`, `parse_blender_version_line`, `probe_localhost_tcp_port`, `register_blender_live_sync_routes`, `resolve_blender_binary`, `run_blender_live_sync_blocking`
- fn: `run_blender_watch`, `start_blender_live_sync_server`, `validate_blender_asset_id`
- struct: `BlenderAddonInstallConfig`, `BlenderAddonInstallReport`, `BlenderBakeConfig`, `BlenderBakeReport`, `BlenderCookConfig`, `BlenderCookReport`, `BlenderDoctorConfig`, `BlenderDoctorReport`, `BlenderEuv3dSectionSummary`
- struct: `BlenderEuv3dSummary`, `BlenderImportConfig`, `BlenderImportReport`, `BlenderInspectReport`, `BlenderLiveAssetNotice`, `BlenderLiveCameraDelta`, `BlenderLiveDeltaPayload`, `BlenderLiveEventRecord`, `BlenderLiveLightDelta`
- struct: `BlenderLiveMaterialDelta`, `BlenderLiveMorphDelta`, `BlenderLiveSyncConfig`, `BlenderLiveSyncHandle`, `BlenderLiveSyncReport`, `BlenderLiveSyncState`, `BlenderLiveTransformDelta`, `BlenderNativeBlendSummary`, `BlenderPackConfig`
- struct: `BlenderPackEntryReport`, `BlenderPackReport`, `BlenderSceneSummary`, `BlenderStoredAsset`, `BlenderWatchConfig`, `BlenderWatchReport`

### `cli/src/builder/android/`

- enum: `AndroidAbi`, `AndroidTargetKind`
- fn: `append_stored_entries_to_zip`, `assert_release_binary_ai_schema_clean`, `build_android_apk`, `compute_ieee_crc32`, `compute_semver_version_code`, `count_ai_schema_markers`, `decode_signing_base64`, `detect_android_toolchain`, `generate_android_host_project`, `parse_android_abi`, `parse_signing_env_file`
- fn: `render_android_manifest_xml`, `render_mode_const_expr`, `resolve_android_ndk_host_tag`, `resolve_android_ndk_linker`, `resolve_android_signing_spec_with_env`, `resolve_workspace_semver`, `write_icon_or_fallback`
- struct: `AndroidBuildConfig`, `AndroidBuildReport`, `AndroidToolchain`
- type: `MobileIconWriter`

### `cli/src/builder/apple/`

- enum: `AppleTargetKind`
- fn: `build_apple_bundle`, `generate_apple_host_project`, `render_ios_info_plist`, `render_watchos_info_plist`
- struct: `AppleBuildConfig`, `AppleBuildReport`

### `cli/src/builder/archive/`

- const: `ARCHIVE_DEFAULT_DIR_MODE`, `ARCHIVE_DEFAULT_FILE_MODE`, `ARCHIVE_EXECUTABLE_FILE_MODE`, `RELEASE_MANIFEST_FORMAT`, `RELEASE_MANIFEST_NAME`
- fn: `adler32_bytes`, `append_entries_to_zip`, `archive_directory_auto`, `archive_directory_to_tar_gz`, `archive_directory_to_zip`, `crc32_bytes`, `deflate_compress`, `deflate_decompress`, `gzip_compress`
- fn: `gzip_decompress`, `is_safe_release_relative_path`, `is_valid_numeric_semver`, `scan_bytes_for_ai_schema`, `scan_file_for_ai_schema`, `verify_no_ai_schema_leak`, `verify_release_manifest`, `write_release_manifest`, `write_tar_gz_entries`
- fn: `write_zip_entries`, `zlib_compress`, `zlib_decompress`
- struct: `AiSchemaScanReport`, `ReleaseAssetManifest`, `ReleaseManifestFileEntry`, `TarEntryInput`, `ZipEntryInput`

### `cli/src/builder/desktop/`

- const: `DESKTOP_CLI_BIN_NAME`, `DESKTOP_CLI_PACKAGE`, `DESKTOP_DEFAULT_APP_PACKAGE`, `DESKTOP_ICON_LINUX`, `DESKTOP_ICON_LINUX_SIZE`, `DESKTOP_ICON_MACOS`, `DESKTOP_ICON_WINDOWS`
- enum: `DesktopTargetKind`
- fn: `build_desktop_client`, `stage_desktop_artifacts`
- struct: `DesktopBuildConfig`, `DesktopBuildReport`

### `cli/src/builder/ecosystem/`

- enum: `HarmonyAbi`, `HarmonyDeviceKind`, `MiniAppVendor`, `QuickAppVendor`, `WearableVendor`
- fn: `build_harmony_app`, `build_miniapp_targets`, `build_quickapp_targets`, `build_shared_wasm_host`, `build_wearable_targets`, `generate_harmony_atomic_project`, `generate_harmony_project`, `generate_miniapp_project`, `generate_quickapp_project`
- fn: `parse_harmony_device_kind`, `parse_miniapp_vendors`, `parse_quickapp_vendors`, `parse_wearable_vendors`, `patch_wasm_host_glue`
- struct: `HarmonyBuildConfig`, `HarmonyBuildReport`, `MiniAppBuildConfig`, `MiniAppBuildReport`, `QuickAppBuildConfig`, `QuickAppBuildReport`, `SharedWasmHostArtifacts`, `SharedWasmHostConfig`, `WearableBuildConfig`
- struct: `WearableBuildReport`

### `cli/src/builder/icon/`

- const: `ANDROID_ADAPTIVE_FOREGROUND_SPECS`, `ANDROID_MIPMAP_SPECS`, `DEFAULT_BRAND_ICON_1024_PNG`, `DEFAULT_BRAND_LOGO_DATA_URI`, `ENV_APP_ICON`, `ICNS_ICON_SPECS`, `ICON_STUDIO_LIGHT_BG_RGB`, `ICON_STUDIO_PEARL_EDGE_RGB`, `ICO_ICON_SIZES`
- const: `IOS_BUNDLE_ICON_SPECS`, `LINUX_HICOLOR_ICON_SIZES`, `PNG_DATA_URI_PREFIX`, `WEB_BUNDLE_ICON_SPECS`, `WEB_RAW_ICON_SPECS`
- fn: `compose_android_adaptive_foreground`, `compose_android_legacy_icon`, `compose_android_round_icon`, `compose_apple_opaque_icon`, `compose_macos_icon`, `compose_studio_badge_icon`, `compose_studio_card_icon`, `composite_rgba_on_background`, `convert_png_file_to_android_adaptive_foreground`
- fn: `convert_png_file_to_android_legacy_icon`, `convert_png_file_to_android_round_icon`, `convert_png_file_to_apple_app_icon`, `convert_png_file_to_studio_card_icon`, `crop_icon_optical_bounds`, `decode_base64`, `decode_png_rgba`, `default_brand_logo_png_bytes`, `encode_base64`
- fn: `encode_icns_from_rgba`, `encode_ico_from_rgba`, `encode_png_rgb`, `encode_png_rgba`, `flatten_png_file_to_opaque_rgb`, `resize_rgba`, `resolve_icon_data_uri`, `resolve_icon_png_bytes`, `resolve_icon_rgba`
- fn: `write_android_mipmap_icons`, `write_icon_icns`, `write_icon_ico`, `write_icon_png`, `write_ios_bundle_icons`, `write_linux_desktop_icons`, `write_opaque_icon_png`, `write_web_icons`, `write_web_raw_icons`
- struct: `RgbaImage`

### `cli/src/builder/pipeline/`

- const: `PIPELINE_STATUS_FAILED`, `PIPELINE_STATUS_PASSED`, `PIPELINE_STATUS_SKIPPED`
- enum: `TargetBuildStatus`
- fn: `create_builder_dev_rebuild_hook`, `execute_build_pipeline`, `execute_build_pipeline_with_probe`, `format_build_pipeline_report`, `parse_target_name_from_config`, `resolve_effective_pipeline_jobs`, `resolve_pipeline_targets`
- struct: `BuildPipelineConfig`, `BuildPipelineReport`, `TargetBuildOutcome`

### `cli/src/builder/web/`

- const: `ENV_SKIP_WASM_OPT`, `WEB_DEFAULT_ASSET_BASE`, `WEB_DEFAULT_OUT_DIR`, `WEB_DEFAULT_PACKAGE`, `WEB_DEFAULT_TITLE`
- fn: `build_web_bundle`, `build_web_rustflags`, `build_web_theme_variants`, `compute_workspace_source_fingerprint`, `normalize_web_asset_base`, `package_web_bundle_directory`, `render_web_app_manifest`, `render_zero_js_web_html`, `resolve_web_package_metadata`
- fn: `transform_web_bindgen_glue`, `verify_zero_js_web_bundle`
- struct: `ThemeVariantBuildReport`, `WebBuildConfig`, `WebBuildReport`, `WebPackageMetadata`

### `cli/src/command/`

- fn: `collect_doctor_report`, `execute_cli`, `format_doctor_report`, `package_zero_js_web_bundle`, `resolve_check_steps`, `resolve_check_steps_many`, `resolve_run_step`, `resolve_run_step_with_form_factor`, `scaffold_project`
- struct: `DoctorReport`, `ScaffoldReport`, `TargetReadiness`

### `cli/src/config/`

- const: `CARGO_LOCK_NAME`, `CRATE_WASM_BINDGEN`, `EUV_TOML_NAME`
- fn: `find_euv_config_path`, `load_euv_config`, `parse_euv_toml`, `resolve_cargo_lock_package_version`, `resolve_effective_package`, `resolve_effective_version`, `resolve_workspace_metadata`, `semver_to_version_code`
- struct: `EuvAppConfig`, `EuvBuildConfig`, `EuvDocsConfig`, `EuvOtaConfig`, `EuvProjectConfig`, `LoadedEuvConfig`, `WorkspaceMetadata`, `WorkspacePackageInfo`

### `cli/src/dx/clean/`

- fn: `execute_clean`, `format_clean_report`
- struct: `CleanEntry`, `CleanOptions`, `CleanReport`

### `cli/src/dx/completions/`

- fn: `generate_completions`

### `cli/src/dx/doctor/`

- fn: `collect_full_doctor_report`, `collect_full_doctor_report_from_probe`, `format_full_doctor_report`, `format_targets_table`, `run_doctor_fix`
- struct: `DoctorFixResult`, `FullDoctorReport`, `ToolProbeEntry`

### `cli/src/dx/inspect/`

- fn: `format_dist_inspect_report`, `format_live_inspect_report`, `inspect_dist_directory`, `inspect_live_bridge`
- struct: `DistFileStat`, `DistInspectReport`, `LiveInspectReport`

### `cli/src/dx/output/`

- enum: `StatusBadge`
- fn: `format_bytes_human`, `format_duration_ms`, `format_step_summary`, `run_command_streaming`
- struct: `CommandRunMetrics`, `StepTiming`, `TerminalTable`

### `cli/src/dx/scaffold/`

- fn: `format_scaffold_report`, `scaffold_with_options`
- struct: `ScaffoldOptions`

### `cli/src/fmt/`

- fn: `build_cargo_fmt_args`, `format_euv_macros_in_source`, `format_workspace_macros`, `resolve_cargo_fmt_manifest_path`, `run_cargo_fmt_for_root`, `run_unified_base_fmt`
- struct: `FmtReport`

### `cli/src/hot/`

- const: `DEFAULT_DEV_DEBOUNCE_MS`, `DEFAULT_DEV_HOST`, `DEFAULT_DEV_OTA_CHANNEL`, `DEFAULT_DEV_OTA_PROJECT`, `DEFAULT_DOCS_OUT_DIR`, `DEV_OTA_CLIENT_CACHE_SUBDIR`, `DEV_OTA_STORE_SUBDIR`, `DEV_STATUS_ENDPOINT`, `ENV_DEV_UPDATE_SIGNING_KEY`
- const: `HMR_ENDPOINT`, `HMR_ERROR_OVERLAY_ID`, `OTA_DEV_SIGNING_KEY`, `OTA_MANIFEST_ENDPOINT`, `OTA_MODULE_ENDPOINT`, `OTA_SLOT_DEV`
- enum: `HmrEventKind`, `SwapOutcome`
- fn: `build_child_dev_env`, `build_dev_ota_state`, `build_docs_site`, `inject_dev_hmr_into_html`, `mime_type_for_path`, `push_hot_ota_artifact`, `resolve_dev_ota_identity`, `resolve_dev_ota_store_dir`, `resolve_static_file_with_spa`
- fn: `resolve_web_package_dir`, `run_dev_blocking`, `run_dev_blocking_with_hook`, `run_target_for_dev`, `start_dev_server`, `start_dev_server_with_hook`
- struct: `BuildBeforeSwapController`, `DebouncedWatcher`, `DevServerConfig`, `DevServerHandle`, `DevServerReport`, `FileChangeSet`, `FileStamp`, `HmrEvent`, `HmrHub`
- struct: `OtaBundleState`, `OtaManifest`, `WatchSnapshot`
- type: `DevRebuildHook`

### `cli/src/platform/`

- const: `TRIPLE_ANDROID`, `TRIPLE_HARMONY`, `TRIPLE_IOS`, `TRIPLE_IOS_SIM`, `TRIPLE_LINUX`, `TRIPLE_LINUX_ARM64`, `TRIPLE_MACOS`, `TRIPLE_MACOS_X64`, `TRIPLE_VELA`
- const: `TRIPLE_WATCHOS`, `TRIPLE_WEB`, `TRIPLE_WINDOWS`, `TRIPLE_WINDOWS_ARM64`
- enum: `TargetCategory`
- fn: `category_for_target`, `expand_target_arg`, `host_native_target`, `resolve_all_concrete_targets`, `resolve_build_plans`, `resolve_build_plans_for_targets`, `resolve_build_plans_with_form_factor`, `resolve_production_targets`, `resolve_target_specs`
- fn: `resolve_target_specs_many`, `resolve_targets_dedup`, `spec_for_platform`, `target_triple_for_host`
- struct: `BuildPlan`, `BuildStep`, `HostCapabilityProbe`, `TargetCapability`, `TargetSpec`

### `cli/src/update_server/`

- const: `DEFAULT_OTA_CONFIG_FILE`, `DEFAULT_OTA_DEV_CHANNEL`, `DEFAULT_OTA_GC_KEEP_RELEASES`, `DEFAULT_OTA_PROD_CHANNEL`, `DEFAULT_OTA_PROJECT_NAME`, `DEFAULT_OTA_SIGNING_KEY_ENV`, `DEFAULT_UPDATE_ACCENT_RGB`, `DEFAULT_UPDATE_EVENT_LOG_CAP`, `DEFAULT_UPDATE_HEARTBEAT_MS`
- const: `DEFAULT_UPDATE_ROUTE`, `DEFAULT_UPDATE_SERVER_HOST`, `DEFAULT_UPDATE_SERVER_PORT`, `DEFAULT_UPDATE_SLOT`, `DEFAULT_UPDATE_STORE_PATH`, `DEFAULT_UPDATE_WATCH_POLL_MS`, `DEFAULT_WRITER_LOCK_STALE_SECS`, `OTA_CONFIG_SCHEMA_V1`, `OTA_KEYGEN_BIT_LENGTH`
- const: `STORE_DIR_BLOBS`, `STORE_DIR_CHANNELS`, `STORE_DIR_EVENTS`, `STORE_DIR_RELEASES`, `STORE_DIR_SHA256`, `STORE_DIR_STAGING`, `STORE_DIR_STATE`, `STORE_DIR_TRACKS`, `UPDATE_ROUTE_BLOB`
- const: `UPDATE_ROUTE_EVENTS`, `UPDATE_ROUTE_HEALTHZ`, `UPDATE_ROUTE_MANIFEST`
- enum: `ByteRangeSpec`
- fn: `build_dynamic_wasm_widget`, `build_health_response`, `detect_lan_ip_addresses`, `diff_ota_releases`, `etag_matches_if_none_match`, `gc_ota_store`, `generate_ota_keygen_report`, `generate_signing_key_hex`, `handle_embedded_v1_ota_request`
- fn: `init_ota_store`, `parse_http_byte_range`, `parse_v1_events_path`, `push_watched_ota_source`, `register_update_routes`, `resolve_proxy_base_url`, `run_ota_dev_blocking`, `run_update_server_blocking`, `sse_topic_for_channel`
- fn: `start_update_server`, `validate_dynamic_wasm_bytes`, `validate_store_identifier`, `verify_ota_store`
- struct: `BlobRouteHook`, `ChannelPointer`, `ChannelStatusEntry`, `DynamicWasmValidation`, `EmbeddedOtaResponse`, `EventsRouteHook`, `HealthRouteHook`, `KeygenReport`, `ManifestRouteHook`
- struct: `OtaArtifactDiff`, `OtaBuildConfig`, `OtaBuildReport`, `OtaDevConfig`, `OtaDevReport`, `OtaGcConfig`, `OtaGcReport`, `OtaInitConfig`, `OtaInitReport`
- struct: `OtaProjectConfig`, `OtaReleaseDiff`, `OtaVerifyConfig`, `OtaVerifyIssue`, `OtaVerifyReport`, `PublishReport`, `StageReport`, `StoredReleaseEvent`, `UpdateHealthResponse`
- struct: `UpdateServerConfig`, `UpdateServerHandle`, `UpdateServerReport`, `UpdateServerState`, `UpdateStore`, `UpdateStoreStatus`

### `cli/src/verify/`

- const: `DEFAULT_VERIFY_BASELINE_PATH`
- fn: `execute_verify_command`, `fetch_live_verify_report`, `fetch_live_verify_report_with_flags`, `format_verify_comparison_table`, `format_verify_report_table`, `load_verify_baseline`, `load_verify_report`
- struct: `VerifyCliOptions`

## euv-docs

[Usage and constraints](api-docs.md)

### `docs/src/bundle/`

- const: `DOCS_FLAG_DEBUG`, `DOCS_FLAG_LOCALE`, `DOCS_FLAG_RELEASE`, `DOCS_FLAG_STATIC_HTML`
- fn: `build_multilocale_wasm_site`, `render_wasm_locale_shell_html`, `render_wasm_locale_shell_html_with_size`, `transform_wasm_glue_inline`

### `docs/src/codec/`

- const: `CODEC_MAGIC`, `CODEC_VERSION`, `CODEC_WINDOW_SIZE`
- enum: `DocsCodecError`
- fn: `compress_docs_bytes`, `decompress_docs_bytes`, `pack_site_bundle`, `unpack_site_bundle`
- struct: `PackedPageBody`, `PackedSiteBundle`

### `docs/src/command/`

- fn: `build_docs_command_entries`, `docs_command_next_selection`, `docs_command_resolve_enter`

### `docs/src/generator/`

- fn: `build_docs_bundle`, `generate_static_docs`, `generate_static_docs_with_options`, `render_page_html`
- struct: `DocsBuildOptions`, `GeneratedSiteReport`

### `docs/src/model/`

- const: `DEFAULT_DOC_TITLE`, `DOCS_CATALOG_API_PATH`, `DOCS_CATALOG_CARD_CLASS`, `DOCS_OFFICIAL_LOGO_URL`, `DOCS_SITE_TAGLINE`, `DOCS_SITE_TITLE`, `EUV_DOCS_RELEASE_MARKER`
- enum: `DocBlock`
- struct: `DocCatalogNode`, `DocDirFrontmatter`, `DocFooterItem`, `DocFrontmatter`, `DocHomeAction`, `DocHomeFeature`, `DocHomeStat`, `DocLocaleConfig`, `DocNavbarItem`
- struct: `DocPage`, `DocSite`, `DocSiteConfig`, `DocSiteFrontmatter`, `DocTocItem`, `DocTocTreeNode`, `DocsCatalogArtifact`, `SearchIndexEntry`

### `docs/src/parser/`

- fn: `load_doc_site`, `load_doc_site_with_options`, `load_locale_site`, `load_site_config`, `parse_markdown_page`, `unique_locales`

### `docs/src/viewer/`

- const: `BTN_DIRECTORY_A11Y`, `DOCS_BNAV_CATALOG_EN`, `DOCS_BNAV_CATALOG_JA`, `DOCS_BNAV_CATALOG_KO`, `DOCS_BNAV_CATALOG_ROUTE`, `DOCS_BNAV_CATALOG_ZH`, `DOCS_BNAV_HOME_EN`, `DOCS_BNAV_HOME_JA`, `DOCS_BNAV_HOME_KO`
- const: `DOCS_BNAV_HOME_ZH`, `DOCS_DIRECTORY_ROUTE`, `DOCS_FLAG_GENERATE`, `DOCS_FLAG_HEADLESS`, `DOCS_FLAG_INTERACTIVE`, `DOCS_SCROLL_STORAGE_KEY`, `DOCS_THEME_PREFS_STORAGE_KEY`, `DOCS_UNLOCKED_STORAGE_KEY`, `DOCS_WINDOW_HEIGHT`
- const: `DOCS_WINDOW_TITLE`, `DOCS_WINDOW_WIDTH`
- fn: `apply_docs_history_navigation`, `asset_base_for_locale_prefix`, `build_docs_footer_segments`, `build_locale_switch_url`, `docs_default_render_config`, `docs_scheme_display_label`, `format_catalog_bytes`, `format_catalog_utc`, `mount_doc_page`
- fn: `mount_doc_page_with_context`, `mount_docs_catalog`, `mount_docs_footer`, `mount_docs_viewer`, `mount_docs_viewer_with_state`, `normalize_docs_history_target`, `parse_catalog_artifacts_json`, `render_docs_app`, `render_docs_smoke`
- fn: `resolve_locale_switch_href`, `resolve_site_root_from_pathname`
- struct: `DocsViewerState`

## euv-benchmarks

[Usage and constraints](api-benchmarks.md)

### `benchmarks/src/allocator/`

- fn: `allocation_tracking_active`, `measure_allocations`, `probe_native_heap_lifecycle`, `snapshot_raw_alloc_counters`
- struct: `AllocationScopeGuard`, `AllocationSnapshot`, `CountingAllocator`, `NativeHeapLifecycleProbe`, `RawAllocCounters`

### `benchmarks/src/hotspot_stress/`

- const: `BENCH_FLAG_HOTSPOT_STRESS`, `HOTSPOT_LAYOUT_DEEP_FLEX`, `HOTSPOT_LAYOUT_DIRTY_10K`, `HOTSPOT_LAYOUT_PARALLEL_SOA_10K`, `HOTSPOT_LAYOUT_TEXT_MEASURE_CACHE`, `HOTSPOT_REACTIVE_DIAMOND_32`, `HOTSPOT_REACTIVE_FANOUT_1K`, `HOTSPOT_RENDER_DL_10K_SCROLL`, `HOTSPOT_RENDER_GLYPH_SHAPING_500`
- const: `HOTSPOT_RENDER_HW_5K_CULL_TEXT`, `HOTSPOT_RENDER_SW_1080P_MULTI_RECT`, `HOTSPOT_SCENE_DIRTY_PROP_10K`, `HOTSPOT_SCENE_HITTEST_10K_TOP`, `HOTSPOT_SCENE_POINTER_ROUTE_5K`, `HOTSPOT_SCENE_SCROLL_DISPATCH_10K`, `HOTSPOT_VISUAL_BACKEND_OVERHEAD`, `HOTSPOT_VISUAL_HIDPI_QUALITY`, `HOTSPOT_VISUAL_WATER3D_HORIZON`
- fn: `format_hotspot_stress_report`, `hotspot_layout_deep_flex_tree`, `hotspot_layout_dirty_subtree_10k`, `hotspot_layout_parallel_soa_10k`, `hotspot_layout_text_measure_cache`, `hotspot_reactive_deep_diamond_32`, `hotspot_reactive_fanout_1000`, `hotspot_render_display_list_10k_scroll`, `hotspot_render_glyph_atlas_shaping_500`
- fn: `hotspot_render_hardware_5k_cull_text`, `hotspot_render_software_1080p_multi_rect`, `hotspot_scene_dirty_propagation_10k`, `hotspot_scene_hittest_10k_scroll_top`, `hotspot_scene_pointer_move_5k`, `hotspot_scene_scroll_dispatch_10k`, `hotspot_stress_to_json`, `hotspot_visual_backend_dispatch_overhead`, `hotspot_visual_hidpi_quality`
- fn: `hotspot_visual_water3d_horizon`, `run_filtered_hotspot_stress_suite`
- struct: `HotspotStressEntry`, `HotspotStressReport`, `VisualQualityMetrics`, `Water3dHorizonMetrics`

### `benchmarks/src/observability/`

- const: `BENCH_FLAG_OBSERVABILITY_JSON`, `OBSERVABILITY_BUDGET_VERSION_V1`, `OBSERVABILITY_DEFAULT_COMMIT`, `OBSERVABILITY_DEFAULT_PROFILE`, `OBSERVABILITY_SCHEMA_VERSION_V1`, `OBSERVABILITY_TARGET_144HZ_MS`
- enum: `ObservabilityCoverageStatus`, `ObservabilityExecutionKind`, `ObservabilityFindingClass`, `ObservabilityMetricStatus`, `ObservabilityPlatform`, `ObservabilityStatistic`, `ObservabilityStatus`, `ObservabilityThresholdRule`, `ObservabilityUnit`
- fn: `emit_adaptive_observability_report`, `emit_stress_observability_report`, `observability_report_to_json`, `validate_observability_report`
- struct: `ObservabilityBuild`, `ObservabilityCoverage`, `ObservabilityEvidence`, `ObservabilityFinding`, `ObservabilityMetric`, `ObservabilityReportV1`, `ObservabilityTarget`, `ObservabilityThreshold`, `ObservabilityTool`
- struct: `ObservabilityWorkload`

### `benchmarks/src/parallel_ab/`

- const: `BENCH_FLAG_PARALLEL_AB`, `PARALLEL_AB1_NAME`, `PARALLEL_AB2_NAME`, `PARALLEL_AB3_NAME`, `PARALLEL_AB4_NAME`, `PARALLEL_AB5_NAME`, `PARALLEL_AB6_NAME`
- fn: `format_parallel_ab_report`, `parallel_ab_report_to_json`, `run_filtered_parallel_ab_suite`, `run_parallel_ab1_sparse_reactive`, `run_parallel_ab2_heavy_text_reflow`, `run_parallel_ab3_massive_grid_20k`, `run_parallel_ab4_50k_spring_indirect`, `run_parallel_ab5_mixed_dashboard`, `run_parallel_ab6_pipelined_dirty_span`
- struct: `ParallelAbCaseResult`, `ParallelAbReport`

### `benchmarks/src/stress/`

- const: `BENCH_FLAG_STRESS_MATRIX`, `BUDGET_144HZ_MS`, `BUDGET_240HZ_US`, `BUDGET_360HZ_US`, `BUDGET_480HZ_US`
- fn: `format_stress_matrix_report`, `run_filtered_stress_matrix`, `run_stress_matrix`, `stress_cold_start_ttff`, `stress_floating_portal_overlay_240hz`, `stress_game2d_240hz_stability`, `stress_game2d_480hz_pacing`, `stress_game3d_240hz_stability`, `stress_game3d_240hz_stability_gpu`, `stress_game3d_480hz_city_hud_pacing`
- fn: `stress_game3d_ue5_dense_city_240hz`, `stress_idle_anim_480hz_stability`, `stress_matrix_to_json`, `stress_partial_single_row_update_ab`, `stress_pointer_move_480hz_stability`, `stress_scroll_240hz_stability`, `stress_terminal_tui_diff`, `stress_virtual_list_scroll_tail`, `stress_window_resize_reflow`
- struct: `LatencyDistribution`, `PartialDamageAbSummary`, `StressMatrixEntry`, `StressMatrixReport`

### `benchmarks/src/suite/`

- const: `BENCH_FLAG_FILTER`, `BENCH_FLAG_JSON`
- fn: `bench_app_smooth_scroll_fractional`, `bench_font_text_wrap_measure_cache`, `bench_game3d_cinematic_max_rt`, `bench_game3d_pbr_bvh_raytrace`, `bench_game3d_ue5_dense_city_hiz_tsr`, `bench_game_ecs_physics`, `bench_game_particles`, `bench_hardware_active_batching`, `bench_hardware_gpu_batching`
- fn: `bench_layout_cache`, `bench_reactive_signals_and_memos`, `bench_selector_o1`, `bench_software_full_redraw`, `bench_software_portal_overlay_anim`, `bench_software_primitives_image_vec`, `bench_software_rasterizer`, `bench_software_rounded_clip_cards`, `bench_stress_bulk_reactive_1000`
- fn: `bench_stress_complex_layout_2000`, `bench_stress_hidpi_4x_1440x3168`, `bench_stress_long_list_100k`, `bench_stress_scroll_physics_and_hittest`, `bench_stress_wasm_dynamic_hotswap`, `bench_ui_datatable_filter_select`, `bench_ui_markdown_codeblock_mount`, `bench_ui_router_freeze_switch`, `bench_ui_view_macro_mount_500_nodes`
- fn: `bench_unicode_glyph_atlas`, `format_bench_report`, `report_to_json`, `run_filtered_benchmark_suite`, `run_full_benchmark_suite`
- struct: `BenchMetric`, `BenchReport`

### `benchmarks/src/ttff/`

- const: `BENCH_FLAG_TTFF`
- fn: `bench_cold_start_ttff`, `cold_start_ttff_to_json`, `format_cold_start_ttff_report`, `measure_single_cold_start_ttff`, `run_cold_start_ttff_report`
- struct: `ColdStartTtffReport`, `ColdStartTtffStages`

## euv-showcase

[Showcase and templates](component-templates.md)

### `showcase/src/app/`

- const: `ENV_AI_INSPECTOR_ADDR`, `FLAG_AI_QUERY`, `FLAG_AI_SCHEMA`, `FLAG_AI_URI`, `FLAG_CAPTURE_DIR`, `FLAG_HARDWARE`, `FLAG_HEADLESS`, `FLAG_HYBRID`, `FLAG_INTERACTIVE`
- const: `FLAG_SOFTWARE`, `MACOS_CF_STRING_ENCODING_UTF8`, `MACOS_EVENT_TRACKING_RUN_LOOP_MODE`, `SHOWCASE_WINDOW_HEIGHT`, `SHOWCASE_WINDOW_TITLE`, `SHOWCASE_WINDOW_WIDTH`
- enum: `ShowcaseWebCanvasContextFamily`, `ShowcaseWebPresentationPath`, `ShowcaseWebTimingSource`, `WebDeferredEvent`
- fn: `apply_showcase_history_route`, `capture_showcase_screenshots`, `create_showcase_app`, `create_showcase_app_default`, `create_showcase_app_for_platform`, `create_showcase_app_for_platform_with_viewport`, `create_showcase_app_with_storage`, `create_showcase_app_with_viewport`, `default_showcase_render_config`
- fn: `dispatch_automation_uri`, `map_web_dom_key`, `normalize_web_hash_route`, `resolve_web_hash_route`, `resolve_web_live_presentation_path`, `run_headless_smoke`, `showcase_has_active_game_viewport`, `sync_showcase_adaptive_if_changed`, `web_is_ime_composition_key`, `web_should_dispatch_text_input`
- struct: `ShowcaseAdaptiveSyncKey`, `ShowcaseWebCanvasSlot`, `ShowcaseWebDualCanvasCoordinator`, `WebDeferredEventQueue`

### `showcase/src/pages/ai_studio/`

- fn: `mount_ai_studio_page`

### `showcase/src/pages/automation/`

- fn: `mount_automation_page`

### `showcase/src/pages/blender_studio/`

- const: `BLENDER_FIXTURE_BLEND_BYTES`, `BLENDER_FIXTURE_GLB_BYTES`, `BLENDER_STRESS_MESH_COUNT`, `BLENDER_STRESS_TEXTURE_COUNT`
- enum: `BlenderStudioCameraPreset`, `BlenderStudioPreset`, `BlenderStudioTab`, `BlenderVramBudgetMode`
- fn: `build_massive_stress_euvpak`, `build_stress_lab_world`, `build_studio_preset_world`, `mount_blender_studio_page`
- struct: `BlenderObjectMetrics`, `BlenderStudioRuntime`, `BlenderStudioTelemetry`, `BlenderViewportHandles`, `LazyBlenderStudioScene`

### `showcase/src/pages/charts/`

- const: `ROUTE_CHARTS`
- fn: `mount_charts_page`

### `showcase/src/pages/controls/`

- fn: `mount_controls_page`

### `showcase/src/pages/data/`

- fn: `mount_data_page`

### `showcase/src/pages/display/`

- fn: `mount_display_page`

### `showcase/src/pages/dynamic/`

- fn: `mount_dynamic_page`

### `showcase/src/pages/forms/`

- fn: `mount_forms_page`

### `showcase/src/pages/game/`

- fn: `mount_game_page`

### `showcase/src/pages/game3d/`

- fn: `mount_game3d_page`

### `showcase/src/pages/kit_gallery/`

- fn: `mount_kit_gallery_page`

### `showcase/src/pages/lab/`

- fn: `mount_lab_page`

### `showcase/src/pages/markdown/`

- fn: `mount_markdown_page`

### `showcase/src/pages/media/`

- fn: `mount_media_page`

### `showcase/src/pages/mermaid/`

- fn: `mount_mermaid_page`

### `showcase/src/pages/overlays/`

- fn: `mount_overlays_page`

### `showcase/src/pages/overview/`

- fn: `mount_overview_page`

### `showcase/src/pages/reactive/`

- fn: `mount_reactive_page`

### `showcase/src/pages/render/`

- fn: `mount_render_page`

### `showcase/src/pages/settings/`

- fn: `mount_settings_page`

### `showcase/src/pages/shell/`

- fn: `mount_active_route`, `mount_showcase_root`
- struct: `ShowcaseGlobalBanner`, `ShowcasePage`, `ShowcasePulseEvent`, `ShowcaseRouteSpec`

### `showcase/src/pages/stress/`

- const: `ROUTE_STRESS`, `STRESS_ID_CJK_ATLAS`, `STRESS_ID_DRAWER_ANIM`, `STRESS_ID_GAME_2D_3D`, `STRESS_ID_HIDPI_SHADOW`, `STRESS_ID_LAYOUT_2000`, `STRESS_ID_MACRO_MOUNT`, `STRESS_ID_REACTIVE_1000`, `STRESS_ID_TOUCH_HITTEST`
- const: `STRESS_ID_VLIST_100K`, `STRESS_ID_WASM_HOTSWAP`
- fn: `default_stress_results`, `enqueue_stress_cases`, `execute_stress_batch`, `execute_stress_case`, `is_stress_queue_busy`, `mount_stress_page`, `poll_stress_queue`, `reset_stress_telemetry`, `stress_active_runners`
- fn: `stress_peak_concurrent_runners`, `stress_queue_snapshot`
- struct: `StressCaseResult`, `StressQueueSnapshot`

### `showcase/src/pages/system/`

- fn: `mount_system_page`

### `showcase/src/pages/themes/`

- fn: `mount_themes_page`

### `showcase/src/pages/water/`

- fn: `mount_water_page`

### `showcase/src/pages/window/`

- fn: `mount_window_page`

### `showcase/src/state/`

- const: `PROJECT_GITHUB_URL`, `ROUTE_AI_STUDIO`, `ROUTE_AUTOMATION`, `ROUTE_BLENDER`, `ROUTE_CONTROLS`, `ROUTE_DATA`, `ROUTE_DISPLAY`, `ROUTE_DYNAMIC`, `ROUTE_DYNAMIC_PANEL`
- const: `ROUTE_FORMS`, `ROUTE_GAME`, `ROUTE_GAME_3D`, `ROUTE_KIT_GALLERY`, `ROUTE_LAB`, `ROUTE_MARKDOWN`, `ROUTE_MEDIA`, `ROUTE_MERMAID`, `ROUTE_OVERLAYS`
- const: `ROUTE_OVERVIEW`, `ROUTE_PROMO_LIVE`, `ROUTE_REACTIVE`, `ROUTE_RENDER`, `ROUTE_SETTINGS`, `ROUTE_SYSTEM`, `ROUTE_THEMES`, `ROUTE_WATER`, `ROUTE_WINDOW`
- const: `SHOWCASE_BRAND`, `SHOWCASE_SETTINGS_PREFS_KEY`, `SHOWCASE_THEME_PREFS_KEY`, `SLOT_METRICS_WIDGET`, `SLOT_PROMO_BANNER`, `SLOT_WASM_WIDGET`, `TITLE_WASM_PARTIAL_V1`, `URL_WASM_BAD_ABI`, `URL_WASM_CORRUPTED`
- const: `URL_WASM_FUEL_BOMB`, `URL_WASM_GLOBAL_V1`, `URL_WASM_GLOBAL_V2`, `URL_WASM_HTTP_500`, `URL_WASM_MISSING_EXPORT`, `URL_WASM_OVERSIZED`, `URL_WASM_PARTIAL_V1`, `URL_WASM_PARTIAL_V2`, `URL_WASM_TAMPERED`
- const: `URL_WASM_TIMEOUT_RETRY`, `URL_WASM_TRAP`, `WASM_SHOWCASE_SIGNING_KEY`
- struct: `BlenderStudioSignals`, `ChartsSignals`, `DataSignals`, `DemoOpenWorld3DScene`, `DemoPhysicsScene`, `DynamicSignals`, `Engine3dSignals`, `FormsSignals`, `LabSignals`
- struct: `LazyWaterScene`, `MarkdownSignals`, `MediaSampleBundle`, `MediaSignals`, `OverlaysSignals`, `ReactiveSignals`, `RenderWindowSignals`, `ShowcasePersistedSettings`, `ShowcaseState`
- struct: `StressSignals`, `WasmRegistryEntry`, `WasmSampleBundle`, `WaterSignals`
