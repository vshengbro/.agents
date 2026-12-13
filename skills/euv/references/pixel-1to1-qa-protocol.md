# Pixel, Layout, and Motion 1:1 QA Verification Protocol

Source baseline: `euv` `1ce61a7f3acca0758ce71e1adb3f21530db097a8` / `0.73.1`.

Deterministic verification loop ensuring every restored `euv` + `euv-ui` screen matches its source image, design mockup, video recording, or natural-language specification at 1:1 detail quality across desktop, mobile, Light/Dark modes, and high-refresh targets.

---

## 1. Mandatory Viewport, DPR & Polarity Matrix

Never validate only one desktop screenshot. Capture and verify across:

| Pass | Viewport (Logical) | DPR | Mode / Posture | Required Goal |
| :-- | :-- | :-- | :-- | :-- |
| **Reference Exact** | Exact reference `W x H` | Reference DPR (`1x`/`2x`/`3x`) | Reference `ThemeMode` | Strict 1:1 overlay & pixel/bounding-box parity against source image/mockup/keyframe |
| **Compact Small** | `360 x 780` | `2x` / `3x` | `Light` & `Dark` + SafeArea insets | Zero horizontal overflow, zero clipped text, zero mobile scrollbars |
| **Compact Phone** | `390 x 844` | `2x` / `3x` | `Light` & `Dark` + Notch/Bottom bar | Mobile drawer, floating `EuvBottomNav`, SafeArea & route-switch chrome reveal |
| **Tablet / Medium** | `768 x 1024` | `2x` | `Light` & `Dark` | Medium rail / 2-column adaptive grid parity |
| **Desktop / PC** | `1280 x 800` & `1440 x 900` | `2x` | `Light` & `Dark` | Persistent PC topbar (`>= 960px`), sidebar alignment, desktop scrollbars intact |
| **Fullscreen** | Full viewport + curved corners | Native DPR | Fullscreen portal active | `Z_INDEX_FULLSCREEN (1200)`, 0 outer padding/radius, safe-area HUD clearance |

---

## 2. Deterministic Same-Frame Capture & Automation Pipeline

### Headless Rust Driver (`euv-automation`)
Use `UiAutomator` and `AiSchemaProtocol` inside integration tests or a headless verification harness to guarantee the layout tree and RGBA framebuffer belong to the exact same rendered frame:

```rust
let mut driver: UiAutomator<'_> = UiAutomator::new(&mut app);
let _ = driver.resize(reference_w, reference_h)?;
let _ = driver.step_frames(2)?;

// 1. Same-frame synchronized layout + RGBA capture
let capture: AiSameFrameCapture = AiSchemaProtocol::capture_same_frame(
    driver.app_ref(),
    true,  // include layout tree
    true,  // include RGBA pixels
    None,
);
assert!(capture.get_synced());

// 2. Full 11-rule automated UI anomaly audit
let strict_config: UiAnomalyAuditConfig = UiAnomalyAuditConfig::strict();
driver.assert_no_ui_anomalies(&strict_config)?;

// 3. Layout snapshot anomaly assertion
let snapshot: AiRuntimeSnapshot = AiSchemaProtocol::snapshot(driver.app_ref(), true);
assert!(snapshot.get_anomalies().is_empty());
```

