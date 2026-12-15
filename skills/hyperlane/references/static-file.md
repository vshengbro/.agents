> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

# Static Files Plugin

Prefer `hyperlane-plugin-static-files`; do not concatenate request paths and filesystem paths directly in routes. The plugin provides normalized path-traversal protection, `FileExtension` MIME mapping, a 64-shard hot-file cache, `.br`/`.gz` sidecars, `ETag`/`304`, RFC 9110 `Range` (`206`/`416`), and SPA fallback.

## Minimal Working Example

```rust
use hyperlane::*;
use hyperlane_macros::*;
use hyperlane_plugin_static_files::{StaticFilesConfig, StaticFilesPlugin};

#[hyperlane(server: Server)]
#[tokio::main]
async fn main() -> Result<(), String> {
    StaticFilesPlugin::init(
        StaticFilesConfig::new("./public").with_mount_prefix("/static"),
    )?;

    let control: ServerControlHook = server.run().await.map_err(|error| format!("{error:?}"))?;
    control.wait().await;
    Ok(())
}
```

`StaticFilesPlugin::init` returns `Result<&'static StaticFilesPlugin, String>` and normalizes the root directory and builds the runtime before startup. The plugin request hook has priority `-55`; `#[hyperlane(server: Server)]` collects it from inventory. When constructing `Server` manually, collect and install the `HookType` explicitly.

## Configuration

`StaticFilesConfig` provides:

```text
new(root_dir)
with_mount_prefix(prefix)
with_spa_fallback(fallback)
with_cache_control(value)
with_serve_precompressed(enabled)
```

It also provides generated accessors for `root_dir`, `mount_prefix`, `index_file`, `spa_fallback`, `cache_control`, `serve_precompressed`, `allow_dotfiles`, `max_cache_bytes`, and `max_file_cache_bytes`. Cache admission applies `max_file_cache_bytes` to the raw file and `max_cache_bytes` to the combined raw, Brotli, and Gzip payload bytes.

## Public Helper Functions

- `resolve_safe_path(root_dir, relative_url, allow_dotfiles) -> Option<PathBuf>`
- `mime_for_path(path) -> &'static str`
- `if_none_match_matches(header, etag) -> bool`
- `parse_byte_range(header, total_len) -> Option<(usize, usize)>`

Before `init` is called, the hook remains `Status::Continue` and does not modify the response. See [plugins](plugins.md) for the complete plugin inventory and [api-plugins](api-plugins.md) for all public exports.