# crate-cli public API and formatting contract

## Source baseline

- Workspace version: `11.4.0`.
- Authoritative checkout: `c63dd24c527ff2394c6b982c4d5858312a6ca046`.
- Binary name: `crate` (`crate-cli/Cargo.toml`).
- `crate-cli/src/lib.rs` publicly re-exports all public items from `bump`, `command`, `config`, `coverage`, `fmt`, `help`, `logger`, `manifest`, `publish`, `runner`, `sync`, and `version`. `cli`, `message`, and `tool` remain crate-private.
- `crate-cli/src/fmt/mod.rs` publicly re-exports all public items from its private `driver`, `json`, `markdown`, `text`, `toml`, `web`, and `yaml` submodules. Formatter option builders remain crate-private.

Public exports and signatures are unchanged in this release. The coverage evaluator now excludes root `target/` and `tests/` prefixes as well as those path segments. Raw-export destination precedence is `--input-json` (load directly without running coverage), then `--raw-json-out`, then passthrough `--output-path`; only the latter two are caller-owned files preserved after a successful run. The examples in this reference are source-checked but not compiled unless stated otherwise.

The public root inventory contains **11 structs, 6 enums, 4 constants, and 43 functions**. The inventory below includes the coverage and runner APIs.

## Public types and constants

| Kind | Public items |
| --- | --- |
| Structs | `Args`, `CoverageOptions`, `CoverageReport`, `FileCoverageStat`, `Logger`, `MetricCoverage`, `Package`, `PublishResult`, `SyncReport`, `UnifiedFmtReport`, `Version` |
| Enums | `BumpVersionType`, `CommandType`, `CoverageError`, `FileFormatKind`, `PublishError`, `SyncError` |
| Constants | `CARGO_TOML`, `DEFAULT_COVERAGE_BASE_REF` (`HEAD`), `DEFAULT_COVERAGE_TOOLCHAIN` (`nightly`), `DEFAULT_SHOW_MISSED_FILES` (`50`) |

Enum variants:

- `BumpVersionType`: `Patch`, `Minor`, `Major`, `Release`, `Alpha`, `Beta`, `Rc`.
- `CommandType`: `Fmt`, `Bump`, `Publish`, `Sync`, `Coverage`, `Help`, `Version`.
- `FileFormatKind`: `Rust`, `Markdown`, `Yaml`, `Json`, `JsonStringify`, `Jsonc`, `Toml`, `JavaScript`, `TypeScript`, `TypeScriptReact`, `Css`, `Scss`, `Less`, `Html`, `Vue`, `PlainText`, `PlainTextPreserveTabs`, `Unsupported`.
- `CoverageError`: `Io(io::Error)`, `MissingCoverageTool(String)`, `CargoCoverageFailed(String)`, `GitDiffFailed(String)`, `ReportParseFailed(String)`, `ThresholdNotMet(Box<CoverageReport>)`.
- `PublishError`: `ManifestParseError`, `CircularDependency`, `InvalidPublishOrder(String)`, `SyncFailed(SyncError)`, `IoError(io::Error)`.
- `SyncError`: `ManifestParseError`, `ManifestSerializeError`, `WorkspaceVersionMissing(String)`, `WorkspaceMembersMissing(String)`, `MemberManifestMissing(String)`, `MemberNameMissing(String)`, `IoError(io::Error)`.

Struct fields are private; use the generated public methods:

| Type | Public methods / constructors |
| --- | --- |
| `Args` | `get_command`, `get_check`, `get_manifest_path`, `try_get_manifest_path`, `get_bump_type`, `try_get_bump_type`, `get_max_retries`, `get_coverage`, `new(command, check, manifest_path, bump_type, max_retries)`; `coverage` is default-initialized |
| `CoverageOptions` | `Default` plus `get_<field>`, `get_mut_<field>`, and `set_<field>` for every field below; optional fields also expose `try_get_<field>` |
| `CoverageReport` | `get_full_lines`, `get_full_branches`, `get_full_regions`, `get_full_functions`, `get_full_instantiations`, `get_inc_lines`, `get_inc_branches`, `get_inc_regions`, `get_inc_functions`, `get_failed_gates`, `get_passed`, `get_files` |
| `FileCoverageStat` | `get_path`, `get_lines_covered`, `get_lines_total`, `get_branches_covered`, `get_branches_total`, `get_regions_covered`, `get_regions_total`, `get_functions_covered`, `get_functions_total`, `get_missed_lines`, `get_missed_branches` |
| `Logger` | `new`, `init(log::LevelFilter)` |
| `MetricCoverage` | `get_covered`, `get_total`, `get_percent`, `new(covered, total, percent)` |
| `Package` | `get_name`, `get_version`, `get_path`, `get_local_dependencies`, `get_publish`, `new(name, version, path, local_dependencies, publish)` |
| `PublishResult` | `get_package_name`, `get_success`, `get_error`, `try_get_error`, `get_retries`, `new(package_name, success, error, retries)` |
| `SyncReport` | `get_workspace_version`, `get_renamed_entries`, `get_versioned_entries`, `get_file_changed`, `new(workspace_version, renamed_entries, versioned_entries, file_changed)` |
| `UnifiedFmtReport` | `get_files_scanned`, `get_files_formatted`, `get_check_mode`, `get_changed_files`, `new(files_scanned, files_formatted, check_mode, changed_files)`, `Default` |
| `Version` | `get_major`, `get_minor`, `get_patch`, `get_prerelease`, `try_get_prerelease`, `new(major, minor, patch, prerelease)` |

