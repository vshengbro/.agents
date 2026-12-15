# hyperlane-cli public API

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Source: `cli/src/`.

The CLI has **four subcommands** — `watch`, `new`, `template`, `fmt` — plus `-h`/`--help` and `-v`/`--version` flags. `bump`, `sync`, and `publish` come from the external `crate-cli`. The package defines one binary named `hyperlane`; its help/version strings identify the tool as `hyperlane-cli`, and the version is `env!("CARGO_PKG_VERSION")` (`23.9.0` at this baseline). Compiling and running `cargo run --locked -p hyperlane-cli -- --version` and `--help` at this SHA reports `hyperlane-cli 23.9.0` and the four subcommands above.

There is no separate subcommand help parser. `--help` is handled by the top-level parser wherever it is encountered; source-checked behavior is `watch --help` → top-level help/exit 0, `fmt --help` and `new --help` → top-level help/exit 0, but `template --help` → “Template type is required”/exit 1 because the template type remains unset. Use top-level `--help` for reliable usage output.

Command behavior and parser constraints:

- `watch` uses `notify` directly (the help text's `cargo-watch` wording is stale), requires a `src/` directory, watches it recursively, and restarts `cargo run` only for `.rs` events.
- `new <PROJECT_NAME>` validates a single path segment, requires `git`, refuses an existing target, and clones `https://github.com/hyperlane-dev/hyperlane-quick-start` by default. `NewProjectConfig` can override the URL for library callers.
- `template <TYPE> [SUBTYPE] <NAME>` writes under `./application/<type>/<name>`; `model` requires `application`, `request`, or `response` as the subtype. Component names are nonempty, cannot start with `-`, and otherwise allow only ASCII alphanumerics, `_`, and `-`.
- Unknown arguments are ignored. A trailing `fmt --path` without a value leaves `fmt_path` unset, so formatting falls back to `.`; supply both `--check` and a path explicitly in automation.

`fmt` accepts `--check`, `--path <PATH>`, and a positional path. For workspace or `Cargo.toml` targets, its exact order is:

1. `crate_cli::execute_unified_fmt` (text files, derives, and `cargo fmt`).
2. Workspace `cargo fmt` for manifest/workspace targets.
3. Hyperlane attribute normalization.
4. Only when not checking and attributes changed, workspace `cargo fmt` again.

A single non-manifest file still runs text formatting and Hyperlane attribute normalization, but skips both workspace `cargo fmt` passes.

See [SKILL.md §3 Verification and Delivery](../SKILL.md#3-verification--delivery).

### `command::enum`

- `enum` **`CommandType`** — `pub enum CommandType {`

### `fmt::fn`

- `fn` **`execute_fmt`** — `pub async fn execute_fmt(target_root: &Path, check: bool) -> io::Result<HyperlaneFmtReport> {...}`
- `fn` **`format_hyperlane_attributes_in_source`** — `pub fn format_hyperlane_attributes_in_source(source: &str) -> (String, usize) {...}`
- `fn` **`format_hyperlane_attributes_in_workspace`** — `pub fn format_hyperlane_attributes_in_workspace( root: &Path, check: bool, ) -> io::Result<(usize, Vec<String>)> {...}`

### `fmt::struct`

- `struct` **`HyperlaneFmtReport`** — `pub struct HyperlaneFmtReport {`

### `config::fn`

- `fn` **`parse_args`** — `pub fn parse_args() -> Args {...}`
- `fn` **`parse_args_from`** — `pub fn parse_args_from(raw_args: &[String]) -> Args {...}`

### `config::struct`

- `struct` **`Args`** — `pub struct Args {`

### `help::fn`

- `fn` **`print_help`** — `pub fn print_help() {...}`

### `logger::impl`

- `fn` **`init`** — `pub fn init(level_filter: log::LevelFilter) {...}`

### `logger::static`

`LOGGER` is `pub(crate)` and is not consumer API.

### `logger::struct`

- `struct` **`Logger`** — `pub struct Logger;`

### `new::enum`

- `enum` **`NewError`** — `pub enum NewError {`

### `new::fn`

- `fn` **`execute_new`** — `pub async fn execute_new(project_name: &str) -> Result<(), NewError> {...}`

### `new::impl`

- `fn` **`new`** — `pub fn new(project_name: String) -> Self {...}`

### `new::struct`

- `struct` **`NewProjectConfig`** — `pub struct NewProjectConfig {`

### `template::enum`

- `enum` **`TemplateType`** — `pub enum TemplateType {`
- `enum` **`ModelSubType`** — `pub enum ModelSubType {`
- `enum` **`TemplateError`** — `pub enum TemplateError {`

### `template::fn`

- `fn` **`execute_template`** — `pub async fn execute_template( template_type: TemplateType, component_name: &str, model_sub_type: Option<ModelSubType>, ) -> Result<(), TemplateError> {...}`

### `template::impl`

- `fn` **`new`** — `pub fn new( template_type: TemplateType, component_name: String, model_sub_type: Option<ModelSubType>, ) -> Self {...}`

### `template::struct`

- `struct` **`TemplateConfig`** — `pub struct TemplateConfig {`

### `version::fn`

- `fn` **`print_version`** — `pub fn print_version() {...}`

### `watch::fn`

- `fn` **`execute_watch`** — `pub async fn execute_watch() -> Result<(), io::Error> {...}`

## Generated accessors

| type | public generated accessors |
|---|---|
| `Args` | `command`, `project_name`, `template_type`, `model_sub_type`, `component_name`, `fmt_check`, `fmt_path` |
| `HyperlaneFmtReport` | `text_files_scanned`, `text_files_formatted`, `rust_files_scanned`, `rust_files_formatted`, `check_only`, `changed_files` |
| `NewProjectConfig` | `project_name`, `template_url` |
| `TemplateConfig` | `template_type`, `component_name`, `model_sub_type`, `base_directory` |

Each field has `get_*`; mutable fields also have `get_mut_*` and `set_*`. `Args` deliberately keeps public fields because the package's binary target is an external consumer of the library target.
