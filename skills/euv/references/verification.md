# euv-ui verification and protocol gates

> Baseline: `euv` `313a8420fd492b6f8ded6ea708192f53ad5b3fd9` / `0.78.8` (CLI/gate commands, paths, UI stress coverage, CI perf baseline parity, and anomaly count synced to `0.78.8`; detailed route/test-suite audit originally captured at `f8131536bac6eff5b69c0d9d7957711681d58506` / `0.73.13`).
> Source of truth: `cli/src/args/enum.rs`, `cli/src/verify/`, `automation/src/verify_protocol/`, `benchmarks/observability/scripts/validate_verify_protocol.py`, and `benchmarks/observability/baselines/v1.json`.

## 1. CLI surface

Source-defined `euv verify` options:

```text
Usage: euv verify [OPTIONS]

      --suite <SUITE>       all | ui | interaction | perf | visual | 3d [default: all]
      --baseline <BASELINE> euv-verify-baseline/v1 JSON path
      --live-url <LIVE_URL> DevAutomationBridge HTTP base URL
      --json-out <JSON_OUT> write VerifyProtocolReportV1 JSON
      --compare <COMPARE> previous VerifyProtocolReportV1 JSON for observable metric diffs
      --viewports           sweep 7 canonical responsive viewports with zero-warning auditing
      --fail-fast           stop after the first failed suite
      --json                print raw JSON instead of the summary table
  -h, --help                 print help
```

The `euv` binary package version is `0.78.8` (at `313a8420fd492b6f8ded6ea708192f53ad5b3fd9`). The binary is named `euv` in package `euv-cli`; use `cargo run -p euv-cli --bin euv -- ...` when invoking through Cargo. At this baseline `euv inspect --help` describes layout anomalies without a fixed count; `UiAnomalyRule::ALL.len()` is the source-derived rule count (`UI_ANOMALY_RULE_COUNT`), currently 19 including `PaintedTextOverlap`, `scripts/test/test-ui-stress-coverage.py` enforces `180/180` UI widget stress coverage, and `benchmarks/observability/baselines/ci-perf-baseline.json` tracks both `macos-aarch64` and `linux-x86_64` parity (`35` benchmarks, `27` stress scenarios).

Suite selection:

| Filter | Required suites | Purpose |
|---|---|---|
| `all` | all four | UI, interaction, performance, visual, including 3D metrics |
| `ui` | `ui_consistency` | layout anomalies and 34-theme contrast |
| `interaction` | `interaction_logic` | hover, scroll, WebView Frame 0, portal drift, 3D simulation |
| `perf` | `perf_non_regression` | latency, TTFF, allocations, idle settle |
| `visual` | `visual_quality` | sharpness, contrast, 3D flicker, SSIM/PSNR |
| `3d` | `interaction_logic`, `visual_quality` | 3D boost/NPC/flicker metrics; other metrics may be unobservable |

## 2. Minimum commands

Run from the workspace root. For the mandatory pre-merge formatting gate, run both `euv fmt` and `crate fmt` twice before the check commands. CI and the pre-commit hook export `CARGO_INCREMENTAL=0`, and `dev`, `release`, `test`, `bench`, `cli-fast`, and `coverage` set `incremental = false`: keep `dev`/check builds fast and unoptimized (or use `cli-fast` for `euv-cli` runs) during iteration while keeping `release` fully optimized for release verification and baseline checks. CI sets `RUST_TEST_THREADS=1`, and `scripts/test/workspace_tests.py` keeps timing-sensitive phases serial before the remaining workspace tests.

```sh
python3 -B scripts/package_version.py
cargo run --profile cli-fast -p euv-cli --bin euv -- fmt --check
cargo check -p euv-ui -p euv-docs -p euv-showcase
cargo test -p euv-ui --lib
cargo test -p euv-docs
cargo test -p euv-showcase
python3 -B scripts/test/workspace_tests.py cli-fast
python3 -B scripts/test/ui_verify.py showcase --suite quick --json-out target/ui/quick.json --timeout 900
python3 -B scripts/test/hot_update_e2e.py --json-out dist/e2e/hot-update-e2e.json

cargo run -p euv-cli --bin euv -- verify --suite all \
  --baseline benchmarks/observability/baselines/v1.json \
  --json-out /tmp/euv-verify-all.json

python3 benchmarks/observability/scripts/validate_verify_protocol.py \
  --baseline benchmarks/observability/baselines/v1.json \
  /tmp/euv-verify-all.json

python3 benchmarks/observability/scripts/validate_verify_protocol.py --self-test
```

Focused UI suites remain valid:

