# Platform backends, viewport tiling and host adapters

Source: `core/src/platform/` at `6dcbff097e1b3f8508be5196ef354b9470ecf613` / `0.57.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root; `viewport` is declared `pub mod`. Names/signatures checked in source; OS/device behavior requires target verification.

## Target model

`PlatformKind::all_targets()` returns seven classic targets;
`all_supported_targets()` returns 13 production kinds and excludes `Headless`.
These are not the CLI's 38 concrete targets or 36 production build plans.

Source modules are `backend`, `harmony`, `headless`, `info`,
`miniapp`, `quickapp`, `terminal`, `viewport`, `wearable`, plus OS-gated
`android`, `ios`, `linux`, `macos`, `web`, and `windows`.

## Viewport and tiling

`ViewportMetrics`, `SurfaceTileLimit`, `SurfaceTileRect`, `TiledSurfacePlan`,
and `TileHitResult` implement lossless viewport scaling and tiled surfaces.
Use `ViewportMetrics::{from_logical,from_physical,from_exact,logical_to_physical,physical_to_logical}`,
`plan_tiled_surface`, `hit_test_logical`, `clamp_viewport_scale`, and
`compute_lossless_physical_dim`. Layout remains in logical pixels; renderers
apply physical scale.

## HarmonyOS

`HarmonyPlatform`, `HarmonyWindowRecord`, `HarmonyDeviceProfile`,
`HarmonyDeviceType`, `HarmonyGraphicsApi`, `HarmonyHostCommand`, and the
`OH_*` NAPI bindings are public. The `OH_*` declarations are gated by
`#[cfg(target_env = "ohos")]`. Helpers include `resolve_harmony_avoid_area`,
`harmony_keycode_to_euv`, `harmony_mouse_button_to_euv`, and
`harmony_copy_rgba_to_strided_buffer`.

## MiniApp and QuickApp

- MiniApp: `MiniAppPlatform`, `MiniAppVendor`, `MiniAppSystemInfo`,
  `MiniAppLifecycleHook`, `MiniAppHostCommand`, `all_vendors`,
  `resolve_miniapp_safe_area`, and `miniapp_memory_level_to_pressure`.
- QuickApp: `QuickAppPlatform`, `QuickAppVendor`, `QuickAppDeviceMetrics`,
  `QuickAppFeatureModule`, `QuickAppLifecycleHook`, `QuickAppHostCommand`,
  `quickapp_design_px_to_dp`, and `resolve_quickapp_safe_area`.

## Terminal

`TerminalPlatform`, `TerminalHostMode`, `TerminalColorCapability`,
`TerminalTtyProbe`, `TerminalInputParser`, and terminal ANSI/PTY constants are
public. Use `TerminalPlatform::{interactive,static_cli,from_probe,push_raw_input,handle_terminal_resize,present_scene_tree,present_terminal_output,request_exit_with_code}`.
PTY helpers include `terminal_probe_tty`, `terminal_query_pty_size`,
`terminal_read_pty_bytes`, and `terminal_wait_pty_event`.

## Wearables

`WearablePlatform`, `WearableProfile`, `WearableVendor`, `WearableShape`,
`WearableAmbientMode`, `WearableCrownMode`, and `WearableHardwareGesture` are
public. Helpers include `compute_wearable_safe_area`,
`compute_wearable_compact_scale`, `handle_crown_input`, `enter_ambient`,
`pulse_ambient_tick`, and `exit_ambient`.
