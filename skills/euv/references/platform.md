# Platforms, window and OS integration

Source baseline: `euv` `0.73.13` at `f8131536bac6eff5b69c0d9d7957711681d58506`.

Public items from `core/src/platform/`, `core/src/window/`, and the relevant
`core/src/system/` modules are root-re-exported by `euv-core` and `euv`.
The `viewport` source module is declared `pub mod` inside the private
`platform` group and its items are glob-re-exported; external callers use
crate-root paths, not `euv_core::platform::viewport`. Names/signatures were checked
against source; the Rust snippet was not compiled for this reconciliation.
Runtime behavior requires target/device
verification.

euv's default UI path does not require a WebView or browser shell; native
backends call OS APIs directly, while Web uses browser Canvas/WebGPU/WebGL2.
Optional host bridges can embed a WebView sheet.

## `PlatformKind` and target counts

`PlatformKind` has 14 variants: 13 production values plus `Headless`.

- `PlatformKind::all_targets() -> [Self; 7]` returns Web, Android, iOS, iPadOS,
  macOS, Windows, and Linux.
- `PlatformKind::all_supported_targets() -> [Self; 13]` returns the production
  set and excludes `Headless`.
- The CLI is a different model: `TargetArg` has 38 concrete targets including
  `ios-sim`/`ipad-sim`; `TargetArg::All` expands to 36 production targets.
  Source resolvers return 38 concrete targets and 36 production targets;
  `euv targets --json` and `euv build --target all --plan --json` are the CLI
  projections.

| `PlatformKind` | Representative CLI/Rust target | Backend / API |
|---|---|---|
| `Web` | `wasm32-unknown-unknown` | DOM Canvas 2D / WebGPU / WebGL2 via `web-sys` |
| `Android` | `aarch64-linux-android` | NDK `ANativeWindow` + input, Vulkan / GLES |
| `Ios` / `IpadOs` | `aarch64-apple-ios`; simulator `aarch64-apple-ios-sim` | UIKit + CoreGraphics, Metal |
| `MacOs` | host-selected `aarch64-apple-darwin` or `x86_64-apple-darwin` | AppKit `NSWindow`, CoreGraphics, `CAMetalLayer` |
| `Windows` | host-selected `x86_64-pc-windows-msvc` or `aarch64-pc-windows-msvc` | Win32/GDI, Direct3D 12/11 |
| `Linux` | host-selected `x86_64-unknown-linux-gnu` or `aarch64-unknown-linux-gnu` | runtime `dlopen` of Wayland and X11, Vulkan / OpenGL |
| `HarmonyOs` | `aarch64-unknown-linux-ohos` | ArkUI `XComponent` / `OHNativeWindow` / NAPI, EGL / Vulkan |
| `Wearable` | vendor-specific: Android, watchOS, OHOS, musl, or wasm | compact native/watch backends |
| `MiniApp` | usually `wasm32-unknown-unknown`; Harmony Atomic uses OHOS | super-app mini-program runtime |
| `QuickApp` | `wasm32-unknown-unknown` | QuickApp Alliance / Huawei runtime |
| `Terminal` / `TerminalCli` | host target | PTY ANSI/VT grid or non-interactive UTF-8 pipe output |
| `Headless` | any | deterministic offscreen surface for parity tests and benchmarks |

Source modules under `core/src/platform/` include `harmony`, `miniapp`,
`quickapp`, `terminal`, `viewport`, and `wearable`, plus OS-gated `android`,
`ios`, `linux`, `macos`, `web`, and `windows`. See [Platform API](api-platform.md).

`DeviceFormFactor` (`Desktop`, `Tablet`, `Phone`, `Foldable`, `Watch`, `Tv`,
`Automotive`, `MiniProgram`, `Browser`, `Terminal`, `Headless`) drives adaptive
layout; on iPadOS the UIKit idiom is detected through
`UIDevice.userInterfaceIdiom`.

## Window handles

`App::raw_window_handle()` returns euv's zero-dependency `RawWindowHandle` —
`AppKit { ns_window, ns_view, metal_layer }`, `UiKit { ui_window, ui_view,
metal_layer, is_ipad }`, `Win32 { hwnd, hinstance }`, `Xlib { window, display }`,
`Wayland { surface, display }`, `AndroidNdk { native_window }`,
`HarmonyXComponent { native_window, xcomponent }`,
`WearableSurface { native_handle, vendor_tag }`, `WebCanvas { canvas_id }`,
`MiniAppCanvas { canvas_id, vendor_tag }`, `TerminalPty { fd, is_tty }`, or
`Headless`. It exists so a caller can create its own GPU surface; it is not a
`raw-window-handle` crate dependency.

