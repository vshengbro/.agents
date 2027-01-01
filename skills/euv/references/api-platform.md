# Platform backends, viewport tiling and host adapters

Source baseline: `euv` `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0` (`HeadlessPlatform` `set_*` setters, `WebCanvasContextKind`, `web_runtime`, and `PlatformAudioBridge` synced to `0.79.0`; broader catalog originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).

Public items from `core/src/platform/` are root-re-exported by `euv-core` and
`euv`. The `viewport` source module is declared `pub mod` inside the private
`platform` group and its items are glob-re-exported; external callers use
crate-root paths, not `euv_core::platform::viewport`. Names/signatures were checked
against source. OS/device behavior requires target verification.

## Target model

- `PlatformKind::all_targets() -> [Self; 7]` returns the classic targets.
- `PlatformKind::all_supported_targets() -> [Self; 13]` returns production
  kinds and excludes `Headless`.
- CLI selectors are separate: 38 concrete targets, 36 production build plans.
  Use `euv targets --json` and `euv build --target all --plan --json` to inspect
  the current host rather than deriving readiness from `PlatformKind`.

Unconditional source modules: `backend`, `harmony`, `headless`, `info`,
`miniapp`, `quickapp`, `terminal`, `viewport`, and `wearable`. OS-gated modules:
`android` (`target_os = "android"`), `ios` (`target_os = "ios"`), `linux`,
`macos`, `windows`, and `web` (`target_arch = "wasm32"`).

## Backend contracts and GPU presentation

- `PlatformBackend`: window creation/state, raw handles, event polling/waiting,
  frame-pump pause, CPU framebuffer presentation, GPU frame presentation,
  clipboard, theme, and refresh rate.
- `PlatformStorage`, `PlatformNavigation`, and `PlatformLifecycleBridge`:
  sandboxed storage, host routing, and freeze/resume/destroy semantics.
- `PlatformHostAdapter`: supertrait adding `device_form_factor` and
  `host_vendor_name`.
- Construction/errors: `detect_current_platform`, `create_native_platform`,
  `create_platform_for_kind`, and `PlatformError`.
- GPU payload types: `GpuFrameSubmission`, `GpuPresentReceipt`,
  `GpuOceanScenePass`, `GpuWorld3dScenePass`, `GpuPbrScenePass`,
  `GpuTextureMipUpload`, `GpuWorld3dInstance`, `GpuPbrInstance3D`,
  `GpuPbrDrawBatch`, `GpuPbrMeshBuffer`, and `GpuPbrCullStats`.

`present_gpu_frame` has a default implementation returning
`GpuPresentReceipt::default()`. A receipt with `presented = false` means the
backend used a CPU/fallback path; inspect it instead of assuming GPU success.

### Native events and live resize

`PlatformBackend` also exposes:

- `set_present_mode(PresentMode)` and `present_mode() -> PresentMode`; the
  default is `PresentMode::Immediate`.
- `dequeue_native_events(NativeEventWait) -> NativeEventBatch` and
  `finish_native_events(Vec<WindowEvent>) -> Vec<WindowEvent>`.
- `set_live_resize_active(WindowId, bool)` and
  `sync_live_resize_surface(WindowId, u32, u32, u32, u32, f32)`.

Public types are `NativeEventWait::{Poll, Infinite, Timeout(u32)}`,
`NativeModalToken` (deferred macOS `NSEvent*` or Win32 `MSG` payloads),
`NativeLiveResizeAction::{Begin, Resize, End}`, `NativeEventBatch` (translated
events, modal tokens, and post-sync state), and `LiveResizeTrampolineGuard`.

Public helpers:

- `install_live_resize_trampoline(fn(usize, NativeLiveResizeAction), usize) -> LiveResizeTrampolineGuard`.
- `notify_native_live_resize(NativeLiveResizeAction) -> bool`.
- `dispatch_native_modal_tokens(Vec<NativeModalToken>)`.
- `coalesce_window_events(&mut Vec<WindowEvent>)`.
- `drain_events_preserving_capacity(&mut Vec<WindowEvent>) -> Vec<WindowEvent>`.
- `decode_utf16_wm_char(&mut Option<u16>, u16) -> Option<char>` combines UTF-16 surrogate pairs and filters control characters; the Windows `WM_CHAR` path uses it for supplementary-plane emoji.

