# `euv` Crash Prevention & Concurrency Safety Standards

Source baseline: `euv` `20c2fc9169a8c323ad95b8e59e37413ae94c8b3f` / `0.73.27`.

Mandatory cross-platform stability, lock standardization, and panic-prevention rules for `euv` framework crates and downstream `euv` applications (Desktop, Android, iOS, Web/WASM, HarmonyOS, TUI).

## 1. Lock Standardization (`tokio::sync::RwLock` Only)

1. **Unified Lock Primitive**: Always use `tokio::sync::RwLock` for shared cross-thread mutable state in production code (`src/`). Strictly forbid `std::sync::RwLock` and `std::sync::Mutex` in production `src/` to eliminate lock poisoning panics and mixed-primitive deadlocks.
2. **No Unconditional `block_in_place`**: When a synchronous API must acquire a `tokio::sync::RwLock`:
   - Fast-path with `try_read()` / `try_write()` first.
   - Check `tokio::runtime::Handle::try_current()`:
     - If `Ok(handle)` with `handle.runtime_flavor() == RuntimeFlavor::MultiThread`, `tokio::task::block_in_place(|| lock.blocking_read() / blocking_write())` is safe.
     - If `Ok(_)` with `RuntimeFlavor::CurrentThread`, **NEVER** call `block_in_place` (it panics with `"can call blocking only when running on the multi-threaded runtime"` and aborts mobile release builds). The shared helpers instead retry `try_read()` / `try_write()` with `std::thread::yield_now()` and a 50µs backoff, returning `None` after 1024 attempts. Handle that outcome explicitly rather than assuming acquisition always succeeds.
     - If `Err(_)` (plain OS thread outside Tokio), call `lock.blocking_read()` / `lock.blocking_write()`.
   - Prefer `euv::safe_rwlock_read`, `euv::safe_rwlock_write`, `euv::try_safe_rwlock_read`, and `euv::try_safe_rwlock_write` (re-exported from `euv_core`), which implement this exact fast-path and `RuntimeFlavor` check across native and `wasm32` targets.
3. **Short Critical Sections**: Never hold a lock guard across `.await`, network or disk I/O, child-process waits, or user/UI callbacks. Clone or snapshot the required value, drop the guard immediately, then perform side effects.

## 1.1 Exhaustive Concurrency & Async Branch Handling

1. **Zero Dropped or Wedged Branches**: Every concurrent or async operation (`select!`, `join!`, channel `send`/`recv`/`try_recv`, `Future`, timer, stream, background worker, or state transition) MUST explicitly handle ALL outcome branches — **Ok/data**, **Err**, **Timeout**, **Cancelled/Aborted**, **Channel Closed/Disconnected**, and **Channel Full/Backpressure** — transitioning the owning state machine to a valid terminal or retryable state so UI spinners, queues, locks, or tasks can NEVER hang indefinitely.
2. **Monotonic Generation Guards for Stale Async Completions**: Tag overlapping async requests (thread switches, search queries, camera flips, route transitions, model reloads, streaming turns) with a monotonic `u64` generation or request ID; verify the generation before committing results so out-of-order completions never overwrite newer state or trigger stale transitions.
3. **Guaranteed Cleanup on Every Exit Path**: Pair busy/running flags, active handles, temp files, audio/camera leases, and cancellation tokens with RAII drop guards or deterministic `finally`-style cleanup so early returns, errors, cancellations, or caught panics always restore clean idle state and wake the UI frame loop.
4. **Lock-Ordering & Contention Discipline**: Establish a strict acyclic lock acquisition order whenever multiple `tokio::sync::RwLock` instances are involved; never re-acquire a write lock while holding a read or write lock on the same `RwLock` (self-deadlock), and never silently swallow `try_send` / `send` failures without updating task status or surfacing a deterministic fallback.

## 2. Re-Entrant `RefCell` and Reactive Safety

1. **Drop Borrows Before Reactivity**: Never hold `RefCell::borrow()` or `RefCell::borrow_mut()` across `Signal::set`, `Signal::set_if_changed`, `Effect` flushes, `EventBus::emit`, or event/UI callbacks. Synchronous reactive listeners can re-enter state methods and trigger `BorrowMutError`.
2. **Non-Panicking Re-Entrant Paths**: Prefer `try_borrow()` / `try_borrow_mut()` in UI event handlers, browser/WASM callbacks, and animation/frame-pump hooks with deterministic fallback behavior rather than crashing the render loop.
3. **Acyclic `SceneHandle` Ownership**: Never capture strong `SceneHandle` or `Context` clones inside retained `SceneTree` node handlers (`on_scroll`, `on_click`, `on_pointer_*`, `on_key`, `on_context_menu`) or `on_cleanup` closures; downgrade via `SceneHandle::downgrade() -> WeakSceneHandle` (whose forwarding helpers no-op or return fallback values after drop) and rely on `App::drop` to dispose `mount_scope`, timers, callbacks, and all live or detached nodes outside any `RefCell` borrow.

## 3. Bounds, Numeric, and UTF-8 Safety

