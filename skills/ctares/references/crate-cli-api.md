# crate-cli API and formatting contract

## Source baseline

- Workspace version: `11.2.0`.
- Authoritative checkout: `746eca610659e8ecc759dcad5b531dacc01e7395`.
- Binary name: `crate` (`crate-cli/Cargo.toml:14-16`).

## Public exports

`crate-cli/src/lib.rs:21-24` re-exports the public `bump`, `command`, `config`, `fmt`, `help`, `logger`, `manifest`, `publish`, `sync`, and `version` modules. `cli`, `message`, and `tool` remain crate-private (`crate-cli/src/lib.rs:26`).

The formatting modules re-export their public functions through `crate-cli/src/fmt/mod.rs:1-12` and `crate-cli/src/fmt/driver/mod.rs:1-9`.

### Downstream-facing functions

| Function | Behavior | Evidence |
| --- | --- | --- |
| `format_text_by_path(&Path, &str) -> String` | Pure in-memory dispatch by filename/extension. Returns unchanged input for unsupported, plain-text, Rust, or invalid input where the formatter falls back. | `crate-cli/src/fmt/driver/fn.rs:187-225` |
| `format_workspace_text_files(&Path, bool) -> Result<UnifiedFmtReport, io::Error>` | Scans active non-Rust text files, honors `.prettierignore`, writes only when `check == false`, and returns an error in check mode when any file differs. | `crate-cli/src/fmt/driver/fn.rs:257-355` |
| `execute_unified_fmt(&Path, bool) -> Result<UnifiedFmtReport, io::Error>` | Async shared pipeline: text files, derive sorting in write mode, then `cargo fmt`. It does not run clippy fix. | `crate-cli/src/fmt/driver/fn.rs:358-390` |
| `execute_fmt(&Args) -> Result<(), io::Error>` | Async CLI pipeline: text files, derive sorting in write mode, `cargo fmt`, then `cargo clippy --fix` in write mode. | `crate-cli/src/fmt/driver/fn.rs:1278-1303` |
| `format_path(&Path) -> Result<(), io::Error>` | Formats a single active text file or directory, then invokes `cargo fmt` for Rust paths. Unsupported single files return without changes. | `crate-cli/src/fmt/driver/fn.rs:1315-1330` |

`UnifiedFmtReport` exposes `files_scanned`, `files_formatted`, `check_mode`, and `changed_files`; its counters cover the text pass, not the later Rust stages (`crate-cli/src/fmt/driver/struct.rs:3-25`).

Both downstream CLIs import `UnifiedFmtReport`, `execute_unified_fmt`, and `format_workspace_text_files`:

- `euv/cli/src/lib.rs:67-70` and `euv/cli/src/fmt/fn.rs:142-160`.
- `hyperlane/cli/src/lib.rs:33-35` and `hyperlane/cli/src/fmt/fn.rs:13-20`.

## Commands and flags

| Command | Accepted options | Evidence |
| --- | --- | --- |
| `fmt` | `--check`, `--manifest-path <PATH>` | `crate-cli/src/help/fn.rs:35-37` |
| `bump` | `--patch`, `--minor`, `--major`, `--alpha`, `--beta`, `--rc`, `--release`, `--manifest-path <PATH>` | `crate-cli/src/help/fn.rs:19-33` |
| `publish` | `--manifest-path <PATH>`, `--max-retries <N>` (default `8`) | `crate-cli/src/help/fn.rs:39-41`; `crate-cli/src/config/fn.rs:14` |
| `sync` | `--manifest-path <PATH>` | `crate-cli/src/help/fn.rs:43-44` |
| help/version | `-h`/`--help`, `-v`/`--version` | `crate-cli/src/help/fn.rs:16-17` |

The parser recognizes bump flags only. Unknown positional arguments are ignored (`crate-cli/src/config/fn.rs:18-75`), so `crate bump minor` silently retains the default patch behavior. Use `crate bump --minor`. The example in `crate-cli/README.md:42` is therefore misleading.

`main` logs command failures and exits with status `1`; publish also exits nonzero if any package result failed (`crate-cli/src/main.rs:10-84`).

## Formatting matrix

Active text formats are Markdown (`.md`, `.markdown`, `.mdx`), YAML (`.yml`, `.yaml`, `.prettierrc`), JSON/JSONC, TOML, JavaScript, TypeScript/TSX, CSS/SCSS/Less, HTML, and Vue (`crate-cli/src/fmt/driver/const.rs:26-70`; `crate-cli/src/fmt/driver/enum.rs:3-33`).

Important boundaries:

- Plain text and tab-preserving names such as `Makefile` are classified as no-op formats. Although `format_plain_text` exists, the dispatcher returns those inputs unchanged (`crate-cli/src/fmt/driver/fn.rs:205-208`; `crate-cli/src/fmt/text/fn.rs:44-105`).
- Rust is excluded from the text scan and handled by derive sorting plus `cargo fmt` (`crate-cli/src/fmt/driver/fn.rs:392-410`).
- Check mode skips derive sorting; it checks text files and runs `cargo fmt --check` (`crate-cli/src/fmt/driver/fn.rs:381-388`).
- Recursive scanning skips symlinks, build/dependency directories, and `.prettierignore` matches (`crate-cli/src/fmt/driver/const.rs:1-21`; `crate-cli/src/fmt/driver/fn.rs:458-553`).
- Invalid YAML/TOML and many web/JSON inputs are preserved rather than partially rewritten (`crate-cli/src/fmt/yaml/fn.rs:13-15`; `crate-cli/src/fmt/toml/fn.rs:13-15`; `crate-cli/src/fmt/driver/fn.rs:187-204`).

## Canonical options

Prettier-backed settings are two-space indentation, width 80, LF, single quotes, semicolons for JavaScript, bracket spacing, trailing commas, and preserved prose wrapping (`crate-cli/src/fmt/options/fn.rs:8-36`; `crate-cli/src/fmt/text/const.rs:13-17`).

TOML is Taplo 0.7.0-aligned and uses four-space indentation, not Prettier's two-space setting (`crate-cli/src/fmt/options/const.rs:1-8`; `crate-cli/src/fmt/options/fn.rs:37-57`).

## Regression coverage

Formatter tests live under `crate-cli/tests/fmt/`. Representative parity and idempotence cases include Markdown tables/lists, YAML workflows, `.prettierrc`, invalid-input fallback, and no-op preservation (`crate-cli/tests/fmt/fn.rs`).
