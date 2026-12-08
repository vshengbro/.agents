> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane` 框架中 `Stream` 是对底层 `Transport` 的封装，可以是 TCP、TLS 或测试用 duplex 传输，提供了请求数据读取、响应数据发送、连接状态管理等功能。
> `Stream` 作为 `ServerHook` 的 `handle` 方法的参数传入，可在路由和中间件中使用。

## 读取请求数据

### try_get_http_request

> [!tip]
>
> 从 `TCP` 流中读取并解析下一个 `HTTP` 请求。如果连接已关闭，返回 `RequestError::ServerClosedConnection` 错误。支持超时配置。

```rust
let request_result: Result<Request, RequestError> = stream.try_get_http_request().await;
```

### try_get_websocket_request

> [!tip]
>
> 从 `TCP` 流中读取并解析下一个 `WebSocket` 请求。

```rust
let body_result: Result<ResponseBody, RequestError> = stream.try_get_websocket_request().await;
```

## 发送响应数据

### try_send

> [!tip]
>
> 发送数据到客户端，保留 `TCP` 连接。返回 `Result` 类型，可进行错误处理。

```rust
let data: Vec<u8> = ctx
    .get_mut_response()
    .set_version(HttpVersion::Http1_1)
    .set_status_code(200)
    .set_header(SERVER, HYPERLANE)
    .set_header(CONTENT_TYPE, TEXT_PLAIN)
    .set_body("Hello World")
    .build();
if stream.try_send(data).await.is_err() {
    stream.set_closed(true);
}
```

### send

> [!tip]
>
> 发送数据到客户端，保留 `TCP` 连接。失败时会 panic。

```rust
let data: Vec<u8> = ctx
    .get_mut_response()
    .set_version(HttpVersion::Http1_1)
    .set_status_code(200)
    .set_body("Hello World")
    .build();
stream.send(data).await;
```

### try_send_list

> [!tip]
>
> 批量发送多个响应体数据，适用于 `WebSocket` 帧列表等场景，保留 `TCP` 连接。返回 `Result` 类型。

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
if stream.try_send_list(&frame_list).await.is_err() {
    stream.set_closed(true);
}
```

### send_list

> [!tip]
>
> 批量发送多个响应体数据，适用于 `WebSocket` 帧列表等场景，保留 `TCP` 连接。失败时会 panic。

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
stream.send_list(&frame_list).await;
```

## 刷新缓冲区

### try_flush

> [!tip]
>
> 强制刷新网络缓冲区，确保数据立即发送。返回 `Result` 类型。

```rust
let flush_result: Result<(), ResponseError> = stream.try_flush().await;
```

### flush

> [!tip]
>
> 强制刷新网络缓冲区，确保数据立即发送。失败时会 panic。

```rust
stream.flush().await;
```

## 连接状态管理

### 设置连接关闭

> [!tip]
>
> 将 `Stream` 标记为已关闭；后续发送会返回 `ConnectionClosed`，pipeline 不会继续复用该连接。它不会立即 shutdown 底层 transport；需要显式关闭时调用 `stream.shutdown().await`。

```rust
stream.set_closed(true);
```

### is_keep_alive

> [!tip]
>
> 判断连接是否应该保持活跃，需要结合 `keep_alive` 参数和连接关闭状态综合判断。

```rust
let keep_alive: bool = stream.is_keep_alive(ctx.get_request().is_enable_keep_alive());
```

## 属性宏写法

> [!tip]
>
> `hyperlane` 框架提供了属性宏来简化 `Stream` 操作。

### try_send 属性宏

> [!tip]
>
> 自动在函数执行后发送响应。无参形式调用 `ctx.try_send_response(stream).await` 并丢弃 `Result`。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try_send")]
struct TrySendRoute;

impl ServerHook for TrySendRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body("Hello World")]
    #[try_send]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### send 属性宏

> [!tip]
>
> 自动在函数执行后发送响应。无参形式调用 `ctx.try_send_response(stream).await.unwrap()`，第一次发送失败即 panic。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/send")]
struct SendRoute;

impl ServerHook for SendRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body("Hello World")]
    #[send]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### try_flush 属性宏

```rust
#[response_body("try_flush")]
#[try_send]
#[try_flush]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### flush 属性宏

> [!warning]
>
> 刷新失败会 panic。

```rust
#[response_body("flush")]
#[send]
#[flush]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### closed 属性宏

> [!tip]
>
> `#[closed]` 在函数体开头注入 `stream.set_closed(true)`，不会检测已关闭连接，也不是关闭事件回调。注入后的发送会失败；需要显式关闭 transport 时调用 `stream.shutdown().await`。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/closed")]
struct ClosedRoute;

impl ServerHook for ClosedRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[closed]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### try_get_http_request 属性宏

> [!tip]
>
> 可以使用 `#[try_get_http_request]` 属性宏持续读取 HTTP 请求，直到读取失败或连接关闭。无变量形式原地填充当前请求；带变量形式为每次请求绑定一个变量。宏自带最终的 `Status::Continue`。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try_get_http_request")]
struct TryGetHttpRequestRoute;

impl ServerHook for TryGetHttpRequestRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[try_get_http_request]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    }
}
```

### try_get_websocket_request 属性宏

> [!tip]
>
> 可以使用 `#[try_get_websocket_request]` 属性宏持续读取 WebSocket 数据，直到失败或连接关闭；传变量名时绑定本次 payload，宏自带最终的 `Status::Continue`。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/ws_upgrade_type")]
struct Websocket;

impl ServerHook for Websocket {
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
