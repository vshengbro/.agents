# crate-cli public API and formatting contract

## Source baseline and inventory

- Workspace version: `11.7.0`.
- Authoritative checkout: `126b0ad74910479d4e4ba2dd3a8f30784aed115f`.
- Binary name: `crate` (`crate-cli/Cargo.toml:14-16`).
- `crate-cli/src/lib.rs:7-28` publicly re-exports all public items from `bump`, `command`, `config`, `coverage`, `fmt`, `help`, `logger`, `manifest`, `publish`, `runner`, `sync`, and `version`. `cli`, `message`, and `tool` remain crate-private.
- `crate-cli/src/fmt/mod.rs:1-12` publicly re-exports all public items from its private `driver`, `json`, `markdown`, `text`, `toml`, `web`, and `yaml` submodules. Formatter option builders remain crate-private.
- The pinned public source inventory contains **11 public structs, 6 public enums, 4 public constants, and 43 public free functions**. Generated methods are additional public API and are specified below.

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

`CoverageError` implements `Display`, `Error`, and `From<io::Error>`.

## Generated accessor contract

No struct fields are public; fields are `pub(crate)` or private. Lombok-generated public methods follow these rules:

- Lombok getters default to `&FieldType`; `Copy` fields are returned by value only with an explicit by-value strategy such as `#[get(type(copy))]`.
- `get_mut_<field>(&mut self)` returns `&mut FieldType` where generated.
- `set_<field>(&mut self, value: FieldType) -> &mut Self` consumes the value.
- For `Option<T>` fields without `#[get(type(copy))]`, `get_<field>` clones and unwraps `T` and panics when `None`; `try_get_<field>` returns `&Option<T>`.
- For `Option<T>` fields with `#[get(type(copy))]`, both `get_<field>` and `try_get_<field>` return `Option<T>` by value and do not panic.

| Type | Public methods / constructors |
| --- | --- |
| `Args` | `get_command`, `get_check`, `get_manifest_path`, `try_get_manifest_path`, `get_bump_type`, `try_get_bump_type`, `get_max_retries`, `get_coverage`, `new(command, check, manifest_path, bump_type, max_retries)`; `coverage` is default-initialized |
| `CoverageOptions` | `Default` plus `get_<field>`, `get_mut_<field>`, and `set_<field>` for every field below; optional fields also expose `try_get_<field>` |
| `CoverageReport` | `get_full_lines`, `get_full_branches`, `get_full_regions`, `get_full_functions`, `get_full_instantiations`, `get_inc_lines`, `get_inc_branches`, `get_inc_regions`, `get_inc_functions`, `get_failed_gates`, `get_passed`, `get_files` |
| `FileCoverageStat` | `get_path`, `get_lines_covered`, `get_lines_total`, `get_branches_covered`, `get_branches_total`, `get_regions_covered`, `get_regions_total`, `get_functions_covered`, `get_functions_total`, `get_missed_lines`, `get_missed_branches` |
| `Logger` | `new()`, `init(log::LevelFilter)`; `init` returns `()` and ignores `log::set_logger` errors |
| `MetricCoverage` | `get_covered`, `get_total`, `get_percent`, `new(covered, total, percent)` |
| `Package` | `get_name`, `get_version`, `get_path`, `get_local_dependencies`, `get_publish`, `new(name, version, path, local_dependencies, publish)` |
| `PublishResult` | `get_package_name`, `get_success`, `get_error`, `try_get_error`, `get_retries`, `new(package_name, success, error, retries)` |
| `SyncReport` | `get_workspace_version`, `get_renamed_entries`, `get_versioned_entries`, `get_file_changed`, `new(workspace_version, renamed_entries, versioned_entries, file_changed)` |
| `UnifiedFmtReport` | `get_files_scanned`, `get_files_formatted`, `get_check_mode`, `get_changed_files`, `new(files_scanned, files_formatted, check_mode, changed_files)`, `Default` |
| `Version` | `get_major`, `get_minor`, `get_patch`, `get_prerelease`, `try_get_prerelease`, `new(major, minor, patch, prerelease)` |

`CoverageOptions` fields: `manifest_path`, `line_threshold`, `branch_threshold`, `region_threshold`, `function_threshold`, `instantiation_threshold`, `inc_line_threshold`, `inc_branch_threshold`, `inc_region_threshold`, `inc_function_threshold`, `base_ref`, `toolchain`, `target_dir`, `packages`, `excludes`, `all_features`, `keep_profraw`, `branch`, `show_missed`, `json_out`, `raw_json_out`, `input_json`, `cargo_args`, `test_args`, `cargo_bin`, and `git_bin`.

