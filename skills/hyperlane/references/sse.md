> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.

# SSE 插件

`hyperlane-plugin-sse` 提供 WHATWG SSE 帧编码、topic pub/sub、心跳、`Last-Event-ID` 回放和 CRLF 安全处理。优先使用插件，而不是手写 `data:` 帧和连接循环。

## 初始化与发布

```rust
use hyperlane_plugin_sse::{SseConfig, SseEvent, SsePlugin};

let plugin: &'static SsePlugin = SsePlugin::init(SseConfig::default());
let sequence: Result<u64, hyperlane_plugin_sse::SseError> =
    plugin.get_hub().publish("news", SseEvent::new("hello"));
```

`SseConfig` 支持 `with_heartbeat_ms`、`with_retry_ms`、`with_replay_capacity`、`with_channel_capacity`、`with_max_topics`，并暴露对应的生成访问器。

## 路由订阅

```rust
use hyperlane::*;
use hyperlane_macros::*;
use hyperlane_plugin_sse::{SsePlugin, SseStream};

#[route("/events")]
struct EventsRoute;

impl ServerHook for EventsRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        if let Some(plugin) = SsePlugin::get() {
            let last_event_id: Option<String> = ctx.get_request().try_get_header_back("last-event-id");
            let last_id: Option<&str> = last_event_id.as_deref();
            if let Ok(subscription) = plugin.get_hub().subscribe("news", last_id) {
                let _: Result<(), hyperlane_plugin_sse::SseError> =
                    SseStream::serve_subscription(stream, ctx, subscription, plugin.get_config()).await;
            }
        }
        Status::Continue
    }
}
```

`SseStream::serve_subscription` 会发送响应头、持续发送事件和心跳，并在客户端断开或 topic 关闭后结束。`SseEvent` 支持 `new`、`comment_only`、`with_id`、`with_event`、`with_retry`、`encode` 和 `encode_into`。

该插件不是属性注册的中间件：调用 `SsePlugin::init` 后，由路由显式使用 `SseStream` 或 `SseHub`。完整插件清单见 [plugins](plugins.md)，全部公开导出见 [api-plugins](api-plugins.md)。
