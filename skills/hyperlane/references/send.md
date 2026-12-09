> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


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
> `hyperlane` provides several response-sending methods for complete HTTP responses, body-only responses, and connection management.
>
> - `stream.try_send` and `stream.send`: Send caller-provided bytes (usually after calling `Response::build()`); subsequent keep-alive handling determines whether the connection is retained.
> - `stream.try_send_list` and `stream.send_list`: Send byte chunks in order, useful for lists of WebSocket frames and similar cases.
> - `stream.try_flush` and `stream.flush`: Flush the network buffer. The direct attribute forms run at function entry; use `epilogue_macros` for post-body flushing.

## Sending Raw Bytes (Usually a Complete HTTP Response)

### try_send Method

> [!tip]
>
> Send caller-provided bytes; the example calls `Response::build()` first, so it sends a complete HTTP response. Returns `Result` for error handling. Subsequent keep-alive handling determines whether the connection is retained.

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

### send Method

> [!tip]
>
> Send caller-provided bytes and panic on failure. The example sends a complete HTTP response; subsequent keep-alive handling determines whether the connection is retained.

```rust
let data: Vec<u8> = ctx
    .get_mut_response()
    .set_version(HttpVersion::Http1_1)
    .set_status_code(200)
    .set_body("Hello World")
    .build();
stream.send(data).await;
```

## Sending Responses in Batches

### try_send_list Method

> [!tip]
>
> Send multiple response-body chunks in a batch, useful for lists of WebSocket frames and similar cases; the TCP connection is retained afterward. Returns Result for error handling.

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
if stream.try_send_list(&frame_list).await.is_err() {
    stream.set_closed(true);
}
```

### send_list Method

> [!tip]
>
> Send multiple response-body chunks in a batch, useful for lists of WebSocket frames and similar cases; the TCP connection is retained afterward. Panics on failure.

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
stream.send_list(&frame_list).await;
```

## Flushing the Buffer

### try_flush Method

> [!tip]
>
> Force-flush the network buffer so data is sent immediately. Returns Result for error handling.

```rust
let flush_result: Result<(), ResponseError> = stream.try_flush().await;
```

### flush Method

> [!tip]
>
> Force-flush the network buffer so data is sent immediately. Panics on failure.

```rust
stream.flush().await;
```

## Attribute Macro Forms

> [!tip]
>
> `hyperlane` provides attribute macros that simplify response sending: `#[try_send]` and `#[send]` automatically send the response after the function executes.

### try_send Attribute Macro

> [!tip]
>
> Automatically send the response after the function executes. The no-argument form calls `ctx.try_send_response(stream).await` and discards the `Result`; call `stream.try_send(...).await` explicitly when reliable error handling is required.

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

#### try_send Attribute Macro (With a Data Expression)

> [!tip]
>
> Accepts a data expression argument to send the specified data.

```rust
#[try_send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### send Attribute Macro

> [!tip]
>
> Automatically send the response after the function executes. The no-argument form calls `ctx.try_send_response(stream).await.unwrap()` and panics on the first send failure; the argument form sends the expression directly.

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

#### send Attribute Macro (With a Data Expression)

> [!tip]
>
> Accepts a data expression argument to send the specified data.

```rust
#[send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Combining prologue_macros and epilogue_macros

> [!tip]
>
> `prologue_macros` injects code before the function body; `epilogue_macros` injects code after the function body.
> Macro-list order: `prologue_macros` uses head-insertion order (the first macro is outermost), while `epilogue_macros` uses tail-insertion order (the last macro is outermost).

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

### try_flush Attribute Macro

> [!tip]
>
> Attempt to flush the network buffer. The macro expands to `let _: Result<(), ResponseError> = stream.try_flush().await;` and discards the result; call `stream.try_flush().await` explicitly when the error must be handled.

> [!important]
>
> Direct `#[try_flush]` / `#[flush]` inject at function entry. To send and then flush after the handler body, use `#[epilogue_macros(try_send, flush)]` (or the fallible pair).

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try_flush")]
struct TryFlushRoute;

impl ServerHook for TryFlushRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[epilogue_macros(response_body("try_flush"), try_send, try_flush)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### flush Attribute Macro

> [!tip]
>
> Flush the network buffer so data is sent immediately. Panics on failure.

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/flush")]
struct FlushRoute;

impl ServerHook for FlushRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[epilogue_macros(response_body("flush"), send, flush)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```