Defaults leave every threshold as `None`, set `manifest_path` to `Cargo.toml`, `base_ref` to `HEAD`, `all_features` to `true`, all other booleans to `false`, all vectors empty, and `cargo_bin`/`git_bin` to `cargo`/`git` (`crate-cli/src/coverage/impl.rs:4-39`).

## Compiled library usage

The exact example below was compiled and run with `cargo run -p crate-cli --example skill_api_probe --offline` in a disposable `git archive` of the pinned HEAD. It is not a source-tree doctest; the API inventory above is source-checked.

```rust
use std::path::Path;

use crate_cli::{
    check_optional_threshold, detect_format_kind, format_text_by_path, CommandType,
    FileFormatKind,
};

fn main() {
    let kind: FileFormatKind = detect_format_kind(Path::new("demo.json"));
    assert_eq!(kind, FileFormatKind::Json);
    let formatted: String = format_text_by_path(Path::new("demo.json"), "{\"answer\":42}");
    assert!(formatted.contains("answer"));
    let (percent, passed): (f64, bool) = check_optional_threshold(9, 10, Some(90.0));
    assert_eq!(percent, 90.0);
    assert!(passed);
    let _: CommandType = CommandType::Fmt;
}
```

For CLI embedding, call `parse_args_from` with an iterator that includes `argv[0]`, then await `execute_cli(&args)` inside a Tokio runtime. For framework formatting, await `execute_unified_fmt(root, check)`; unlike `execute_fmt`, it never runs Clippy fix.

## Root function inventory

### CLI parsing and dispatch

| Signature | Behavior |
| --- | --- |
| `parse_args() -> Args` | Parses `std::env::args()`. |
| `parse_args_from<I, S>(iter: I) -> Args where I: IntoIterator<Item = S>, S: Into<String>` | Parses an explicit iterator including `argv[0]`. |
| `execute_cli(args: &Args) -> i32` (async) | Dispatches a command and returns `0` or `1`; any failed per-package publish result also produces `1`. |
| `print_help()` | Logs the complete command/option help. |
| `print_version()` | Logs `crate <CARGO_PKG_VERSION>`. |

### Lifecycle and publishing

| Signature | Behavior |
| --- | --- |
| `execute_bump(manifest_path: &str, bump_type: &BumpVersionType) -> Result<String, Box<dyn Error>>` (async) | Shared-version workspaces bump only `[workspace.package].version`; run `sync` afterward. Heterogeneous virtual workspaces bump only members with literal string `[package].version` fields, skipping inherited-version members, and rewrite only existing `version` fields on local path dependencies whose targets were bumped; missing dependency version fields are not added. Single crates bump `[package].version`. Unrelated TOML formatting is preserved. |
| `execute_sync(manifest_path: &str) -> Result<SyncReport, SyncError>` (async) | Aligns existing local `[workspace.dependencies]` aliases and versions with member package names/versions; it does not add missing entries, and no-op runs do not write. Version precedence is `workspace.package.version`, then root `package.version`, then each member's literal `package.version`. Member paths must exist literally. |
| `resolve_publish_order(manifest_path: &str) -> Result<Vec<Package>, PublishError>` (async) | Uses literal member declaration order. `*` handling is limited to scanning the pattern's parent directory for immediate subdirectories containing `Cargo.toml`, sorted by path; it is not full glob expansion. It positions a root package when required and validates top-level local `[dependencies]`/`[build-dependencies]` plus versioned `[dev-dependencies]` only; `target.*` sections and path-only dev-dependencies are ignored. It does not topologically sort members or perform a separate cycle scan. |
| `execute_publish(manifest_path: &str, max_retries: u32) -> Result<Vec<PublishResult>, PublishError>` (async) | Runs `sync` before order resolution. Because `sync` treats member strings literally, glob members normally fail with `MemberManifestMissing`, so `execute_publish` currently requires literal member paths. It ignores the supplied filename and uses its parent directory's `Cargo.toml` for both `sync` and order resolution, then publishes in resolved order, skips `publish = false`, and returns per-package results. A failed package does not stop later packages; `execute_cli` aggregates any failure into exit code `1`. Each package uses `cargo publish --allow-dirty --no-verify`; prior gates are therefore mandatory. Already-published versions count as success. |
| `is_already_published(stderr: &str) -> bool` | Recognizes registry messages treated as idempotent success. |
| `is_rate_limited(stderr: &str) -> bool` | Recognizes registry rate-limit responses. |
| `parse_rate_limit_wait_secs(stderr: &str) -> Option<u64>` | Parses the registry deadline relative to current time, clamps it to 0..=5 hours, and adds 30 seconds of skew allowance. |