```sh
cargo test -p euv-ui --lib theme::
cargo test -p euv-ui --lib components::
cargo test -p euv-ui --lib chrome_policy::
cargo test -p euv-ui --lib fullscreen_btn::
cargo test -p euv-ui --lib forms_kit::
cargo test -p euv-ui --lib layout_data_kit::
cargo test -p euv-ui --lib streaming_md::
cargo test -p euv-ui --lib scene_studio::
cargo test -p euv-ui --lib webview_sheet::
cargo test -p euv-ui --lib viewport3d::
```

`euv-ui` integration tests are included through `ui/src/lib.rs` (`#[path = "../tests/mod.rs"]`), so `--lib` is intentional. `euv-docs` and `euv-showcase` also expose their tests through library test targets.

### Focused regression commands

Use these filters to reproduce focused checks. Confirm a nonzero matching test count:

```sh
cargo test -p euv-ui --lib html_preview::
cargo test -p euv-ui --lib code_block_preview_toggle_supports_markdown_html_recursion_guard_and_hides_for_other_langs
cargo test -p euv-ui --lib markdown_and_streaming_md_mixed_cjk_english_symbols_and_emoji_never_overlap
cargo test -p euv-core --lib native_text_metrics_single_source_matches_rasterized_advances_for_mixed_cjk_latin_symbols
cargo test -p euv-core --lib layout_native_text_metrics_allocates_exact_non_overlapping_boxes_for_mixed_inline_runs
cargo test -p euv-core --lib text_size_cache_wrap_epsilon_boundary_never_poisons_narrower_wrap_height
cargo test -p euv-core --lib mixed_cjk_latin_symbols_hardware_and_software_renderers_zero_glyph_overlap_and_zero_fit_crush
cargo test -p euv-core --lib paint_pass_and_renderers_clip_text_overflow_clip_without_sibling_bleed
cargo test -p euv-core --lib software_and_hardware_renderers_tab_advance_parity_on_mixed_non_ascii_text
cargo test -p euv-automation --lib painted_text_overlap_detector_catches_mixed_cjk_overflow_and_respects_shields_and_layers
cargo test -p euv-core --lib tests::sync_lock::
cargo test -p euv-ui --lib responsive_grid
cargo test -p euv-ui --lib euv_input_right_click_context_menu_supports_select_all_copy_cut_and_paste
cargo test -p euv-ui --lib code_block_hides_collapse_button_by_default_and_uses_icon_when_enabled
cargo test -p euv-ui --lib code_block_custom_header_actions_retheme_and_invoke_callbacks
cargo test -p euv-ui --lib markdown_image_preserves_aspect_ratio_on_narrow_viewport_and_omits_caption_text
cargo test -p euv-core --lib secondary_right_click_dispatches_context_menu_without_triggering_click
cargo test -p euv-core --lib take_cut_selection_returns_removed_text_and_none_when_unfocused
cargo test -p euv-core --lib web_safe_area_css_parser_is_strictly_zero_when_absent_and_exact_when_present
cargo test -p euv-core --lib aspect_ratio_and_auto_height_centered_column_keep_children_visible_inside_bounds
cargo test -p euv-core --lib incremental_gpu_image_atlas_widens_to_4096_before_resetting_shelves
cargo test -p euv-docs --lib docs_relative_markdown_links_resolve_readme_sibling_parent_underscore_and_anchors
cargo test -p euv-docs --lib docs_toc_vertical_centering_and_clickable_topbar_and_article_breadcrumbs
cargo test -p euv-core --lib tests::resource::
cargo test -p euv-core --lib scale_rgba_bitmap_bilinear_resamples_emoji_strikes_and_handles_empty_bounds
cargo test -p euv-core --lib external_cluster_rasterizer_hook_and_input_state_preserve_verbatim_emoji
cargo test -p euv-ui --lib password_input_clears_placeholder_initial_value_and_toggles_plaintext_without_overlap
cargo test -p euv-ui --lib input_trailing_slot_renders_inline_without_text_overlap_or_wrap
cargo test -p euv-ui --lib round4_tooltip_portal_zero_reflow_hovercard_escape_and_live_theme_hover_styles
cargo test -p euv-ui --lib all_echarts_families_have_zero_top_text_or_icon_clipping_on_mobile_and_desktop
cargo test -p euv-docs --lib docs_search_ranks_exact_and_prefix_titles_above_route_summary_and_body
```

Use `python3 scripts/test/workspace_tests.py --dry-run` to inspect the split workspace commands. The `cli-fast` flavor runs the video-worker wake filter and performance benchmarks serially, then the remaining workspace tests while skipping that filter. Run `python3 scripts/test/ui_verify.py showcase --suite quick` for the showcase, or use `agent` / `both` with `--agent-root` pointing to the matching checkout. `--suite matrix` and `--suite full` expand coverage. Its `--json-out` uses `euv-ui-check/v1`, not the CLI verification schema. A passing headless UI sweep is not a live device, GPU or release-performance verdict.