Dequeue first, dispatch modal tokens after releasing the mutable backend borrow,
then call `finish_native_events` when post-sync is requested. Modal token
dispatch is implemented on macOS/Windows and is a no-op elsewhere. The drain
helper coalesces events while retaining the source queue's capacity.

## Viewport and tiling

Public types: `ViewportMetrics`, `SurfaceTileLimit`, `SurfaceTileRect`,
`TiledSurfacePlan`, and `TileHitResult`.

- `ViewportMetrics::{from_logical,from_physical,from_exact,has_changed,effective_scale_x,effective_scale_y,logical_size,physical_pixel_area,logical_to_physical,physical_to_logical}`.
- `SurfaceTileLimit::{new,fits_single_surface}` and
  `TiledSurfacePlan::{build,covers_entire_viewport,hit_test_logical,tile_local_to_logical}`.
- Helpers/constants: `plan_tiled_surface`, `hit_test_logical`,
  `compute_effective_tile_dims`, `clamp_viewport_scale`,
  `compute_lossless_physical_dim`, `VIEWPORT_SCALE_MIN = 0.25`,
  `VIEWPORT_SCALE_MAX = 16.0`, `MIN_SURFACE_TILE_DIM = 64`,
  `DEFAULT_MAX_TEXTURE_DIM = 4096`, `VIEWPORT_LOGICAL_EPSILON = 0.001`, and
  `DEFAULT_MAX_SURFACE_AREA = 16_777_216`.

Layout remains in logical pixels; renderers apply physical scale. Use
`from_exact` when both logical geometry and integer backing pixels must be
preserved.

## Headless

`HeadlessPlatform` and `HeadlessWindowRecord` are available on all targets.

`HeadlessPlatform::{default,emulating,set_system_dark_mode,push_event,push_system_event,last_framebuffer}` plus generated `set_refresh_rate_hz`, `set_capture_last_frame`, and `set_a11y_preferences` setters (redundant `with_*` builders were removed in `0.78.8`).

`emulating(kind, scale_factor, safe_area)` injects a platform identity and
metrics; `last_framebuffer(window_id)` returns `None` unless capture was
enabled. This is the preferred deterministic path for layout/render tests, but
it does not prove a physical backend works.

## HarmonyOS / OpenHarmony

Public types include `HarmonyPlatform`, `HarmonyWindowRecord`,
`HarmonyDeviceProfile`, `HarmonyDeviceType`, `HarmonyFoldState`,
`HarmonyGraphicsApi`, `HarmonyLifecycleHook`, `HarmonyWindowMode`,
`HarmonyHostCommand`, `HarmonyAvoidArea`, `HostRenderChannel`,
`HostChannelCapabilities`, `HostChannelSelection`, and
`HostVisualEquivalenceGate`.

Helpers include `resolve_harmony_avoid_area`, `harmony_keycode_to_euv`,
`harmony_mouse_button_to_euv`, `harmony_memory_level_to_pressure`, and
`harmony_copy_rgba_to_strided_buffer`.

The `OH_*` NAPI function declarations are gated by
`#[cfg(target_env = "ohos")]`. Their opaque handle structs (`OhNativeWindow`,
`OhNativeXComponent`, `OhNativeWindowBuffer`, `OhNapiEnv`, `OhNapiValue`,
`OhNativeVSync`, `OhBufferHandle`, `OhRegionRect`, `OhRegion`, and touch/mouse
event types) remain public data types on other targets, but calling the FFI
functions requires an OHOS build. Do not reference the functions from a
non-OHOS build.

## MiniApp and QuickApp

- MiniApp: `MiniAppPlatform`, `MiniAppWindowRecord`, `MiniAppVendor`,
  `MiniAppCanvasMode`, `MiniAppSystemInfo`, `MiniAppCapsuleRect`,
  `MiniAppLifecycleHook`, and `MiniAppHostCommand`.
  `MiniAppVendor::all_vendors()` returns 13 vendors. Helpers:
  `resolve_miniapp_safe_area` and `miniapp_memory_level_to_pressure`.
