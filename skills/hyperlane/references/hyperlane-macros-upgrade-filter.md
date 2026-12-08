> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane-macros` 提供了协议升级类型过滤属性宏，用于限制路由处理函数仅匹配特定类型的协议升级请求（如 WebSocket、h2c、TLS 等）。`#[try_get_websocket_request]` 持续读取直到失败或连接关闭，宏自带最终的 `Status::Continue`；函数体语句应以分号结束。

## 可用宏列表

| 宏名称                       | 匹配的升级类型                  |
| ---------------------------- | ------------------------------- |
| `#[is_ws_upgrade_type]`      | WebSocket 升级请求              |
| `#[is_h2c_upgrade_type]`     | HTTP/2 Cleartext (h2c) 升级请求 |
| `#[is_tls_upgrade_type]`     | `Upgrade` 头以 `tls` 开头的请求 |
| `#[is_unknown_upgrade_type]` | 未知升级类型，或缺少 `Upgrade` 头 |

## 示例：WebSocket 升级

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

## 示例：h2c 升级过滤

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

## 示例：TLS 升级头过滤

```rust
#[is_tls_upgrade_type]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // `Upgrade` 头以 `tls` 开头的请求会到达这里；不判断传输是否加密
    Status::Continue
}
```