`CoverageOptions` fields: `manifest_path`, `line_threshold`, `branch_threshold`, `region_threshold`, `function_threshold`, `instantiation_threshold`, `inc_line_threshold`, `inc_branch_threshold`, `inc_region_threshold`, `inc_function_threshold`, `base_ref`, `toolchain`, `target_dir`, `packages`, `excludes`, `all_features`, `keep_profraw`, `branch`, `show_missed`, `json_out`, `raw_json_out`, `input_json`, `cargo_args`, `test_args`, `cargo_bin`, and `git_bin`. Defaults leave every threshold as `None`, enable `all_features`, and use `cargo`/`git`.

For optional fields, `get_<field>` returns an owned/default value and can panic when unset; use `try_get_<field>` when absence is valid.

## Root function inventory

### CLI parsing and dispatch

| Signature | Behavior |
| --- | --- |
| `parse_args() -> Args` | Parses `std::env::args()`. |
| `parse_args_from<I, S>(iter: I) -> Args where I: IntoIterator<Item = S>, S: Into<String>` | Parses an explicit iterator including `argv[0]`. |
| `execute_cli(args: &Args) -> i32` (async) | Dispatches a command and returns `0` or `1`. |
| `print_help()` | Logs the complete command/option help. |
| `print_version()` | Logs `crate <CARGO_PKG_VERSION>`. |

### Lifecycle and publishing

| Signature | Behavior |
| --- | --- |
| `execute_bump(manifest_path: &str, bump_type: &BumpVersionType) -> Result<String, Box<dyn Error>>` (async) | Bumps a single crate, shared workspace version, or all independent virtual-workspace members; preserves unrelated TOML formatting. |
| `execute_sync(manifest_path: &str) -> Result<SyncReport, SyncError>` (async) | Aligns existing local `[workspace.dependencies]` aliases and versions with member package names/versions; no-op runs do not write. |
| `resolve_publish_order(manifest_path: &str) -> Result<Vec<Package>, PublishError>` (async) | Resolves member order, positions a root package when required, and rejects invalid local dependency order. |
| `execute_publish(manifest_path: &str, max_retries: u32) -> Result<Vec<PublishResult>, PublishError>` (async) | Runs `sync`, publishes in resolved order, skips `publish = false`, and reports per-package results. |
| `is_already_published(stderr: &str) -> bool` | Recognizes registry messages treated as idempotent success. |
| `is_rate_limited(stderr: &str) -> bool` | Recognizes registry rate-limit responses. |
| `parse_rate_limit_wait_secs(stderr: &str) -> Option<u64>` | Extracts a clamped retry delay from registry output. |

### Formatting entry points

| Signature | Behavior |
| --- | --- |
| `detect_format_kind(path: &Path) -> FileFormatKind` | Classifies a filename/extension. |
| `format_text_by_path(path: &Path, input: &str) -> String` | Pure in-memory dispatch; no filesystem writes. |
| `format_workspace_text_files(root: &Path, check: bool) -> Result<UnifiedFmtReport, io::Error>` | Scans/formats active non-Rust text files; check mode errors when any file differs. |
| `execute_unified_fmt(root: &Path, check: bool) -> Result<UnifiedFmtReport, io::Error>` (async) | Shared pipeline: text files, derive sorting in write mode, then `cargo fmt`; never runs Clippy fix. |
| `execute_fmt(args: &Args) -> Result<(), io::Error>` (async) | CLI pipeline: text files, derive sorting in write mode, `cargo fmt`, then `cargo clippy --fix` in write mode. |
| `format_path(path: &Path) -> Result<(), io::Error>` (async) | Formats one supported text file/directory; Rust or directory paths also invoke `cargo fmt -- <path>`. The child exit status is ignored. |