`execute_publish` retries non-rate-limit failures up to `max_retries` times after the initial attempt, with exponential backoff of `2_u64.saturating_pow(attempt)` seconds. Rate-limit waits are tracked separately, capped at 24 per package, and included in `PublishResult::retries`.

### Formatting entry points

| Signature | Behavior |
| --- | --- |
| `detect_format_kind(path: &Path) -> FileFormatKind` | Classifies a filename/extension. |
| `format_text_by_path(path: &Path, input: &str) -> String` | Pure in-memory dispatch; no filesystem writes. Invalid JSON is preserved by the dispatcher. |
| `format_workspace_text_files(root: &Path, check: bool) -> Result<UnifiedFmtReport, io::Error>` | Scans/formats active non-Rust text files. Check mode returns `Err` when any file differs, so no report is returned on that path. |
| `execute_unified_fmt(root: &Path, check: bool) -> Result<UnifiedFmtReport, io::Error>` (async) | Shared pipeline: text files, derive sorting in write mode, then `cargo fmt`; never runs Clippy fix. |
| `execute_fmt(args: &Args) -> Result<(), io::Error>` (async) | CLI pipeline: text files, derive sorting in write mode, `cargo fmt`, then `cargo clippy --fix` in write mode. |
| `format_path(path: &Path) -> Result<(), io::Error>` (async) | Formats one supported text file/directory; Rust or directory paths also invoke `cargo fmt -- <path>`. The child exit status is ignored. |

Pipeline details:

- `execute_unified_fmt` accepts a workspace directory or a manifest file. It runs the Rust stages only when the selected manifest exists.
- `execute_fmt` resolves the workspace root from `--manifest-path` (default `Cargo.toml`). A text-check failure returns before `cargo fmt --check`; in write mode, text scanning and derive sorting must succeed before `cargo fmt`, and a failed Rust stage prevents later stages.
- Write-mode Clippy command: `cargo clippy --fix --workspace --all-targets --allow-dirty`, plus `--manifest-path` when supplied. If `cargo-clippy` is missing, crate-cli attempts `rustup component add clippy`.
- `UnifiedFmtReport` counters cover only the text pass, not derive sorting, `cargo fmt`, or Clippy. In write mode, `files_formatted` counts changed files; in check mode it would count files needing changes, but a nonzero count is returned as `Err`.
- Derive sorting handles single-line `#[derive(...)]` attributes, sorts trait names by lowercase Unicode order, and scans the root `src/` plus literal member `src/` paths; it does not expand globbed member patterns.

### Direct text formatters

All direct formatters are synchronous and operate on `&str`:

| Signature | Behavior |
| --- | --- |
| `format_markdown(input: &str) -> String` | Markdown/MDX formatting with embedded-language handling. |
| `format_yaml(input: &str) -> String` | YAML formatting; invalid input falls back unchanged. |
| `format_json(input: &str) -> Result<String, io::Error>` | JSON parser with `objectWrap: preserve`; invalid input returns `InvalidData`. |
| `format_json_stringify(input: &str) -> Result<String, io::Error>` | JSON stringify parser for package manifests; invalid input returns `InvalidData`. |
| `format_jsonc(input: &str) -> String` | JSONC formatting; invalid input falls back unchanged. |
| `format_toml(input: &str) -> String` | Taplo-aligned TOML; invalid input falls back unchanged. |
| `format_javascript(input: &str) -> String` | JavaScript formatting; invalid input falls back unchanged. |
| `format_typescript(input: &str) -> String` | TypeScript formatting; invalid input falls back unchanged. |
| `format_tsx(input: &str) -> String` | TSX formatting; invalid input falls back unchanged. |
| `format_css(input: &str) -> String` | CSS formatting; invalid input falls back unchanged. |
| `format_scss(input: &str) -> String` | SCSS formatting; invalid input falls back unchanged. |
| `format_less(input: &str) -> String` | Less formatting; invalid input falls back unchanged. |
| `format_html(input: &str) -> String` | HTML formatting; invalid input falls back unchanged. |
| `format_vue(input: &str) -> String` | Vue SFC formatting; invalid input falls back unchanged. |
| `format_plain_text(input: &str, preserve_tabs: bool) -> String` | Normalizes line endings/trailing whitespace; non-blank output ends with one newline, while empty or whitespace-only input returns `""`. Public helper but not used by the dispatcher for classified plain text. |
| `normalize_line_endings(input: &str) -> String` | Converts CRLF/lone CR to LF. |
| `char_display_width(ch: char) -> usize` | Returns terminal/Prettier display width. |
| `str_display_width(text: &str) -> usize` | Sums display width, including CJK/emoji width. |

