# Platforms, window and OS integration

Source: `core/src/platform/`, `core/src/window/`, `core/src/system/` at `cac868b59e1e540ffd4ca1eb53dd58764ef3571c` / `0.50.0`.
Verification: names/signatures checked against this source tree; runtime behavior requires target/device verification.


euv talks to the OS **directly** — no WebView, no browser shell, no Tauri. One
`euv-core` runtime compiles for all 13 production targets plus headless testing and swaps only the
`PlatformBackend` implementation.

## `PlatformKind` and the backends

| `PlatformKind` | triple | backend / API |
|---|---|---|
| `Web` | `wasm32-unknown-unknown` | DOM Canvas 2D / WebGPU / WebGL2 via `web-sys` |
| `Android` | `aarch64-linux-android` | NDK `ANativeWindow` + `AInput`, Vulkan / GLES |
| `Ios` | `aarch64-apple-ios` | `libobjc` + UIKit, Metal |
| `IpadOs` | `aarch64-apple-ios` | UIKit + Stage Manager / Apple Pencil, Metal |
| `MacOs` | `aarch64-apple-darwin`, `x86_64-apple-darwin` | `libobjc` + AppKit `NSWindow`, CoreGraphics, `CAMetalLayer` |
| `Windows` | `x86_64-pc-windows-msvc`, `aarch64-pc-windows-msvc` | Win32 `user32`/`gdi32`/`kernel32`, Direct3D 12/11 |
| `Linux` | `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu` | runtime `dlopen` of Wayland and X11, Vulkan / OpenGL |
| `HarmonyOs` | HarmonyOS/OpenHarmony triples | ArkUI `XComponent` / `OHNativeWindow` / NAPI, EGL / Vulkan |
| `Wearable` | Wear OS / watchOS / HarmonyOS Watch / Vela / ZeppOS targets | compact native watch backends |
| `MiniApp` | WeChat / Alipay / Douyin / Baidu / QQ / Kuaishou / HarmonyOS Atomic Service | super-app mini-program runtime |
| `QuickApp` | QuickApp Alliance / Huawei QuickApp | native-like quick-app runtime |
| `Terminal` | host | PTY character-cell grid with ANSI/VT output |
| `TerminalCli` | host | non-interactive UTF-8 static/pipe output with exit-code propagation |
| `Headless` | any | deterministic offscreen surface for parity tests and benchmarks |

`PlatformKind::all_targets()` returns seven targets. Use
`PlatformKind::all_supported_targets() -> [Self; 13]` for the production set;
`Headless` is excluded. Cargo targets, CLI target selectors and platform kinds
are different counts; see [CLI API](api-cli.md).

`DeviceFormFactor` (`Desktop`, `Tablet`, `Phone`, `Foldable`, `Watch`, `Tv`,
`Automotive`, `MiniProgram`, `Browser`, `Terminal`, `Headless`) drives
adaptive layout; on iPadOS the UIKit idiom is detected through
`UIDevice.userInterfaceIdiom`.

## Window handles

`App::raw_window_handle()` returns a `RawWindowHandle` — `AppKit { ns_window,
ns_view, metal_layer }`, `UiKit { ui_window, ui_view, metal_layer, is_ipad }`,
`Win32 { hwnd, hinstance }`, `Xlib { window, display }`, `Wayland { surface,
display }`, `AndroidNdk { native_window }`, `WebCanvas { canvas_id }` or
`HarmonyXComponent { native_window, xcomponent }`,
`WearableSurface { native_handle, vendor_tag }`,
`MiniAppCanvas { canvas_id, vendor_tag }`, `TerminalPty { fd, is_tty }`, or
`Headless`. It exists so a caller can create its own GPU surface; it is **not**
a raw-window-handle crate dependency.

## `AppConfig` / `WindowConfig` / `WindowState`

```rust
let mut window: WindowConfig = WindowConfig::default();
window
    .set_title("Hello euv".to_string())
    .set_size(1024, 720)
    .set_render(RenderConfig::default());
let mut config: AppConfig = AppConfig::default();
config.set_window(window);
let mut app: App = App::new(config)?;          // native host backend
let mut app: App = App::headless(config)?;     // deterministic offscreen
let mut app: App = App::with_platform(config, Box::new(HeadlessPlatform::emulating(
    PlatformKind::Android, 1.0, SafeAreaInsets::default(),
)))?;                                          // emulate another platform
```

`WindowConfig` carries `title`, `width`/`height`, `min_size`/`max_size`,
`position`, `resizable`, `decorations`, `transparent`, `always_on_top`,
`fullscreen: FullscreenMode`, `immersive`, `visible`, `render: RenderConfig`,
`orientation: OrientationLock`, `status_bar: StatusBarStyle`,
`preferred_theme: Option<ThemeMode>`, `icon`/`icon_path`. Setters are generated
by `lombok-macros` and return `&mut Self` for chaining.

`App` exposes live state through the same generated getters:
`get_window_state()`, `platform_kind()`, `platform_capabilities()`,
`get_running()`, `get_last_rendered_revision()`, `get_deep_link()`,
`get_scene()`, `get_renderer()`, `get_context()`, `get_input_state()`.

## Imperative window commands

`App::queue_window_command(WindowCommand)` defers OS work to the frame loop
(never mutate the OS window from inside a render closure):

`SetTitle`, `SetSize`, `SetPosition`, `SetResizable`, `SetDecorations`,
`SetAlwaysOnTop`, `SetFullscreen`, `SetVisible`, `SetCursor`, `SetIme`,
`SetStatusBarStyle`, `RequestRedraw`, `SetRenderMode`, `Close` — each takes the
target `WindowId`.

## Services and system integration

`core/src/system/` holds `a11y` (`A11yTree`, `A11yProps`, `A11yRole`),
`capabilities`, `permissions` and `protocol` (custom scheme / universal link
registration). `App::a11y_tree()` snapshots the semantic tree, and incoming
deep links arrive on the `deep_link` signal.

`PlatformServiceHub` covers the platform-native extras: Dynamic Island,
haptics, tray, protocol registration and permission prompts.

## Safe areas and DPI

`SafeAreaInsets` and `DisplayInfo` ride on `WindowState`; `euv-ui`'s
`use_window()` hook returns `(Signal<SafeAreaInsets>, Signal<ThemeMode>)` so a
view can pad itself without reading the platform directly. DPI scaling is
applied by the layout engine — pass **logical** pixels to `set_size`.