Pipeline details:

- `execute_unified_fmt` accepts a workspace directory or a manifest file. It runs the Rust stages only when the selected manifest exists.
- `execute_fmt` resolves the workspace root from `--manifest-path` (default `Cargo.toml`). It invokes `cargo fmt` only after text scanning and, in write mode, derive sorting succeed; either earlier stage can return early with an error.
- Write-mode Clippy command: `cargo clippy --fix --workspace --all-targets --allow-dirty`, plus `--manifest-path` when supplied.
- `UnifiedFmtReport` counters cover only the text pass, not derive sorting, `cargo fmt`, or Clippy. In check mode, `files_formatted` means files needing changes.

### Direct text formatters

All direct formatters are synchronous and operate on `&str`:

| Signature | Behavior |
| --- | --- |
| `format_markdown(input: &str) -> String` | Markdown/MDX formatting with embedded-language handling. |
| `format_yaml(input: &str) -> String` | YAML formatting; invalid input falls back unchanged. |
| `format_json(input: &str) -> Result<String, io::Error>` | JSON parser with `objectWrap: preserve`; invalid input returns `Err`. |
| `format_json_stringify(input: &str) -> Result<String, io::Error>` | JSON stringify parser for package manifests; invalid input returns `Err`. |
| `format_jsonc(input: &str) -> String` | JSONC formatting; invalid input falls back unchanged. |
| `format_toml(input: &str) -> String` | Taplo-aligned TOML; invalid input falls back unchanged. |
| `format_javascript(input: &str) -> String` | JavaScript formatting. |
| `format_typescript(input: &str) -> String` | TypeScript formatting. |
| `format_tsx(input: &str) -> String` | TSX formatting. |
| `format_css(input: &str) -> String` | CSS formatting. |
| `format_scss(input: &str) -> String` | SCSS formatting. |
| `format_less(input: &str) -> String` | Less formatting. |
| `format_html(input: &str) -> String` | HTML formatting. |
| `format_vue(input: &str) -> String` | Vue SFC formatting. |
| `format_plain_text(input: &str, preserve_tabs: bool) -> String` | Normalizes line endings/trailing whitespace; non-blank output ends with one newline, while empty or whitespace-only input returns `""`. Public helper but not used by the dispatcher for classified plain text. |
| `normalize_line_endings(input: &str) -> String` | Converts CRLF/lone CR to LF. |
| `char_display_width(ch: char) -> usize` | Returns terminal/Prettier display width. |
| `str_display_width(text: &str) -> usize` | Sums display width, including CJK/emoji width. |

### Coverage

| Signature | Behavior |
| --- | --- |
| `check_metric_threshold(covered: usize, total: usize, threshold_pct: f64) -> (f64, bool)` | Computes percentage; empty totals are 100%; thresholds >= 100 require exact equality. |
| `check_optional_threshold(covered: usize, total: usize, threshold_pct: Option<f64>) -> (f64, bool)` | Same, with `None` always passing. |
| `parse_unified_diff_lines(repo_root: &Path, diff_text: &str) -> HashMap<PathBuf, HashSet<usize>>` | Parses unified-zero diff output into changed 1-based lines. |
| `should_apply_dev_profile_overrides(options: &CoverageOptions) -> bool` | Detects whether unoptimized dev-profile overrides should be applied. |
| `evaluate_llvm_cov_export(repo_root: &Path, raw_json: &str, changed_lines: &HashMap<PathBuf, HashSet<usize>>, options: &CoverageOptions) -> Result<CoverageReport, CoverageError>` | Evaluates an existing LLVM export and optional gates. |
| `build_cargo_llvm_cov_args(manifest_path: &Path, repo_root: &Path, raw_json_path: &Path, options: &CoverageOptions) -> Vec<String>` | Builds the `cargo llvm-cov` argument vector, including toolchain/branch/target/package/passthrough handling. |
| `execute_coverage(options: &CoverageOptions) -> Result<CoverageReport, CoverageError>` (async) | Runs `cargo llvm-cov` or loads `input_json`, then evaluates the report. `input_json` bypasses coverage execution; `raw_json_out` overrides passthrough `--output-path`. |

## Commands and flags