## `AppConfig` / `WindowConfig` / `WindowState`

```rust
use euv::{
    App, AppConfig, HeadlessPlatform, PlatformError, PlatformKind,
    RenderConfig, SafeAreaInsets, WindowConfig,
};

fn example() -> Result<(), PlatformError> {
    let mut window = WindowConfig::default();
    window
        .set_title("Hello euv".to_string())
        .set_size(1024, 720)
        .set_render(RenderConfig::default());
    let mut config = AppConfig::default();
    config.set_window(window).set_mode(AppMode::Headless);
    let _app = App::new(config)?; // deterministic offscreen

    let config = AppConfig::default();
    let _app = App::with_platform(
        config,
        Box::new(HeadlessPlatform::emulating(
            PlatformKind::Android,
            1.0,
            SafeAreaInsets::default(),
        )),
    )?; // emulate another platform
    Ok(())
}
```

`WindowConfig` carries `title`, `width`/`height`, `min_size`/`max_size`,
`position`, `resizable`, `decorations`, `transparent`, `always_on_top`,
`fullscreen: FullscreenMode`, `immersive`, `visible`, `render: RenderConfig`,
`orientation: OrientationLock`, `status_bar: StatusBarStyle`,
`preferred_theme: Option<ThemeMode>`, `icon`/`icon_path`. Setters generated by
`lombok-macros` return `&mut Self` for chaining.

`WindowState` exposes live logical/physical size, `scale_factor`, `safe_area`,
`display`, focus/minimized/maximized, fullscreen, and system theme through
generated getters. `SafeAreaInsets` and `DisplayInfo` are logical/physical
metadata, not layout containers.

`App` exposes live state through generated getters including
`get_window_state()`, `platform_kind()`, `platform_capabilities()`,
`get_running()`, `get_last_rendered_revision()`, `get_deep_link()`,
`get_scene()`, `get_renderer()`, `get_context()`, and `get_input_state()`.

## Imperative window commands

`App::queue_window_command(command)` defers OS work to the frame loop; never
mutate the OS window from inside a render closure.

`WindowCommand` variants: `SetTitle`, `SetSize`, `SetPosition`, `SetResizable`,
`SetDecorations`, `SetAlwaysOnTop`, `SetFullscreen`, `SetVisible`, `SetCursor`,
`SetIme`, `SetStatusBarStyle`, `RequestRedraw`, `SetRenderMode`, and `Close`.
Each carries the target `WindowId`; `SetIme` also carries visibility and rect,
and `SetRenderMode` carries `RenderMode`.

## Services and system integration

`core/src/system/` holds:

- `a11y`: `A11yTree`, `A11yNode`, `A11yProps`, `A11yRole`,
  `A11yLiveRegion`, and `A11yAction`.
- `capabilities`: `PlatformServiceHub`, native action/clipboard/theme/WebView
  bridges, Live Activities, haptics, biometrics, tray, notifications, and
  sharing.
- `permissions`: `PermissionManager`, `PermissionDescriptor`,
  `SystemPermission`, and `PermissionStatus`.
- `protocol`: `ProtocolRegistry`, `ProtocolRegistration`,
  `ProtocolManifestEntry`, and `DeepLinkEvent`.

`App::a11y_tree()` snapshots the semantic tree. Incoming deep links arrive on
the `deep_link` signal and can also be drained through `ProtocolRegistry`.
Handle permission denial, unavailable native services, and malformed links
explicitly.

## Safe areas and DPI

`euv-ui`'s `use_window()` hook returns
`(Signal<SafeAreaInsets>, Signal<ThemeMode>)` so a view can react without reading
the platform directly. Layout uses logical pixels; the renderer applies the
physical scale factor. `ViewportMetrics` and tiled-surface helpers preserve
exact logical/physical mappings for lossless scaling.

Web safe-area reads are sanitized against display mode, viewport/screen
geometry, and canvas top offset before becoming `SafeAreaInsets`; ordinary
browser-tab chrome must not create a blank top gap, while standalone/fullscreen
and real notch/cutout insets remain protected. Relevant source tests include
`core/tests/platform/`, `platform_bridge/`, `window_platform/`,
`hidpi_lossless/`, and `perf_platforms/`.
