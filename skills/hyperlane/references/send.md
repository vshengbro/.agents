> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.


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
> `hyperlane` 框架提供了多种响应发送方法，支持完整 HTTP 响应发送、仅响应体发送，以及连接管理。
>
> - `stream.try_send` 和 `stream.send`: 发送调用者提供的字节（通常先调用 `Response::build()`）；是否保留连接由后续 keep-alive 判定。
> - `stream.try_send_list` 和 `stream.send_list`: 按顺序批量发送字节片段，适用于 WebSocket 帧列表等场景。
> - `stream.try_flush` 和 `stream.flush`: 刷新网络缓冲区。

## 发送原始字节（通常是完整 HTTP 响应）

### try_send 方法

> [!tip]
>
> 发送调用者提供的字节；示例先调用 `Response::build()`，因此发送的是完整 HTTP 响应。返回 `Result`，可进行错误处理。是否保留连接由后续 keep-alive 判定。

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

### send 方法

> [!tip]
>
> 发送调用者提供的字节，失败时 panic。示例发送的是完整 HTTP 响应；是否保留连接由后续 keep-alive 判定。

```rust
let data: Vec<u8> = ctx
    .get_mut_response()
    .set_version(HttpVersion::Http1_1)
    .set_status_code(200)
    .set_body("Hello World")
    .build();
stream.send(data).await;
```

## 批量发送响应

### try_send_list 方法

> [!tip]
>
> 批量发送多个响应体数据，适用于 WebSocket 帧列表等场景，发送后 TCP 连接保留。返回 Result 类型，可以进行错误处理。

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
if stream.try_send_list(&frame_list).await.is_err() {
    stream.set_closed(true);
}
```

### send_list 方法

> [!tip]
>
> 批量发送多个响应体数据，适用于 WebSocket 帧列表等场景，发送后 TCP 连接保留。失败时会 panic。

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
stream.send_list(&frame_list).await;
```

## 刷新缓冲区

### try_flush 方法

> [!tip]
>
> 强制刷新网络缓冲区，确保数据立即发送。返回 Result 类型，可以进行错误处理。

```rust
let flush_result: Result<(), ResponseError> = stream.try_flush().await;
```

### flush 方法

> [!tip]
>
> 强制刷新网络缓冲区，确保数据立即发送。失败时会 panic。

```rust
stream.flush().await;
```

## 属性宏写法

> [!tip]
>
> `hyperlane` 框架提供了属性宏来简化响应发送操作，通过 `#[try_send]` 和 `#[send]` 属性宏可以自动在函数执行后发送响应。

### try_send 属性宏

> [!tip]
>
> 自动在函数执行后发送响应。无参形式调用 `ctx.try_send_response(stream).await` 并丢弃 `Result`；需要可靠错误处理时显式调用 `stream.try_send(...).await`。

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

#### try_send 属性宏（带数据表达式）

> [!tip]
>
> 可以传入数据表达式作为参数，发送指定的数据。

```rust
#[try_send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### send 属性宏

> [!tip]
>
> 自动在函数执行后发送响应。无参形式调用 `ctx.try_send_response(stream).await.unwrap()`，第一次发送失败即 panic；带参数形式直接发送表达式。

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

#### send 属性宏（带数据表达式）

> [!tip]
>
> 可以传入数据表达式作为参数，发送指定的数据。

```rust
#[send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### 使用 prologue_macros 和 epilogue_macros 组合

> [!tip]
>
> `prologue_macros` 在函数体之前注入代码，`epilogue_macros` 在函数体之后注入代码。
> 宏列表中的顺序：`prologue_macros` 为头部插入顺序（第一个宏是最外层），`epilogue_macros` 为尾部插入顺序（最后一个宏是最外层）。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/combined")]
struct CombinedRoute;

impl ServerHook for CombinedRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[prologue_macros(is_post_method, response_body("combined"), send)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### try_flush 属性宏

> [!tip]
>
> 尝试刷新网络缓冲区。宏展开为 `let _: Result<(), ResponseError> = stream.try_flush().await;`，结果被丢弃；需要处理错误时显式调用 `stream.try_flush().await`。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try_flush")]
struct TryFlushRoute;

impl ServerHook for TryFlushRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body("try_flush")]
    #[try_send]
    #[try_flush]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### flush 属性宏

> [!tip]
>
> 刷新网络缓冲区，确保数据立即发送。失败时会 panic。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/flush")]
struct FlushRoute;

impl ServerHook for FlushRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body("flush")]
    #[send]
    #[flush]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```
