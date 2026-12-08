> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides protocol-upgrade type filter attribute macros that restrict route handlers to specific upgrade request types (such as WebSocket, h2c, or TLS). `#[try_get_websocket_request]` keeps reading until a failure or connection closure, and the macro includes the final `Status::Continue`; function-body statements should end with semicolons.

## Available Macros

| Macro                         | Matching Upgrade Type           |
| ---------------------------- | ------------------------------- |
| `#[is_ws_upgrade_type]`      | WebSocket upgrade request              |
| `#[is_h2c_upgrade_type]`     | HTTP/2 Cleartext (h2c) upgrade request |
| `#[is_tls_upgrade_type]`     | Requests whose `Upgrade` header starts with `tls` |
| `#[is_unknown_upgrade_type]` | Unknown upgrade type, or missing `Upgrade` header |

## Example: WebSocket Upgrade

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/ws")]
struct WsHandler;

impl ServerHook for WsHandler {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_ws_upgrade_type]
    #[try_get_websocket_request(body)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        let body_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(&body);
        stream.send_list(body_list).await;
    }
}
```

## Example: h2c Upgrade Filtering

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/h2c")]
struct H2cHandler;

impl ServerHook for H2cHandler {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_h2c_upgrade_type]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

## Example: TLS Upgrade Header Filtering

```rust
#[is_tls_upgrade_type]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Requests whose `Upgrade` header starts with `tls` reach here; transport encryption is not checked
    Status::Continue
}
```