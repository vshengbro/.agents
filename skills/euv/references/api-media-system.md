# Media and system services

Source baseline: `euv` `73d6b67714cd1b8228062b6bc36296fa080f40f0` / `0.79.0` (`HttpFetchClient` and boxed `NodeKind::Input(Box<InputNodeState>)` synced to `0.79.0`; media/system catalog originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).

`core/src/media/` publicly re-exports `gif`, `image`, `types`, and `video`;
`codec` is crate-private, while `player` contributes inherent methods to public
media types. `core/src/system/` publicly re-exports `a11y`, `capabilities`,
`event`, `permissions`, `protocol`, and `text_edit`. All are then root-re-exported
by `euv-core` and `euv`.

Names/signatures were checked against source. Codec, sensor, and device behavior
requires target verification. Rust snippets are illustrative and were not
compiled or executed during this documentation sync.

## Image

Public types/functions:

- `DecodedRgbaImage`, `DecodedHdrImage`, and `DecodedImageFormat`.
- `decode_png_rgba`, `encode_png_rgba`, `decode_jpeg_rgba`,
  `encode_jpeg_rgba`, `decode_radiance_hdr`, `decode_openexr_hdr`, and
  `decode_raster_image_rgba`.
- `DecodedRgbaImage::into_image_buffer` converts to the scene image type;
  `DecodedHdrImage::to_tonemapped_rgba8` applies exposure.
- Public compression helpers include `decode_base64`, `compute_crc32`,
  `compute_adler32`, `inflate_deflate_raw`, `inflate_zlib`, `inflate_gzip`,
  `f16_bits_to_f32`, and `f32_to_f16_bits`.
- Gamma-correct resizing helpers are `build_srgb_to_linear_lut() -> [f64; 256]`,
  `linear_f64_to_srgb_u8(linear: f64) -> u8`, and
  `resize_rgba_lanczos3(src_pixels: &[u8], src_w: u32, src_h: u32, dst_w: u32, dst_h: u32) -> Vec<u8>`.
  The resize uses separable two-pass linear-light premultiplied Lanczos-3 filtering.
- Constants: `PNG_SIGNATURE`, `OPENEXR_SIGNATURE`,
  `IMAGE_MAX_DIMENSION = 16_384`, and
  `IMAGE_MAX_DECOMPRESSED_BYTES = 256 MiB`.

Evidence: `core/src/media/image/fn.rs`.

Decoders return `Result<_, String>` and enforce dimension/decompression limits.
Encoders validate dimensions and exact RGBA buffer length; propagate errors.

```rust
use euv::decode_raster_image_rgba;

fn decode(bytes: &[u8]) {
    match decode_raster_image_rgba(bytes) {
        Ok(image) => { let _buffer = image.into_image_buffer(); }
        Err(message) => { eprintln!("image decode failed: {message}"); }
    }
}
```

## GIF

Types: `GifDecoder`, `GifStreamPlayer`, `GifEncoder`, `GifDecodeConfig`,
`GifDecodedFrame`, `GifFrameDescriptor`, `GifDirtyRect`,
`GifEncodeFrameInput`, `GifDisposalMethod`, `GifVisibilityPolicy`, and
`GifPlaybackStatus`.

- `GifDecoder::{parse,parse_with_config,decode_all_animation}`.
- `GifStreamPlayer::{from_bytes_with_config,from_decoder,set_visible,predecode_upcoming,step_ms,decode_frame}`.
- `GifEncoder::encode(logical_width, logical_height, global_palette,
  netscape_loop, frames)` returns GIF89a bytes; `Some(0)` means infinite
  looping.
- Defaults: `GIF_DEFAULT_MAX_CANVAS_BYTES = 64 MiB`,
  `GIF_DEFAULT_MAX_CACHE_BYTES = 16 MiB`,
  `GIF_DEFAULT_MAX_PREDECODE_FRAMES = 16`,
  `GIF_DEFAULT_MIN_DELAY_MS = 20`, and
  `GIF_DEFAULT_ZERO_DELAY_FALLBACK_MS = 100`.

`step_ms` returns `Result<Option<GifDecodedFrame>, String>`; `None` means no new
frame because playback is paused, invisible, or unchanged. `decode_frame`
returns an error for an out-of-range index.

## Video

Public types include:

- Pipeline/demux/build: `VideoPlaybackPipeline`, `Mp4Demuxer`,
  `Mp4ContainerBuilder`, `Mp4Sample`, `Mp4TrackInfo`, and
  `Mp4BuilderSample`.