- QuickApp: `QuickAppPlatform`, `QuickAppWindowRecord`, `QuickAppVendor`,
  `QuickAppDeviceMetrics`, `QuickAppFeatureModule`, `QuickAppLifecycleHook`, and
  `QuickAppHostCommand`. `QuickAppVendor::all_vendors()` returns Alliance and
  Huawei. Helpers: `quickapp_design_px_to_dp` and
  `resolve_quickapp_safe_area`.

Both adapters expose host-channel capability/selection helpers; actual canvas,
WASM, and vendor SDK behavior requires the corresponding host toolchain.

## Terminal

`TerminalPlatform`, `TerminalWindowRecord`, `TerminalHostMode`,
`TerminalColorCapability`, `TerminalStreamKind`, `TerminalCellMetrics`,
`TerminalTtyProbe`, `TerminalRawGuard`, and `TerminalInputParser`.

- `TerminalPlatform::{interactive,static_cli,from_probe,update_refresh_rate_hz,enter_live_tui_session,enter_captured_tui_session,leave_tui_session,primary_window_id,push_raw_input,handle_terminal_resize,write_stdout,write_stderr,present_scene_tree,present_terminal_output,stdout_text,stderr_text,request_exit_with_code,render_mode,opts_out_of_gpu_routing,telemetry_report,write_stdout_batched}`.
- PTY helpers: `terminal_signal_sigwinch_wakeup`,
  `terminal_install_sigwinch_handler`, `terminal_take_sigwinch_resized`,
  `terminal_wait_pty_event`, `terminal_fd_is_tty`, `terminal_query_pty_size`,
  `terminal_probe_tty`, and `terminal_read_pty_bytes`.

`present_scene_tree` returns `Result<TerminalDiffStats, PlatformError>` and can
report an idle zero-byte frame. `request_exit_with_code` propagates the process
exit code; preserve stdout/stderr separation for non-interactive CLI use.

## Wearables

`WearablePlatform`, `WearableWindowRecord`, `WearableProfile`,
`WearableCrownInput`, `WearableVendor`, `WearableShape`, `WearableAmbientMode`,
`WearableCrownMode`, and `WearableHardwareGesture`.

`WearableVendor::all_vendors()` returns nine vendors. Helpers:
`compute_wearable_safe_area`, `compute_wearable_compact_scale`,
`handle_crown_input`, `enter_ambient`, `pulse_ambient_tick`,
`enter_screen_off`, `exit_ambient`, and `handle_hardware_gesture`. Ambient/AOD
behavior and vendor packaging require device verification.

## Platform info and OS-gated adapters

- Info: `PlatformCapabilities`, `DisplayModeInfo`, `FramePacingConfig`,
  `TouchPointerTracker`, and `MobileSessionLifecycle`; helpers include
  `select_highest_refresh_mode`, `compute_frame_pacing`,
  `resolve_mobile_safe_area`, `resolve_safe_area_from_px`,
  `parse_css_safe_area_px`, `parse_web_safe_area_css`, and
  `sanitize_web_safe_area_insets`. The sanitizer removes top insets already
  consumed by normal browser chrome or a canvas offset, preserves standalone/
  fullscreen and true cutout insets, and leaves side/bottom insets intact.
- Android: `AndroidPlatform`, `AndroidWindowRecord`, `AndroidTouchBatchEntry`,
  `AndroidPresentTelemetry`, touch batching, frame-rate, presentation, and
  fault helpers.
- iOS/iPadOS: `IosPlatform`, `IosWindowRecord`, `IosPresentTelemetry`, display
  link/Metal presentation helpers, and `ios_detect_platform_kind`.
- macOS: `MacOsPlatform`, `MacOsWindowRecord`, `MacOsPresentTelemetry`,
  `MacOsPresentationPath`, and AppKit/Metal presentation helpers.
  `macos_notify_system_theme_changed()` marks appearance state dirty and wakes
  an idle AppKit loop; `macos_cf_string_preference(key)` reads a live
  `CFString` preference from the global `CFPreferences` domain.
