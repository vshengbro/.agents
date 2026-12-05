# hyperlane-plugin-websocket

> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.

Source: `plugin/websocket/`. The crate provides room-based WebSocket fan-out, slow-consumer lag recovery, and connection lifecycle hooks. It uses the workspace's `tokio-broadcast = 11.2.0`; the external `hyperlane-broadcast` repository is not a workspace member.

## Minimal route

```rust
use hyperlane::*;
use hyperlane_macros::*;
use hyperlane_plugin_websocket::{BroadcastType, WebSocketConfig, WebSocketPlugin};

#[route("/ws/{room}")]
struct WsRoute;

impl ServerHook for WsRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        if !ctx.get_request().is_ws_upgrade_type() {
            return Status::Continue;
        }
        let Some(key) = ctx.get_request().try_get_header_back(SEC_WEBSOCKET_KEY) else {
            return Status::Reject;
        };
        let Some(accept) = WebSocketFrame::try_generate_accept_key(key) else {
            return Status::Reject;
        };
        let head: Vec<u8> = ctx
            .get_mut_response()
            .set_version(HttpVersion::Http1_1)
            .set_status_code(101)
            .set_header(UPGRADE, WEBSOCKET)
            .set_header(CONNECTION, UPGRADE)
            .set_header(SEC_WEBSOCKET_ACCEPT, &accept)
            .build();
        if stream.try_send(head).await.is_err() {
            return Status::Reject;
        }

        let plugin: &'static WebSocketPlugin = WebSocketPlugin::init_default();
        let room: String = ctx.get_route_param("room");
        let config: WebSocketConfig<'_, &str> = WebSocketConfig::new(stream, ctx)
            .set_broadcast_type(BroadcastType::PointToGroup(room.as_str()));
        plugin.get_websocket().run(config).await;
        Status::Continue
    }
}
```

`WebSocketConfig::new(&mut Stream, &mut Context)` borrows both values. `take_parts()` returns the borrows; `set_capacity`, `set_context`, `set_broadcast_type`, `set_connected_hook`, `set_request_hook`, `set_sended_hook`, and `set_closed_hook` configure the connection. The hook setters are generic over `S: ServerHook` and take no hook instance. Validate `Sec-WebSocket-Key` with `WebSocketFrame::try_generate_accept_key`; `generate_accept_key` hashes arbitrary input without validating the RFC 6455 key shape.

## Broadcast

```rust
let plugin: &'static WebSocketPlugin = WebSocketPlugin::init_default();
let sent = plugin.get_websocket().try_send(
    BroadcastType::PointToGroup("room"),
    b"hello".to_vec(),
);
```

`BroadcastType` variants are `PointToPoint(T, T)`, `PointToGroup(T)`, and `Unknown`. `BroadcastTypeTrait` has 70 implementations at this baseline, covering owned and reference forms of strings, `char`, `bool`, integer and float types, IP/socket address types, `NonZero*` integers, and `Infallible`.

The plugin is a route helper, not an attribute-registered middleware. Initialize it once (the example does so lazily), then explicitly run a configured `WebSocket`. See [plugins](plugins.md) and [api-plugins](api-plugins.md).