- Decoding: `SoftwareVideoDecoder`, `HardwareZeroCopyDecoder`,
  `VideoDecoderBackend`, `VideoDecoderConfig`, `EncodedVideoPacket`,
  `DecodedVideoFrame`, `VideoGpuSurfaceHandle`, `HardwareDecoderKind`,
  `HardwareDecoderCapabilities`, and `HardwareDecoderProbe`.
- Queue/pool/sync: `VideoFramePool`, `PooledVideoFrame`,
  `VideoFramePoolStats`, `PtsFrameQueue`, `AvSyncScheduler`,
  `AvSyncClockSource`, `VideoPresentDecision`, and `VideoPresentOutcome`.
- Color/pixel metadata: `VideoColorInfo`, `ColorPrimaries`,
  `TransferCharacteristics`, `MatrixCoefficients`, `ColorRange`,
  `VideoPixelFormat`, and `VideoFrameBacking`.

`VideoPlaybackPipeline::{from_mp4_bytes,from_mp4_with_backend,demuxer,frame_pool,scheduler,scheduler_mut,current_frame,active_frame_ref,active_frame,active_caption,play,pause,seek_us,wait_until_queued,pump_decode_once,present_vsync,queued_frame_count,reached_eos,packets_decoded,seek_preroll_frames_discarded,last_error}`.

- `from_mp4_bytes` and `from_mp4_with_backend` return `Result<Self, String>`.
- `seek_us` returns a new generation identifier; stale queued generations are
  discarded.
- `pump_decode_once` returns whether a packet was decoded; inspect `last_error()`
  for asynchronous failures.
- `present_vsync(audio_master_pts_us, vsync_dt_us)` returns
  `VideoPresentOutcome`; do not assume every call presents a new frame.
- Queue/pool defaults are public as `VIDEO_DEFAULT_QUEUE_CAPACITY`,
  `VIDEO_DEFAULT_POOL_CAPACITY`, `VIDEO_DEFAULT_MAX_LATE_US`,
  `VIDEO_PRESENT_TOLERANCE_US`, and `VIDEO_MICROS_PER_SEC`.

`VideoDecoderBackend` is `Send` on native targets and single-threaded on
`wasm32`; its methods are `backend_kind`, `capabilities`, `configure`,
`decode_packet`, and `flush`. Hardware decoder and zero-copy surface behavior
are platform-dependent and must be probed, not inferred from the enum.

## Shared media types

- Enums: `MediaKind`, `MediaFit`, `PlaybackState`, `ImageFormat`,
  `AudioCodec`, `VideoCodec`, and `HtmlNodeKind`.
- Structs: `MediaSource`, `MediaMetadata`, `MediaFrame`, `ImageAsset`,
  `GifAnimation`, `LivePhotoAsset`, `VideoTrack`, `AudioTrack`, `PdfPage`,
  `PdfDocument`, `HtmlBlock`, `HtmlDocument`, `SvgDocument`, and
  `MediaCodecRegistry`.

## System events

Public types: `SystemEvent`, `AppState`, `ScreenOrientation`, `MemoryPressure`,
`NetworkStatus`, `SystemEventSubscription`, `SystemEventNormalizer`, and
`DeviceMotionSample`.

Subscribe with `on_system_event` or focused helpers: `on_appear`,
`on_disappear`, `on_foreground`, `on_background`, `on_inactive`, `on_terminate`,
`on_focus_change`, `on_resize`, `on_safe_area_change`, `on_orientation_change`,
`on_theme_change`, `on_locale_change`, `on_keyboard_change`,
`on_memory_warning`, `on_low_power_change`, `on_network_change`,
`on_system_back`, `on_deep_link`, `on_clipboard_change`, and
`on_device_motion`.

Signal-style helpers: `use_app_state`, `use_system_theme`,
`use_network_status`, `use_keyboard_height`, `use_safe_area`, and
`use_device_motion`. `latest_device_motion` reads the latest sample;
`request_web_motion_permission` performs the browser permission request on
`wasm32` and reports whether permission was requested/granted or sensors are
natively managed.

`SystemEventSubscription::unsubscribe` allows early disposal; otherwise the
subscription is scope-cleaned. `DeviceMotionSample` provides
`from_vectors`, `from_gravity`, `from_device_axes`, `sanitized`, and
`gravity_magnitude`; `STANDARD_GRAVITY_MPS2` is public.

## Accessibility, capabilities, permissions and protocol