- Windows: `WindowsPlatform`, `WindowsWindowRecord`,
  `WindowsPresentTelemetry`, `WindowsPresentationPath`, and Win32/DXGI/D3D
  presentation helpers.
- Linux: `LinuxPlatform`, `LinuxWindowRecord`, `LinuxPresentTelemetry`,
  `LinuxPresentationMode`, Wayland SHM swapchain/transport types, and X11 /
  Wayland presentation helpers.
- Web: `WebPlatform`, `WebWindowRecord`, `WebPresentTelemetry`,
  `WebCanvasContextKind::{WebGl2, Canvas2d}` (dead `WebGpu` variant and unused
  `web-sys` GPU features removed in `0.78.8`), `WebPresentationMode`,
  safe-area/DPR probes, demand-RAF scheduling, resize observers, and canvas
  handoff helpers. `core/src/platform/web_runtime/` exports target-neutral
  `WebDeferredEventQueue` (`WEB_DEFERRED_EVENT_CAP = 256`), `WebDeferredEvent`,
  `WebFrameErrorTracker` (`WEB_FRAME_ERROR_BACKOFF_CAP = 16`), and
  `WebSpeechBridge::{web_speech_start_continuous_stt_with_error, web_speech_stop}`
  (exposing browser `SpeechRecognition` / `webkitSpeechRecognition` with
  explicit `onerror` forwarding).
  One-time listeners cache dark-mode preference and invalidate safe-area insets
  on window/`visualViewport` resize or scroll and on standard/WebKit
  `fullscreenchange`. Visibility, online/offline, and
  locale changes update cached state and wake demand-driven rendering. Capture-
  phase pointer/mouse/touch/key listeners unlock Web Audio on the first user
  gesture. The active cursor is preserved across canvas resize and context
  handoff. Evidence: `core/src/platform/web/{enum,fn,impl}.rs` and
  `core/src/platform/web_runtime/{const,enum,impl,struct}.rs`.
- Audio bridge (`core/src/platform/audio/`): `PlatformAudioBridge`,
  `AudioInputConfig`, `AudioCaptureFrame`, `AudioRouteKind`, and
  `AudioCaptureError::{NotStarted, Disconnected, DeviceError(String)}`.
  `audio_capture_start(config) -> bool` returns `false` honestly when no OS
  capture hook is registered unless
  `audio_capture_enable_fallback_loopback(true)` is explicitly enabled;
  `audio_capture_read_pcm(max_samples) -> Result<Option<AudioCaptureFrame>, AudioCaptureError>`
  distinguishes queued frames (`Ok(Some(_))`), active empty reads (`Ok(None)`),
  and session/hardware errors (`Err(_)` via `audio_capture_report_error`).
  `audio_route_current`, `audio_route_respects_external_headset`,
  `audio_route_set`, and `audio_route_set_force` enforce external-headset
  priority unless explicitly overridden.

## Live system appearance

Native backends propagate OS Light/Dark changes through `WindowEvent::ThemeChanged`
or `SystemEvent::ThemeChanged`; applications should update `ThemeModePreference::System`
rather than freezing a startup snapshot.

- macOS installs a one-time `AppleInterfaceThemeChangedNotification` observer, reads `CFPreferences` before AppKit fallback, updates cached window state, and wakes idle loops immediately.
- Linux polls detected desktop appearance at a throttled 500 ms interval during event polling/waiting and emits only actual mode changes.
- Android queues theme changes until the native handle exists, then dispatches `nativeThemeChanged`; Web caches `prefers-color-scheme` and invalidates safe-area/runtime state on relevant viewport changes.
- Windows exposes registry/theme parsing helpers; verify live behavior on the intended Windows session.

Evidence: `core/src/platform/macos/{fn,impl,static}.rs`, `core/src/platform/linux/{const,impl}.rs`, `cli/src/builder/android/euv_activity.java.tmpl`, and `core/src/platform/web/{fn,impl}.rs`.

Relevant source tests: `core/tests/platform/`, `platform_bridge/`,
`window_platform/`, `hidpi_lossless/`, `terminal/`, and `perf_platforms/`.