## 3. Report schema and truthfulness

Top-level `VerifyProtocolReportV1` keys are exactly:

```text
schema_version = "euv-verify-protocol/v1"
commit_sha
platform
execution_mode = "headless_cpu" | "live_bridge"
suite_filter = "all" | "ui" | "interaction" | "perf" | "visual" | "3d"
timestamp_utc
elapsed_ms
verdict = "pass" | "fail"
suites
failures
```

Every metric is a tagged envelope:

```json
{"status":"measured","value":0}
{"status":"unobservable","reason":"OS process CPU sampler requires live_bridge mode"}
```

Acceptance rules across the probes, baseline evaluator, Rust validator, and Python validator:

- A `measured` object contains exactly `status` and `value`; an `unobservable` object contains exactly `status` and a non-empty `reason`, never `value`.
- Required suites cannot be `skipped`; all four suite objects must exist even when a filter skips some.
- A passing verdict cannot coexist with a failed suite or an error-severity failure.
- In `headless_cpu`, `idle_cpu_percent`, `gpu_validation_errors`, and `console_errors` must be `unobservable`; reporting measured zero is rejected.
- The Python validator additionally requires those live-only metrics to be measured in `live_bridge`.
- Latency and TTFF must be finite and strictly positive; fake zero timings are rejected.
- Failure records contain exactly `suite`, `rule_id`, `severity`, `expected`, `actual`, `route`, and `diagnostic_artifact` (nullable path).
- Screenshots/framebuffers are fail-only diagnostic artifacts, not the primary acceptance evidence. Native failure diagnostics are raw PPM files despite the internal `*_PNG` naming.

The Python validator has no wall-clock budget assertion. Do not turn an observed fast run into an undocumented `<15s` or `<8s` protocol gate.

## 4. Metric gates

### UI consistency

Zero required: `anomaly_error_count`, `overlap_count`, `clipping_overflow_count`, `blur_zorder_violation_count`, `single_fullscreen_button_violations`. The anomaly engine has 11 rules, including `PaintedTextOverlap`.

- `theme_pairs_checked >= 34` for `all` / `ui`.
- `min_wcag_contrast_ratio >= 4.5` (or the baseline tolerance when explicitly supplied).
- `anomaly_warning_count` is reported in normal mode. With `--viewports`, any warning is a failure under `UiAnomalyAuditConfig::strict()`.
- `--viewports` audits iOS 320×568 Dark, Android 360×780 Light, iOS 390×844 Dark, iOS 768×1024 Light, macOS 1024×768 Dark, macOS 1280×800 Light, and macOS 1440×900 Dark. The default fast matrix is macOS 1280×800 Light plus iOS 390×844 Dark.
- `--compare` accepts a previous protocol report and prints observable deltas in table mode only; it does not replace `--baseline` threshold enforcement.

### Interaction logic

Zero required: `hover_invariance_violations`, `route_pre_reveal_violations`, `smooth_scroll_continuity_violations`, `webview_frame0_native_dispatches`, `boost_3d_dropout_count`, `npc_3d_deadlock_count`.

- `scrollbar_grab_max_jump_px` must be within `[0.0, 0.001]`.
- `portal_pointer_move_max_rgb_drift` must be exactly `0.0`.

### Performance non-regression

- `frame_latency_p50_ms`, `frame_latency_p95_ms`, `frame_latency_p99_ms`, and `cold_ttff_ms` must be finite `> 0.0`.
- With a baseline, each timing metric must be `<= baseline * 1.05`.
- Quantiles must satisfy `p50 <= p95 <= p99`.
- `steady_state_alloc_count <= 0` with the checked-in tolerance.
- `idle_live_fps == 0.0`, `idle_present_fps == 0.0`, and `idle_redraw_count == 0`.
- Live `idle_cpu_percent` must be within `[0.0, 1.0]`; headless CPU leaves it unobservable.

### Visual quality

- `hidpi_sharpness_score >= 10.0` and no more than a 5% drop from baseline.
- `wcag_contrast_floor >= 4.5`.
- `temporal_3d_flicker_variance <= 1.5`.
- `reference_ssim` within `[0.99, 1.0]`.
- `reference_psnr_db >= 40.0`.
- Live `gpu_validation_errors == 0` and `console_errors == 0`; headless CPU leaves both unobservable.

## 5. Checked-in baseline

`benchmarks/observability/baselines/v1.json` is `euv-verify-baseline/v1`, recorded on `23ee6046a5587883b2db6706d18bf5c187fc2bbe` for `macos-aarch64`, profile `opt3-lto`. It is reference data, not the current source SHA.

