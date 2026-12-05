# Media and system services

Source: `core/src/media/`, `core/src/system/` at `7259c7bc376ba91d97bfd89a1bf66a4ec5d6d663` / `0.57.0`.
Module headings are source paths; their public items are glob-re-exported at
the crate root. Names/signatures checked in source; codec/device behavior requires target verification.

## Public media API

The `media` source group glob-re-exports `gif`, `image`, `types`, and `video`.

### Image

`DecodedRgbaImage`, `DecodedHdrImage`, `DecodedImageFormat`,
`decode_png_rgba`, `encode_png_rgba`, `decode_jpeg_rgba`, `encode_jpeg_rgba`,
`decode_radiance_hdr`, `decode_openexr_hdr`, and
`decode_raster_image_rgba`. `DecodedRgbaImage::into_image_buffer` converts to
the scene image type; `DecodedHdrImage::to_tonemapped_rgba8` applies exposure.
`IMAGE_MAX_DIMENSION` is 16384 and `IMAGE_MAX_DECOMPRESSED_BYTES` is 256 MiB.

### GIF

`GifDecoder`, `GifStreamPlayer`, `GifEncoder`, `GifDecodeConfig`,
`GifDecodedFrame`, `GifDisposalMethod`, `GifVisibilityPolicy`, and
`GifPlaybackStatus`. Use `GifDecoder::parse` / `parse_with_config`,
`decode_all_animation`, `GifStreamPlayer::{step_ms,decode_frame}`, or
`GifEncoder::encode`.

### Video

`VideoPlaybackPipeline`, `Mp4Demuxer`, `Mp4ContainerBuilder`,
`SoftwareVideoDecoder`, `HardwareZeroCopyDecoder`, `VideoDecoderBackend`,
`VideoFramePool`, `PtsFrameQueue`, `AvSyncScheduler`, `VideoColorInfo`, and
`HardwareDecoderKind`. Use `VideoPlaybackPipeline::{from_mp4_bytes,from_mp4_with_backend,play,pause,seek_us,pump_decode_once,present_vsync}`.
Hardware decoder and zero-copy surface behavior are platform-dependent.

### Shared types

`MediaSource`, `MediaMetadata`, `MediaFrame`, `ImageAsset`, `GifAnimation`,
`LivePhotoAsset`, `VideoTrack`, `AudioTrack`, `PdfPage`, `PdfDocument`,
`HtmlBlock`, `HtmlDocument`, `SvgDocument`, and `MediaCodecRegistry` are public.

## System events

`SystemEvent`, `AppState`, `ScreenOrientation`, `MemoryPressure`,
`NetworkStatus`, `SystemEventSubscription`, `SystemEventNormalizer`, and
`DeviceMotionSample` are public. Subscribe with `on_system_event` or focused
helpers such as `on_appear`, `on_disappear`, `on_foreground`, `on_background`,
`on_focus_change`, `on_resize`, `on_safe_area_change`, `on_orientation_change`,
`on_theme_change`, `on_locale_change`, `on_keyboard_change`,
`on_memory_warning`, `on_low_power_change`, `on_network_change`,
`on_system_back`, `on_deep_link`, and `on_clipboard_change`.

Signal-style helpers include `use_app_state`, `use_system_theme`,
`use_network_status`, `use_keyboard_height`, `use_safe_area`, and
`use_device_motion`.

## Text editing and IME

`TextSelection`, `TextEditSnapshot`, `ImePreeditState`, `ImeUnderlineSpan`,
`TextEditHistory`, `TextEditKind`, and `ImeUnderlineStyle` are public.
`TextEditHistory::{from_text,insert_text,replace_selection,delete_backward,delete_forward,delete_word_backward,delete_word_forward,select_all,set_cursor,move_left,move_right,move_word_left,move_word_right,undo,redo,can_undo,can_redo,update_ime_preedit,commit_ime_preedit,cancel_ime_preedit,composed_display_text}`.
UTF-8 boundary helpers are `clamp_utf8_boundary`, `prev_char_boundary`,
`next_char_boundary`, `prev_word_boundary`, and `next_word_boundary`.