### Real Platform Visual Capture Commands
- **Headless Software Reference**: `cargo run -p euv-example -- --headless --software` (or your app binary's headless flag).
- **Web (WASM / WebGL2)**: Build via `euv build --target web --release --verify`, serve locally, capture exact viewport/DPR PNGs via headless Chrome CDP (`deviceScaleFactor` matched to reference), verify 0 console/WASM/GL errors, 0 `putImageData`, 0 steady-state idle rAF loops.
- **macOS Native (Metal)**: Launch built `.app` / binary at exact window size, capture window PNG, inspect HiDPI crispness.
- **iOS Simulator (Metal)**: `xcrun simctl io booted screenshot /tmp/euv-qa/ios.png`.
- **Android Emulator (GLES 3.0)**: `adb exec-out screencap -p > /tmp/euv-qa/android.png`.

Always inspect rendered screenshots directly with `read_file` — never rely solely on numeric assertions.

---

## 3. Automated 11-Rule `UiAnomalyAuditor` Gate

Every restored screen MUST pass all 11 `UiAnomalyRule` checks cleanly (`UiAnomalyReport::assert_clean()`):

1. **`EdgeFlushInset`**: No bordered child card/panel/table sits flush against or protrudes outside a bordered rounded parent card.
2. **`ClippedOrOverflowingContent`**: No visible text, control, or child clips unintentionally outside a non-`ScrollView` `Layout::Overflow(Overflow::Hidden)` ancestor.
3. **`SafeAreaCollision`**: No interactive control or text intersects `safe_area.top`, and scrollable bottoms clear `vp_h - safe_area.bottom`.
4. **`SiblingOverlap`**: No in-flow sibling controls, labels, or cards overlap unintentionally.
5. **`ContrastFloor`**: Every visible text run meets WCAG 2.1 contrast (`>= 4.5:1` body/labels, `>= 3.0:1` large/muted/UI elements) against its true alpha-composited ancestor background.
6. **`SiblingControlHeightParity`**: Interactive controls inside the same horizontal `Flex::Direction(FlexDirection::Row)` bar maintain uniform height.
7. **`ScrollTrapWithoutChaining`**: No inline `ScrollView` blocks scroll propagation (`stop_scroll_propagation == false`), and boundary wheel/touch scroll chains cleanly to parent scrollables.
8. **`ReactiveRenderCoherency`**: Clicking any interactive control updates rendered RGBA pixels on the next frame (`audit_click_repaints`).
9. **`DisplayListZOrder`**: No rendered text command is occluded by a later opaque fill primitive in the same layer and region.
10. **`DualScrollRegion`**: No bounded widget or subtree exposes two competing scroll regions on the same axis simultaneously.
11. **`PaintedTextOverlap`**: No two unshielded painted `TextRun` lines intersect in the same display-list layer; native and deterministic metric modes must both be audited where applicable.

---

## 4. Side-by-Side & Quantitative Pixel / Bounding-Box Diffing

When restoring from an **Image**, **Design Mockup**, or **Video Keyframe**:

1. **Generate a 3-Panel Inspection Sheet** (in `/tmp/euv-qa/`, never inside the repo):
   - Left: Reference image / mockup / keyframe (scaled to exact identical pixel dimensions).
   - Center: Rendered `euv` capture at exact identical viewport & DPR.
   - Right: Amplified per-pixel absolute difference heatmap (highlighting any offset > 2px, color drift, missing border, or font-weight mismatch).
2. **Inspect the 3-Panel Sheet Visually with `read_file`**, plus native 1:1 crops of dense regions (headers, icons, cards, charts, badges).
3. **Quantitative Targets**:
   - **Bounding-Box Alignment**: Major section bounds, card edges, control heights, and icon centers within `<= 1–2px` logical delta of the reference.
   - **Color Accuracy**: Brand fills, canvas backgrounds, text ink, and hairline borders match reference RGB/alpha cleanly (within rounding tolerance `<= 2/255` for bespoke brand tokens, or exact semantic role match for standard themes).
   - **Structural Similarity**: High global SSIM / low MAE on static layouts after accounting for platform system font rasterization differences; zero unexplained red hotspots in the diff heatmap.

---

## 5. Micro-Detail 1:1 Inspection Checklist

Verify every single item before signing off:

- [ ] **1px Hairlines & Single-Stroke Rounded Borders**: Outer rounded borders are crisp, continuous, and unclipped at all 4 corners (no double borders, no missing bottom/right border edges).
- [ ] **Typography Fidelity & Stretched Accent Bars**: Exact hierarchy across titles, subtitles, KPIs, body copy, captions, and monospace code (`muted_foreground` `#52525B` Light / `#B4B4BD` Dark, Eva Bold WCAG code tokens); proper `Text::LineHeight`, `Text::LetterSpacing`, `FontWeight`, baseline alignment, and wrap vs. `TextOverflow::Ellipsis` / `TextOverflow::Clip`. Left accent bars beside wrapping headings (`EuvHeader`, Markdown `H1`, `EuvDocToc`, Docs TOC) stretch cleanly across multi-line titles (`Flex::AlignItems(AlignItems::Stretch)` + `Flex::AlignSelf(AlignSelf::Stretch)` + `Height::Min`), and `EuvTimeline` dots stay inline with the first title line.
- [ ] **Zero Card / Row Text Overflow**: Wrapped `text` inside cards carries `Width::Size(Length::Percent(100.0))`; text inside flex rows carries `Flex::Grow(FlexFactor::Number(1.0))` + `Flex::Shrink(FlexFactor::Number(1.0))` + `Width::Min(Length::Number(0.0))` so long strings never push sibling icons/buttons off-screen; styled `row` / `bind_style` `column` nodes explicitly declare their `FlexDirection`.
- [ ] **Equal-Width Single-Line Controls**: `EuvActionRow`, `EuvTabs`, and `EuvSegmented` items maintain identical height and balanced widths (`Flex::Basis(Length::Number(0.0))` + `Flex::Grow(FlexFactor::Number(1.0))`); `EuvButton::fill(true)` preserves `min_height` inside columns; at most one `Primary` button per action group.
- [ ] **Strict Hover-Invariant Text & Geometry (All 34 Themes)**: Hovering or pressing ANY button, nav item, tab, segmented pill, toggle, dropdown option, pager card, or doc link produces visible contrast-safe background tint (`>= 4.5:1` WCAG 2.1 AA) with bit-exact foreground color (`hover.fg == idle.fg`, `pressed.fg == idle.fg`), zero text content/weight mutation, and bit-exact border/geometry invariance (`hover.border == idle.border`, `pressed.border == idle.border`, **0.0px** reflow; static HTML Docs CSS likewise background-only).
- [ ] **Scroll Chaining & Mobile Scrollbars**: Wheel/touch drags chain smoothly across nested scrollables with zero `Interact::StopScroll(Toggle::from(true))` on inline scrollables (`EuvCommand`, right sticky TOC); reverse direction scrolls immediately at boundaries; **zero scrollbars** render at mobile viewport sizes (`viewport_w < 900px` or `viewport_h < 540px`) while desktop retains scrollbars.
- [ ] **Route-Transition Chrome Reveal, Active Pill & Bi-Directional Sync**: Every route switch (click, back/forward, deep link, swipe — even mid-fling!) immediately reveals hidden top and bottom navigation bars, cancels leaked scroll inertia, preserves the exact active `EuvBottomNav` pill position using `cancel_node_transitions` (never `cancel_subtree_transitions` on router/shell ancestors), and keeps topbar controls synchronized bi-directionally with `/settings` and `/themes` live and across `PageRetention::Freeze`.
- [ ] **Rich Content & Chart Clearance**: `EuvEChart` titles, subtitles, legends, `MarkPoint` pins, `MarkLine` badges, and radial labels have zero top clipping; `EuvCodeBlock` preserves leading indentation (`TextOverflow::Clip`); `EuvMarkdownTable` and `EuvMermaid` scroll smoothly in 2D and open cleanly in edge-to-edge fullscreen.
- [ ] **SafeArea, Soft-Keyboard Clearance & Fullscreen**: Top bars, bottom docks, drawers, sheets, and fullscreen HUD controls clear hardware notches, Dynamic Island, status bars, home indicators, and rounded screen corners cleanly. `SafeAreaInsets.bottom` stays strictly free of `ime.bottom`; opening the soft keyboard hides the floating mobile bottom dock, lifts focused inputs `>= 16dp` above the keyboard top (`12dp` below top chrome), and re-clamps with zero trailing void on hide.
- [ ] **Clipped `BackdropBlur`, Frame-1 Completeness & HD Media / 3D**: `BackdropBlur` stays strictly clipped and layer-ordered behind `Z_INDEX_CHROME` / `Z_INDEX_DRAWER` (zero bleed onto navbar/sidebar); Frame 1 renders all glyphs completely with incremental atlas UV rescaling; offline HD brand icons (`1024px` master / `256px` UI Lanczos-3 cache) and vector `EuvIcon` glyphs stay razor-sharp at `2x`/`3x` DPR; hardware GPU `EuvViewport3D` (`Game` / `Studio`) updates cleanly across preset/tab switches via monotonic mesh revisions.
- [ ] **Zero-Stuck Overlays & Compact Single-Row `EuvWebViewSheet`**: Modals, drawers, sheets, `EuvWebViewSheet` (compact single-row header with address pill + vertically centered icon buttons, NO redundant `HTTPS`/`HTTP`/`WEB` protocol badge, passing 5/5 rapid open/close stability), popovers, hover cards, select/combobox/datepicker menus, dropdowns, and fullscreen portals register on `EuvOverlayStack` (LIFO Back/Escape), immediately apply `PointerEvents::None` on close, and call `tree.clear_subtree_hover(...)`.
- [ ] **Static `Idle` Pill & Background 0% Freeze**: Static pages settle the topbar FPS pill to `Idle` (`0.35s`) and park at `0.00 FPS / ~0% CPU` (`0` idle ticks); `SystemEvent::Background` suspends all continuous motion/media/3D loops (`App::is_background_frozen() == true`, `layout_nodes == 0`, `draw_commands == 0`, `pixels_shaded == 0`).

---

## 6. Motion & Keyframe Continuity Verification (Videos / Prototypes)

For every animated transition or gesture restored from a video/recording:

1. **Multi-Timestamp Capture**: Step deterministic frames via `UiAutomator::step_frames(n)` / `App::step_game_frame(dt)` and call `AiSchemaProtocol::capture_same_frame` at `t0`, `25%`, `50%`, `75%`, and `t1` (settled).
2. **Keyframe Strip Comparison**: Assemble side-by-side reference keyframes vs. rendered `euv` frames at matching timestamps and inspect via `read_file`.
3. **Invariant Assertions**:
   - `synced == true` on every captured frame.
   - Strictly monotonic bounding-box progression on drawers, sheets, chrome bars, and route slides (zero overshoot past target rest coordinates).
   - `capture.rgba_fnv1a_value()` changes across active motion frames and stabilizes identically once `has_active_animations == false`.
   - Interrupted / retargeted gestures (e.g., dragging halfway then releasing back, or pressing Escape mid-open) recover symmetrically with zero visual pop or stuck scrim.
4. **High-Hz Latency & Zero-Alloc Gate**: Verify smooth frame pacing and zero steady-state heap allocations against release budgets (**240Hz `<= 4.17ms`**, **360Hz `<= 2.78ms`**, **480Hz `<= 2.08ms`**) via `./scripts/bench/stress-bench.sh --runs 3` when introducing custom animations, canvases, or 3D scenes.

---

## 7. Iterative Fix-Until-1:1 Exit Loop

Repeat this loop until every defect bucket is empty:

1. **Capture** exact reference viewport/DPR + responsive Light/Dark matrix (+ video keyframes if animated).
2. **Audit** with `UiAnomalyAuditor` (`strict()`) and `AiSchemaProtocol::snapshot`.
3. **Diff** rendered captures side-by-side + heatmap against reference artifacts via `read_file`.
4. **Triage & Root-Cause Fix** in priority order:
   1. Layout geometry, alignment, proportions, spacing, overflow, SafeArea
   2. Typography size, weight, line-height, tracking, truncation/wrapping
   3. Colors, surfaces, gradients, 1px borders, radii, shadows, Light/Dark contrast
   4. Vector icons, brand marks, media framing, charts/rich content
   5. Interactive states (hover/pressed/focus/disabled/empty/error) and overlay dismissal
   6. Motion curves, durations, gesture coupling, scroll chaining, background freeze
5. **Re-Verify** from Step 1 — NEVER assume a CSS/style tweak fixed a pixel defect without inspecting the new rendered screenshot.

**Exit Criteria**: `0` `UiAnomalyAuditor` errors, `0` layout snapshot anomalies, `0` compile/clippy/test/fmt issues, clean Light & Dark rendering across `360px`..`1440px`, and visual side-by-side parity confirmed directly via `read_file`.
