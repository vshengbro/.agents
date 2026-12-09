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
> `hyperlane-macros` provides attribute macros for sending and flushing network data. The send attributes run after the function body; direct flush attributes run at function entry, so use `epilogue_macros` when flushing must follow a send.

## Send Macros

### try_send (Fallible Form)

Automatically send the response after the function executes. The no-argument form calls `ctx.try_send_response(stream).await` and discards the `Result`; call that method or `stream.try_send(...).await` explicitly when the error must be handled. With no argument, the response is built from `ctx` and sent by default:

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

With a data expression argument:

```rust
#[try_send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### send (Panics on Failure)

No-argument `#[send]` calls `ctx.try_send_response(stream).await` like `#[try_send]`, but calls `unwrap()` and panics on the first send failure. The argument form calls `stream.send(expr).await` directly:

```rust
#[response_body("Hello")]
#[send]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

With a data expression argument:

```rust
#[send(ctx.get_mut_response().build())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Flush Macros

### try_flush (Fallible Form)

Attempt to flush the network buffer. The macro expands to `let _: Result<(), ResponseError> = stream.try_flush().await;` and discards the result; call `stream.try_flush().await` explicitly when the error must be handled:

> [!important]
>
> Direct `#[try_flush]` / `#[flush]` inject at function entry. Use `#[epilogue_macros(try_send, try_flush)]` to send and then flush after the body:

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try-flush")]
struct TryFlushRoute;

impl ServerHook for TryFlushRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[epilogue_macros(response_body("flush test"), try_send, try_flush)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### flush (Panics on Failure)

Force-flush the network buffer and panic on failure:

```rust
#[epilogue_macros(response_body("flush"), send, flush)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Connection-Closure Macros

### `closed`

Injects `stream.set_closed(true)` at the beginning of the function body. It does not check whether the connection was already closed and does not provide a close-event callback. Later sends in the same body fail; use it only when the handler should mark the connection closed before its remaining logic.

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
        // The connection is closed; run cleanup logic
        Status::Continue
    }
}
```

### try_get_http_request

Continuously read and parse HTTP requests from the TCP stream until a read fails or the connection closes. Execute the function body after each successful read; the no-variable form fills the current request in place, while the variable form binds the current request. The macro includes the final `Status::Continue`, so function-body statements should end with semicolons:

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
    }
}
```

Optionally pass a variable name to store the request data read:

```rust
#[try_get_http_request(request)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // The request variable contains the HTTP request data read
}
```

### try_get_websocket_request

Continuously read WebSocket request data from the TCP stream until a read fails or the connection closes. After each successful read, execute the function body and write the current payload into the request body. The macro includes the final `Status::Continue`:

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
    }
}
```

> [!tip]
>
> `#[try_get_websocket_request]` keeps reading until a failure or connection closure; with a variable name it binds the current payload, and without one it only writes the payload into the current request body.