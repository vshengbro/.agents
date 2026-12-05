> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.

# 静态文件插件

优先使用 `hyperlane-plugin-static-files`，不要在路由中直接拼接请求路径和文件系统路径。插件提供规范化路径穿越防护、`FileExtension` MIME 映射、64 路分片热文件缓存、`.br`/`.gz` sidecar、`ETag`/`304`、RFC 9110 `Range`（`206`/`416`）和 SPA fallback。

## 最小可用示例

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

`StaticFilesPlugin::init` 返回 `Result<&'static StaticFilesPlugin, String>`，会在启动前规范化根目录并构建运行时。插件请求钩子优先级为 `-55`；`#[hyperlane(server: Server)]` 会从 inventory 收集它。手动构造 `Server` 时，必须自行收集并安装 `HookType`。

## 配置

`StaticFilesConfig` 提供：

```text
new(root_dir)
with_mount_prefix(prefix)
with_spa_fallback(fallback)
with_cache_control(value)
with_serve_precompressed(enabled)
```

以及 `root_dir`、`mount_prefix`、`index_file`、`spa_fallback`、`cache_control`、`serve_precompressed`、`allow_dotfiles`、`max_cache_bytes`、`max_file_cache_bytes` 的生成访问器。

## 公共辅助函数

- `resolve_safe_path(root_dir, relative_url, allow_dotfiles) -> Option<PathBuf>`
- `mime_for_path(path) -> &'static str`
- `if_none_match_matches(header, etag) -> bool`
- `parse_byte_range(header, total_len) -> Option<(usize, usize)>`

未调用 `init` 时钩子保持 `Status::Continue`，不改变响应。完整插件清单见 [plugins](plugins.md)，全部公开导出见 [api-plugins](api-plugins.md)。