### Coverage

| Signature | Behavior |
| --- | --- |
| `check_metric_threshold(covered: usize, total: usize, threshold_pct: f64) -> (f64, bool)` | Empty totals are 100%; thresholds >= 100 require exact equality; lower thresholds allow a `1e-9` epsilon. |
| `check_optional_threshold(covered: usize, total: usize, threshold_pct: Option<f64>) -> (f64, bool)` | Same, with `None` always passing. |
| `parse_unified_diff_lines(repo_root: &Path, diff_text: &str) -> HashMap<PathBuf, HashSet<usize>>` | Parses unified-zero diff output into changed 1-based lines keyed by a canonical file path when canonicalization succeeds, otherwise by the joined candidate path. |
| `should_apply_dev_profile_overrides(options: &CoverageOptions) -> bool` | Returns false when cargo args explicitly select `--release` or `--profile`. |
| `evaluate_llvm_cov_export(repo_root: &Path, raw_json: &str, changed_lines: &HashMap<PathBuf, HashSet<usize>>, options: &CoverageOptions) -> Result<CoverageReport, CoverageError>` | Evaluates an existing LLVM export and optional gates. |
| `build_cargo_llvm_cov_args(manifest_path: &Path, repo_root: &Path, raw_json_path: &Path, options: &CoverageOptions) -> Vec<String>` | Builds the `cargo llvm-cov` argument vector, including toolchain/branch/target/package/passthrough handling. |
| `execute_coverage(options: &CoverageOptions) -> Result<CoverageReport, CoverageError>` (async) | Runs `cargo llvm-cov` or loads `input_json`, computes the Git diff, then evaluates the report. |

Coverage constraints:

- The intended threshold range is `0.0..=100.0`; CLI parsing and setters do not enforce it, so library callers should validate values.
- Coverage accounting canonicalizes each `file_path` when possible and falls back to the original path on failure, then requires the resulting path to be under `repo_root` and end in `.rs`. It excludes root `target/`, nested `/target/`, root `tests/`, nested `/tests/`, and paths ending in `/tests.rs`; a repository-root file named exactly `tests.rs` is not excluded by that suffix check. `--exclude` always filters source paths by repository-relative path prefix on a segment boundary, including an exact file path or its descendants; it is converted to Cargo `--exclude` package arguments only when no explicit package/workspace scope was supplied through coverage options or Cargo arguments.
- Duplicate file records and generic instantiations are folded by source coordinates. Full function coverage is deduplicated by function span; instantiation coverage counts raw function entries.
- Each branch region contributes two outcomes. Incremental lines/branches are selected by changed start line; incremental regions/functions are selected when their spans intersect changed lines.
- `json_out` is written before threshold failure is returned, so a structured report remains available for a failed gate.
- `input_json` bypasses Cargo execution but not manifest canonicalization, Git diffing, evaluation, or `json_out`.
- Raw export selection is `input_json`, else `raw_json_out`, else passthrough `--output-path`, else a temporary file removed after reading. An explicit passthrough `--output-path` remains in the Cargo argument vector; do not combine it with `raw_json_out`.
- `target_dir` is passed through `CARGO_TARGET_DIR` and `CARGO_LLVM_COV_TARGET_DIR`, not as a Cargo CLI argument.
- Unless cargo args select `--release` or `--profile`, execution disables incremental compilation and overrides dev/test optimization, LTO, debuginfo, stripping, and overflow checks for instrumentation.
- Git diff runs even without incremental gates; diff failures are fatal only when an incremental gate is configured.

## Commands and flags

| Command | Accepted options |
| --- | --- |
| `fmt` | `--check`, `--manifest-path <PATH>` |
| `bump` | `--patch`, `--minor`, `--major`, `--alpha`, `--beta`, `--rc`, `--release`, `--manifest-path <PATH>` |
| `publish` | `--manifest-path <PATH>` (its parent directory selects the sibling `Cargo.toml`; the supplied filename is ignored), `--max-retries <N>` (default `8`) |
| `sync` | `--manifest-path <PATH>` |
| `coverage` / `cov` | `--manifest-path <PATH>`; full/incremental `--line-threshold`, `--branch-threshold`, `--region-threshold`, `--function-threshold`, `--instantiation-threshold`, `--inc-line-threshold`, `--inc-branch-threshold`, `--inc-region-threshold`, `--inc-function-threshold`; `--branch`, `--base-ref <REF>`, `--toolchain <NAME>`, `--target-dir <DIR>`, repeatable `-p`/`--package`, repeatable `--exclude`, `--no-all-features`, `--keep-profraw`, `--show-missed [N]`, `--json-out <PATH>`, `--raw-json-out <PATH>`, `--input-json <PATH>`, repeatable `--cargo-arg <ARG>`, and `-- <TEST_ARGS>...` |
| help/version | `-h`/`--help`, `-v`/`--version` |

