> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

# SSE Plugin

`hyperlane-plugin-sse` provides WHATWG SSE frame encoding, topic pub/sub, heartbeats, `Last-Event-ID` replay, and CRLF-safe handling. Prefer the plugin over hand-written `data:` frames and connection loops.

## Initialization and Publishing

```rust
use hyperlane_plugin_sse::{SseConfig, SseEvent, SsePlugin};

let plugin: &'static SsePlugin = SsePlugin::init(SseConfig::default());
let sequence: Result<u64, hyperlane_plugin_sse::SseError> =
    plugin.get_hub().publish("news", SseEvent::new("hello"));
```

`SseConfig` supports `with_heartbeat_ms`, `with_retry_ms`, `with_replay_capacity`, `with_channel_capacity`, and `with_max_topics`, and exposes the corresponding generated accessors.

## Route Subscriptions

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

`SseStream::serve_subscription` sends response headers, then sends events and heartbeats until the client disconnects or the topic closes. `SseEvent` supports `new`, `comment_only`, `with_id`, `with_event`, `with_retry`, `encode`, and `encode_into`.

This plugin is not attribute-registered middleware: after calling `SsePlugin::init`, routes explicitly use `SseStream` or `SseHub`. See [plugins](plugins.md) for the complete plugin inventory and [api-plugins](api-plugins.md) for all public exports.