| Metric | Baseline |
|---|---:|
| `frame_latency_p50_ms` | 0.116 |
| `frame_latency_p95_ms` | 0.2545 |
| `frame_latency_p99_ms` | 0.3025 |
| `cold_ttff_ms` | 0.6575 |
| `hidpi_sharpness_score` | 474.6251 |
| `wcag_contrast_floor` | 4.5041 |
| `temporal_3d_flicker_variance` | 0.26767 |
| `reference_ssim` | 1.0 |
| `reference_psnr_db` | 100.0 |

The CLI does not load this baseline implicitly. Pass `--baseline` explicitly to enforce performance and visual non-regression. A UI-only run without `--baseline` does not prove performance non-regression. `--compare previous.json` is a diagnostic cross-round diff, not a baseline gate.

## 6. Test coverage boundaries

| Evidence | Actual coverage |
|---|---|
| `ui/tests/theme` | 17 schemes, 34 scheme/mode combinations, 9 surface roles, 9 interaction roles, WCAG and hover invariance |
| `automation` headless protocol | deterministic synthetic scenes under `/verify/*`, `/feed`, and `/docs`; it does not traverse `SHOWCASE_ROUTES` |
| `showcase/tests/showcase/redesign` | `redesign_all_routes_mount_cleanly_with_zero_overflow_across_viewports`: 26 static routes plus injected `/promo-live` at 390×844, 1280×800, 1920×1080. `redesign_wcag_contrast_across_all_routes_light_and_dark`: 26 routes × 6 theme pairs at 1280×800 with a 3.0 contrast threshold. `all_26_pages_and_mixed_cjk_english_symbols_hidpi_2x_painted_text_zero_overlap`: 26 routes × 3 viewports × Light/Dark at 2x, plus mixed Markdown/HTML widgets, requiring zero `PaintedTextOverlap` findings |
| `showcase/tests/showcase/fullscreen_parity` | 8 fullscreen routes × Light/Dark × compact/desktop with Shadcn; game exit-button checks |
| `showcase/tests/showcase/platform` | 6 platform routes at 390×844 and 1920×1080 |
| `docs/tests/viewer_fixes` | real `/directory` navigation, project-scoped sidebar behavior, catalog SHA copy auto-reset, static HTML copy reset, relative README/index/Markdown link resolution, centered TOC rows, clickable top-bar/article breadcrumbs |

Do not describe these as a 34-theme × 26-route runtime sweep. Theme-wide token/protocol checks and all-route scene tests are separate gates.

## 7. Failure handling

1. Preserve the JSON report even when `euv verify` exits non-zero.
2. Run the Python validator against the same baseline and report path.
3. Fix the cited source rule or metric; never edit the baseline merely to make a regression pass.
4. If a metric is genuinely unavailable, record `unobservable` with the real reason and run the appropriate live/device probe. Do not replace it with zero.
5. Mark platform-specific behavior unverified when no device/live bridge is available.

## 8. AI-friendly replay and runtime verification

Use the existing `euv-automation` verification and replay surfaces rather than inventing new CLI flags or ad-hoc inspection APIs (see [api-automation.md](api-automation.md) and [protocol-schema.md](protocol-schema.md)):

- **Structured runtime inspection (`AiSchemaProtocol`)**: Query logical/paint trees, actionability, and compact semantic diffs via `AiSchemaProtocol` (`snapshot`, `snapshot_v2`, `compact_snapshot`, `handle` / `handle_json`) instead of relying on raw screenshots as primary evidence.
- **Deterministic E2E record/replay (`UiE2eRecorder` / `UiE2eReplayer` / `UiE2eResultV1`)**: Capture and replay deterministic user flows with `UiE2eRecorder` and `UiE2eReplayer`, asserting structured `UiE2eResultV1` outcomes (`euv.ui-e2e.result.v1`) across headless or declared adapters.
- **Protocol verify reports (`VerifyProtocolReportV1`)**: Run `euv verify --suite <SUITE> --baseline <BASELINE> --json-out <PATH>` and validate the resulting `VerifyProtocolReportV1` JSON with `benchmarks/observability/scripts/validate_verify_protocol.py`. Preserve truthful `measured` versus `unobservable` envelopes and treat screenshots/framebuffers as fail-only diagnostic artifacts.
- **Scoped iteration and stop conditions**: During parallel work, assign disjoint crate/file ownership, run read-only checks (`cargo check`, targeted `cargo test`, `euv verify`) in fast unoptimized `dev`/`cli-fast` builds, reserve `--release` for baseline/release gates, and stop immediately to report when blocked by missing live/device bridges or out-of-scope failures. Monitor exact-head CI asynchronously, continue the next independent iteration while checks run, and fold any failure evidence and repair into that iteration.