Parser constraints:

- The parser is permissive and returns `Args`, not a parsing error. Unknown positional arguments are ignored outside coverage mode.
- `crate bump minor` silently retains default patch behavior. Use `crate bump --minor`.
- In coverage mode, unrecognized tokens are forwarded in order through `CoverageOptions::cargo_args`; tokens after `--` go to `test_args`.
- `--manifest-path` configures both `Args` and coverage options.
- `--show-missed` without a numeric value uses 50. When omitted, missed files print only on gate failure, using the same default limit.
- `--branch` or either branch threshold implies branch collection and auto-selects nightly only when `toolchain` is `None`. An explicitly empty `Some("")` toolchain emits no `+toolchain` argument. Passthrough `cargo_args` containing `--branch` or `--branch=...` have the same branch-collection effect.
- `crate-cli/README.md` says arguments after `--` go directly to `cargo llvm-cov`; they are stored in `CoverageOptions::test_args` and placed after the separator for test binaries. The help text describes `--target-dir` as forwarded, while implementation passes it through environment variables. Help says `sync` aligns to `workspace.package.version`, but actual precedence is `workspace.package.version`, then root `package.version`, then each member's literal `package.version`; heterogeneous bump skips inherited-version members and rewrites only existing `version` fields on local path dependencies.

## Formatting matrix

| Format | Names/extensions | Dispatcher behavior |
| --- | --- | --- |
| Markdown | `.md`, `.markdown`, `.mdx` | Active |
| YAML | `.yml`, `.yaml`, `.prettierrc` | Active; `.prettierrc` uses path-aware YAML/JSON handling |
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

Canonical options use `tidy`, not external Prettier/Taplo binaries: two-space indentation, width 80, LF, single quotes for JavaScript/TypeScript strings, double quotes for TSX JSX attributes, JavaScript semicolons, bracket spacing, trailing commas, and preserved Markdown/YAML prose wrapping. TOML uses four-space indentation, width 80, LF, no key/array/inline-table reordering, and at most two consecutive blank lines.

Recursive scanning skips symlinks and these directory names: `.git`, `.worktrees`, `.codegraph`, `.cache`, `target`, `node_modules`, `dist`, `tmp`, `results`, `results2`, `data`, `logs`, `uploads`, `debug`, and `pkg`. It reads `.prettierignore` only from the scan root, applies ordered gitignore-style globs and file-level negation, sorts discovered files, and uses a thread pool once four files are present. Worker count is `min(available_parallelism, max(files / 10, 1), files)`, so actual fan-out starts at 20 files on a multi-core host. Ignored directories are pruned, so a later negated child cannot resurrect a file inside an ignored directory. Unreadable/non-UTF-8 files are skipped silently but remain in the scanned count.

## Downstream consumers

Both downstream CLIs import `UnifiedFmtReport`, `execute_unified_fmt`, and `format_workspace_text_files`:

- `euv/cli/src/lib.rs:69` and `euv/cli/src/fmt/fn.rs:152-159`.
- `hyperlane/cli/src/lib.rs:34` and `hyperlane/cli/src/fmt/fn.rs:13-53`.

Both call `format_workspace_text_files` directly for a non-manifest single file and `execute_unified_fmt` for workspace/manifest targets. Hyperlane then applies its own attribute formatting and may run another `cargo fmt`; euv applies its own macro formatting and cargo formatting. Do not remove or narrow these shared entry points, change their report semantics, or add Clippy fix to `execute_unified_fmt` during a ctares minor release.

## Source evidence

- Public re-exports: `crate-cli/src/lib.rs:7-28`, `crate-cli/src/fmt/mod.rs:1-12`.
- Parser and help: `crate-cli/src/config/fn.rs:80-362`, `crate-cli/src/help/fn.rs:2-97`.
- Formatting pipeline and scanning: `crate-cli/src/fmt/driver/fn.rs:279-395`, `431-509`, `521-773`, `775-1093`, `1133-1275`.
- Formatter options: `crate-cli/src/fmt/options/fn.rs:8-58`, `crate-cli/src/fmt/driver/const.rs:1-18,144-148`.
- Coverage accounting and execution: `crate-cli/src/coverage/fn.rs:17-164`, `369-773`, `890-1109`.
- Publishing: `crate-cli/src/publish/fn.rs:15-103`, `236-330`, `351-377`, `422-529`, `540-628`.