| Command | Accepted options |
| --- | --- |
| `fmt` | `--check`, `--manifest-path <PATH>` |
| `bump` | `--patch`, `--minor`, `--major`, `--alpha`, `--beta`, `--rc`, `--release`, `--manifest-path <PATH>` |
| `publish` | `--manifest-path <PATH>`, `--max-retries <N>` (default `8`) |
| `sync` | `--manifest-path <PATH>` |
| `coverage` / `cov` | `--manifest-path <PATH>`; full/incremental `--line-threshold`, `--branch-threshold`, `--region-threshold`, `--function-threshold`, `--instantiation-threshold`, `--inc-line-threshold`, `--inc-branch-threshold`, `--inc-region-threshold`, `--inc-function-threshold`; `--branch`, `--base-ref <REF>`, `--toolchain <NAME>`, `--target-dir <DIR>`, repeatable `-p`/`--package`, repeatable `--exclude`, `--no-all-features`, `--keep-profraw`, `--show-missed [N]`, `--json-out <PATH>`, `--raw-json-out <PATH>`, `--input-json <PATH>`, repeatable `--cargo-arg <ARG>`, and `-- <TEST_ARGS>...` |
| help/version | `-h`/`--help`, `-v`/`--version` |

The parser recognizes bump flags only. Unknown positional arguments are ignored, so `crate bump minor` silently retains default patch behavior. Use `crate bump --minor`. `crate-cli/README.md` still shows the misleading positional form.

In coverage mode, unrecognized options (and their separate value tokens) are forwarded in `CoverageOptions::cargo_args` to `cargo llvm-cov`; tokens after `--` go to `test_args`. `--manifest-path` configures both `Args` and coverage options. For example, `crate coverage --manifest-path ws/Cargo.toml --features extra -- --nocapture` selects the manifest, forwards `--features extra`, and passes `--nocapture` to test binaries.

## Formatting matrix

| Format | Names/extensions | Dispatcher behavior |
| --- | --- | --- |
| Markdown | `.md`, `.markdown`, `.mdx` | Active |
| YAML | `.yml`, `.yaml`, `.prettierrc` | Active; `.prettierrc` uses path-aware YAML handling |
| JSON | `.json` | Active; invalid input preserved by dispatcher |
| JSON stringify | `package.json`, `package-lock.json`, `composer.json` | Active; invalid input preserved by dispatcher |
| JSONC | `.jsonc`, `.cjson` | Active; invalid input preserved |
| TOML | `.toml` | Active; invalid input preserved |
| JavaScript | `.js`, `.mjs`, `.cjs`, `.wxs` | Active |
| TypeScript | `.ts`, `.mts`, `.cts` | Active |
| TSX | `.tsx` | Active |
| CSS | `.css`, `.wxss` | Active |
| SCSS / Less | `.scss` / `.less` | Active |
| HTML | `.html`, `.htm` | Active |
| Vue | `.vue` | Active |
| Rust | `.rs` | Excluded from text pass; later derive/`cargo fmt` stages |
| Plain text | Scripts, `.txt`, config/dotenv names, `Makefile`, `.gitattributes`, etc. | Classified but left verbatim |
| Unsupported | Binary, lockfile, certificate, unknown extensions | Left untouched |

Recursive scanning skips symlinks and these directory names: `.git`, `.worktrees`, `.codegraph`, `.cache`, `target`, `node_modules`, `dist`, `tmp`, `results`, `results2`, `data`, `logs`, `uploads`, `debug`, and `pkg`. It reads `.prettierignore` only from the scan root, supports gitignore-style globs/negation, sorts discovered files, and uses a thread pool for four or more files.

Canonical options: Prettier-backed output uses two-space indentation, width 80, LF, single quotes, JavaScript semicolons, bracket spacing, trailing commas, and preserved Markdown/YAML prose wrapping. TOML uses Taplo 0.7.0-aligned four-space indentation, width 80, LF, no key/array reordering, and at most two consecutive blank lines.

## Downstream consumers

Both downstream CLIs import `UnifiedFmtReport`, `execute_unified_fmt`, and `format_workspace_text_files`:

- `euv/cli/src/lib.rs` and `euv/cli/src/fmt/fn.rs`.
- `hyperlane/cli/src/lib.rs` and `hyperlane/cli/src/fmt/fn.rs`.

Hyperlane calls `format_workspace_text_files` directly for a non-manifest single file and `execute_unified_fmt` for workspace/manifest targets, then applies its own attribute formatting and may run another `cargo fmt`. Do not remove or narrow these shared entry points during a ctares minor release.