1. **Zero Production Panics**: Never use `.unwrap()`, `.expect()`, `panic!()`, `todo!()`, or `unreachable!()` in production `src/`. Propagate `Result` or handle `Option` explicitly.
2. **Panic-Free Numeric Clamping**: Rust's `f32::clamp(lo, hi)` panics when `lo > hi` or either bound is `NaN` — a frequent failure mode on tiny, zero-sized, split-screen, foldable, or keyboard-occluded viewports. Whenever bounds are dynamic, use `euv::safe_clamp_f32` / `euv::safe_clamp_f64` to normalize non-finite values and order `(min, max)` before clamping.
3. **UTF-8 Safe String Slicing**: Never byte-slice user, LLM, CJK, or emoji strings with `&s[..n]`. Truncate strictly on character boundaries via `euv::safe_utf8_prefix`, `.chars().take(n)`, `char_indices()`, or `floor_char_boundary`.
4. **Checked Collection Access**: Use `.get(idx)` / `.get_mut(idx)` for dynamic indices instead of unchecked `slice[idx]`.

## 4. Arena, Atlas, and Eviction Slot Integrity

1. **No Stale Pre-Eviction Indices**: Whenever an arena, layout SoA buffer, glyph atlas, or GPU image atlas performs LRU eviction, compaction, shelf reset, or `truncate`/`clear`, any slot index acquired before that change is invalid.
2. **Pin or Re-Resolve Across Multi-Step Work**: Pin arena/atlas slots across multi-glyph or pre-warming batches (such as ASCII digit pre-warming), or record `revision` before the batch and re-resolve the target slot whenever `revision` changes before indexing into storage. Validate cached glyph slots against live entry length; retained hardware image batches must include image-atlas revision and shelf-reset epoch.
3. **Capacity Parity Across Parallel SoA Vectors**: Never resize one parallel SoA/cache vector independently without ensuring every sibling vector indexed by the same slot covers `idx + 1`, and never index a `bfs_len`-sized buffer with an `arena_idx`.

## 5. FFI, Mobile Lifecycle, Audio Focus, and Thread Isolation

1. **FFI & Background Thread Boundaries**: Mobile release builds compile with `panic = "abort"`. Guard JNI (`Java_*`), Apple ObjC/C FFI entry points, and spawned background worker threads with panic/exception containment while preserving cold-path panic forensics emission (`[EUV_PANIC_FORENSICS_JSON]`) — never silently swallow diagnostics.
2. **Platform Bridge Exception Guards**: Wrap every Android Java/Kotlin bridge method (`try/catch (Throwable)`) and Apple ObjC/Swift bridge method (`@try/@catch`) around lifecycle, camera, screen capture, file picker, QR scanner, keyboard, and storage APIs.
3. **Android Foreground Services**: Always handle Android 12–15 `ForegroundServiceStartNotAllowedException` and `SecurityException` gracefully when starting/stopping background or `MediaProjection` services.
4. **Concurrent System Audio & Route Changes**:
   - **Android**: Manage `AudioManager` focus with `AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK` and an `OnAudioFocusChangeListener`; query real output devices via `AudioManager.getDevices(GET_DEVICES_OUTPUTS)` (Speaker, Earpiece, Wired/USB Headphones, Bluetooth A2DP/SCO/BLE) instead of assuming Speaker; guard `AudioRecord`/`AudioTrack`/`MediaPlayer` against concurrent music playback and route switches.
   - **iOS**: Configure `AVAudioSession` with `PlayAndRecord` plus `MixWithOthers`, `AllowBluetooth`, `AllowBluetoothA2DP`, and `DefaultToSpeaker`; handle `AVAudioSessionInterruptionNotification` and `AVAudioSessionRouteChangeNotification` safely; inspect `currentRoute.outputs` for accurate output route reporting.
   - **Desktop**: Probe system audio routes non-blockingly and isolate audio capture/playback subprocesses so concurrent OS media playback never crashes or terminates an active voice call.

## 6. Network, Streaming, and Cold-Start Recovery Resilience

1. **Unified Retry & Response Validation**: Apply exponential backoff with jitter and `Retry-After` handling to transient transport errors and HTTP `408`/`429`/`500`/`502`/`503`/`504` across all native HTTP clients and Web `fetch()` calls, polling cancellation frequently. Fast-fail deterministic `400`/`401`/`403`/`404`/`422` errors with structured error extraction.
2. **Stream & Download Integrity**: Buffer SSE streams safely across arbitrary UTF-8 multi-byte chunk boundaries, reject disguised HTML error pages on binary downloads, verify `Content-Length` and archive/model magic bytes, and retry dropped range chunks.
3. **Cold-Start Task & Terminal Recovery**: Atomically persist active in-flight task and terminal session checkpoints so cold restarts after OS termination cleanly mark interrupted tasks recoverable without wedged spinners or silent state loss.

## 7. Mandatory Crash-Prevention Verification Matrix

Every crash-hardening change or new runtime/UI feature MUST include automated unit tests verifying:

- `core/tests/sync_lock/fn.rs` covers current-thread and multi-thread acquisition, persistent-contention `None`, direct try-lock behavior, inverted/NaN clamps, and multibyte UTF-8 prefixes. Verify fallback handling as well as panic freedom.
- Async and concurrent branch tests cover timeout, cancellation, closed/disconnected channel, out-of-order stale generation completion, and error cleanup proving state machines never wedge or drop workflow transitions.
- Extreme, zero, and narrow mobile viewports (`0x0`, `1x1`, `120x200`, `320x480` with soft keyboard open) and `NaN`/inverted numeric bounds render with zero panics.
- Rapid re-entrant overlay, drawer, theme, and voice-call state toggles trigger zero `RefCell` `BorrowMutError` panics.
- Multi-byte CJK and emoji strings survive truncation and SSE chunk splitting without UTF-8 boundary panics.
- Atlas/cache eviction stress tests confirm slot lookups remain valid across budget-triggered compactions.
