> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

# WebSocket

> [!important]
>
> Neither the core `Stream` API nor [hyperlane-plugin-websocket](hyperlane-plugin-websocket.md) sends `101 Switching Protocols` automatically. The application must explicitly complete the handshake before entering a WebSocket read or room-broadcast loop.

## Minimal Core API Example

```rust
use hyperlane::*;

#[route("/ws")]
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
            .set_header(CONNECTION, "Upgrade")
            .set_header(SEC_WEBSOCKET_ACCEPT, &accept)
            .build();
        if stream.try_send(head).await.is_err() {
            return Status::Reject;
        }

        while let Ok(body) = stream.try_get_websocket_request().await {
            let frames: Vec<ResponseBody> = WebSocketFrame::create_frame_list(&body);
            if stream.try_send_list(frames).await.is_err() {
                break;
            }
        }
        stream.set_closed(true);
        Status::Continue
    }
}
```

`WebSocketFrame::create_frame_list` encodes the payload as RFC 6455 frames; `try_get_websocket_request` handles fragmentation, ping/pong, and close frames. The handshake should use `try_generate_accept_key` and reject invalid 24-byte base64 client keys; `generate_accept_key` performs none of these checks and only computes the digest for arbitrary input. An explicit `stream.send(...)` writes the caller-provided raw bytes and does not automatically add WebSocket framing.

## Attribute Macro Form

`#[try_get_websocket_request(body)]` keeps reading until a failure or connection closure, writes each payload into the current request body, and executes the function body. The macro includes the final `Status::Continue`, so function-body statements should end with semicolons. Complete the handshake once before entering the read loop; do not put handshake code inside the loop body.

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/ws")]
struct WsMacroRoute;

impl ServerHook for WsMacroRoute {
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
            .set_header(CONNECTION, "Upgrade")
            .set_header(SEC_WEBSOCKET_ACCEPT, &accept)
            .build();
        if stream.try_send(head).await.is_err() {
            return Status::Reject;
        }
        Self::read_frames(stream, ctx).await
    }
}

impl WsMacroRoute {
    #[try_get_websocket_request(body)]
    async fn read_frames(stream: &mut Stream, ctx: &mut Context) -> Status {
        let frames: Vec<ResponseBody> = WebSocketFrame::create_frame_list(&body);
        stream.send_list(frames).await;
    }
}
```

This form completes the `101` handshake once before entering the attribute-macro read loop; the plugin only handles reading, broadcasting, and lifecycle after the handshake.

## Client

```js
const ws = new WebSocket('ws://127.0.0.1:60000/ws');
ws.onopen = () => ws.send('hello');
ws.onmessage = (event) => console.log(event.data);
ws.onerror = (error) => console.error(error);
ws.onclose = () => console.log('closed');
```