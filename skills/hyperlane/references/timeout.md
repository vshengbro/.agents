> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.

# 请求超时插件

使用 `hyperlane-plugin-timeout` 实现全局和按路径前缀的请求 deadline，并由响应钩子自动生成 `504 Gateway Timeout`。不要通过裸指针把 `Context` 送入脱离请求生命周期的后台任务。

## 最小可用示例

```rust
use hyperlane::*;
use hyperlane_macros::*;
use hyperlane_plugin_timeout::{TimeoutConfig, TimeoutPlugin};

#[hyperlane(server: Server)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    TimeoutPlugin::init(
        TimeoutConfig::default()
            .with_default_timeout_ms(1_000)
            .with_prefix_timeout("/slow", 5_000),
    );

    let control: ServerControlHook = server.run().await?;
    control.wait().await;
    Ok(())
}
```

`TimeoutPlugin::init` 返回 `&'static TimeoutPlugin`。请求钩子优先级为 `-112`，响应钩子优先级为 `82`；它们由 `#[hyperlane(server: Server)]` 从 inventory 收集。未配置时插件透明返回 `Status::Continue`。

## 配置与辅助 API

`TimeoutConfig` 支持：

```text
with_default_timeout_ms(ms)
with_prefix_timeout(prefix, ms)
with_honor_client_header(enabled)
with_expose_remaining_header(enabled)
```

并暴露 `default_timeout_ms`、`prefix_timeouts`、`honor_client_header`、`client_header_name`、`expose_remaining_header`、`timeout_status`、`timeout_content_type`、`timeout_body` 的生成访问器。

- `RequestDeadline::from_context(ctx) -> Option<RequestDeadline>`
- `RequestDeadline::remaining()`, `elapsed()`, `is_expired()`
- `timeout_future(ctx, future).await -> Result<T, TimeoutError>`

`X-Request-Timeout` 只在 `honor_client_header` 启用时参与预算裁剪。完整插件清单见 [plugins](plugins.md)，全部公开导出见 [api-plugins](api-plugins.md)。
