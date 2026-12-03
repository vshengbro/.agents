> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.


> [!warning]
>
> **HEAD-aware sending:** prefer `ctx.try_send_response(stream).await` or
> `ctx.build_response()`. They use the original wire method, so middleware
> rewrites do not turn HEAD into a body response. HEAD sends no body, but a
> nonempty, non-SSE, unencoded representation may generate `Content-Length`.
> `Response::build()` / `build_into()` also omit bodies for `1xx`, `204`, `205`,
> and `304`. No-argument `#[send]` / `#[try_send]` call
> `ctx.try_send_response(stream)`; explicit-argument forms send the expression
> verbatim. See [Wire behaviour](wire-behaviour.md).

> [!tip]
>
> `hyperlane-macros` 提供了发送和刷新网络数据的属性宏，用于在路由处理函数执行完毕后自动发送响应或刷新缓冲区。

## 发送宏

### try_send（安全方式）

自动在函数执行后发送响应。无参形式调用 `ctx.try_send_response(stream).await` 并丢弃 `Result`；需要处理错误时请显式调用该方法或 `stream.try_send(...).await`。不传参数时默认从 `ctx` 构建响应并发送：

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try-send")]
struct TrySendRoute;

impl ServerHook for TrySendRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body("Hello")]
    #[try_send]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

带数据表达式参数：

```rust
#[try_send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### send（失败时 panic）

无参 `#[send]` 与 `#[try_send]` 一样调用 `ctx.try_send_response(stream).await`；首次失败后尝试发送一个 NUL 字节，只有第二次发送失败才 panic。带参数形式直接调用 `stream.send(expr).await`：

```rust
#[response_body("Hello")]
#[send]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

带数据表达式参数：

```rust
#[send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## 刷新宏

### try_flush（安全方式）

尝试刷新网络缓冲区。宏展开为 `let _: Result<(), ResponseError> = stream.try_flush().await;`，结果被丢弃；需要处理错误时显式调用 `stream.try_flush().await`：

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try-flush")]
struct TryFlushRoute;

impl ServerHook for TryFlushRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body("flush test")]
    #[try_send]
    #[try_flush]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### flush（失败时 panic）

强制刷新网络缓冲区，失败时 panic：

```rust
#[response_body("flush")]
#[send]
#[flush]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## 连接关闭相关宏

### closed

处理已关闭的流，为已完成的连接提供清理逻辑：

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
        // 连接已关闭，执行清理逻辑
        Status::Continue
    }
}
```

### try_get_http_request

从 TCP 流中读取并解析下一个 HTTP 请求。仅在成功读取数据后执行函数体：

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/next-request")]
struct NextRequestRoute;

impl ServerHook for NextRequestRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[try_get_http_request]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

可选地传入变量名存储读取的请求数据：

```rust
#[try_get_http_request(request)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // request 变量包含读取到的 HTTP 请求数据
    Status::Continue
}
```

### try_get_websocket_request

从 TCP 流中读取 WebSocket 请求数据。仅在成功读取数据后执行函数体：

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/ws")]
struct WsRoute;

impl ServerHook for WsRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_ws_upgrade_type]
    #[try_get_websocket_request(body)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        let body_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(&body);
        stream.send_list(body_list).await;
        Status::Continue
    }
}
```

> [!tip]
>
> `#[try_get_websocket_request]` 支持传变量名存储读取的数据；不传变量名时仅在成功读取后执行函数体。