- A11y: `A11yTree`, `A11yNode`, `A11yProps`, `A11yAnnouncement`, `A11yRole`,
  `A11yLiveRegion`, and `A11yAction`. `App::a11y_tree()` snapshots the semantic
  tree; `A11yTree::{from_scene,find,focused_node,format_summary}` supports
  inspection.
- Capabilities/services: `PlatformServiceHub`, `LiveActivityContent`,
  `LiveActivityHandle`, `SystemNotification`, `SystemTrayConfig`,
  `SharePayload`, `IslandPresentationMode`, `HapticStyle`, and
  `BiometricKind`. Helpers cover native actions, clipboard bridges, external
  URLs, WebView sheets, Live Activities, haptics, biometrics, tray,
  notifications, announcements, and sharing. Clipboard APIs are
  `write_system_clipboard`, `read_system_clipboard`, `cache_clipboard_text`,
  `request_system_clipboard`, and `ClipboardReadCallback`; Web reads are
  asynchronous with cache fallback, while native reads call back immediately.
- Permissions: `PermissionManager`, `PermissionDescriptor`,
  `SystemPermission`, and `PermissionStatus`; use `check`, `set_status`, and
  `request`, and handle denied/restricted states.
- Protocol/deep links: `ProtocolRegistry`, `ProtocolRegistration`,
  `ProtocolManifestEntry`, and `DeepLinkEvent`; helpers include
  `is_valid_scheme`, `platform_descriptor`, `parse`, `register`,
  `is_registered`, `push_raw_url`, and `drain_links`.
- Cross-platform HTTP fetch (`core/src/system/http_fetch/`): `HttpFetchClient`,
  `HttpFetchRequest`, and `HttpFetchResponse` (`HTTP_FETCH_DEFAULT_TIMEOUT_MS =
  15_000`, `HTTP_FETCH_MAX_BODY_BYTES = 4 MiB`). `is_supported_method` validates
  `GET`/`POST`/`PUT`/`PATCH`/`DELETE`/`HEAD`; `execute_sync` runs synchronously
  on native targets (returning an error on `wasm32`); `fetch_async(request,
  on_done)` runs on a native worker thread with UI-thread completion delivery or
  via browser `window.fetch` on `wasm32` (non-`guest-wasm`).

## Text editing and IME

Public types: `TextSelection`, `TextEditSnapshot`, `ImePreeditState`,
`ImeUnderlineSpan`, `TextEditHistory`, `TextEditKind`, and `ImeUnderlineStyle`.

`TextEditHistory::{with_limits,from_text,break_coalesce,insert_text,replace_selection,delete_backward,delete_forward,delete_word_backward,delete_word_forward,selected_text,select_all,set_cursor,move_left,move_right,move_word_left,move_word_right,undo,redo,can_undo,can_redo,update_ime_preedit,commit_ime_preedit,cancel_ime_preedit,composed_display_text}`.

UTF-8 boundary helpers are `clamp_utf8_boundary`, `prev_char_boundary`,
`next_char_boundary`, `is_word_char`, `prev_word_boundary`, and
`next_word_boundary`. Defaults: `DEFAULT_TEXT_HISTORY_LIMIT = 256` and
`DEFAULT_TEXT_COALESCE_WINDOW_MS = 750`. Preserve UTF-8 boundaries and handle
IME composition cancellation explicitly.

### `InputNodeState` editing

`InputNodeState` is the scene input payload stored in `NodeKind::Input(Box<InputNodeState>)`. Its public
editing methods include:

- `undo(&mut self) -> bool` and `redo(&mut self) -> bool`;
- `cut_selected(&mut self) -> Option<String>` removes the active selection and
  returns its UTF-8 text; disabled and password inputs return `None`;
- `select_word_at_char(&mut self, char_idx: usize)` and
  `select_line_at_char(&mut self, char_idx: usize)`;
- `backspace_to_line_start(&mut self)` and `delete_to_line_end(&mut self)`.

Undo/redo return `false` when disabled or when no snapshot is available. Selection
indices are Unicode scalar indices, and deletion preserves UTF-8 boundaries.
Evidence: `core/src/scene/kind/struct.rs`, `core/src/scene/kind/impl.rs`.

Relevant source tests: `core/tests/media/`, `system/`, `scene/`, and `app/`.

On non-WASM targets `VideoPlaybackPipeline::worker_wake_stats(&self) -> (u64, u64)` returns `(park_waits, epoch_wakes)`. Compare successive samples around idle and resume rather than interpreting them as frame counts.
