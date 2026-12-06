> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.

# WebSocket

> [!important]
>
> 核心 `Stream` API 和 [hyperlane-plugin-websocket](hyperlane-plugin-websocket.md) 都不会自动发送 `101 Switching Protocols`。应用必须先显式完成握手，再进入 WebSocket 读取或房间广播循环。

## 核心 API 最小示例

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

`WebSocketFrame::create_frame_list` 把 payload 编码为 RFC 6455 帧；`try_get_websocket_request` 处理分片、ping/pong 和关闭帧。握手应使用 `try_generate_accept_key` 并拒绝无效的 24 字节 base64 客户端 key；`generate_accept_key` 不做这些校验，只为任意输入计算摘要。显式 `stream.send(...)` 写入的是调用者提供的原始字节，不会自动添加 WebSocket 帧。

## 属性宏形式

`#[try_get_websocket_request(body)]` 会持续读取直到失败或连接关闭，每次把 payload 写入当前请求体并执行函数体。宏自带最终的 `Status::Continue`，因此函数体语句应以分号结束。握手必须在进入读取循环前完成一次；不要把握手代码放进循环体。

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

此形式先完成一次 `101` 握手，再进入属性宏读取循环；插件只负责握手后的读取、广播和生命周期。

## 客户端

```js
const ws = new WebSocket('ws://127.0.0.1:60000/ws');
ws.onopen = () => ws.send('hello');
ws.onmessage = (event) => console.log(event.data);
ws.onerror = (error) => console.error(error);
ws.onclose = () => console.log('closed');
```
