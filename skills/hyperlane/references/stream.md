> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> In `hyperlane`, `Stream` wraps an underlying `Transport`, which can be TCP, TLS, or a duplex transport for tests, and provides request reading, response sending, and connection-state management.
> `Stream` is passed as an argument to the `handle` method of `ServerHook` and can be used in routes and middleware.

## Reading Request Data

### try_get_http_request

> [!tip]
>
> Read and parse the next `HTTP` request from the `TCP` stream. Returns `RequestError::ServerClosedConnection` if the connection is closed. Supports timeout configuration.

```rust
let request_result: Result<Request, RequestError> = stream.try_get_http_request().await;
```

### try_get_websocket_request

> [!tip]
>
> Read and parse the next `WebSocket` request from the `TCP` stream.

```rust
let body_result: Result<ResponseBody, RequestError> = stream.try_get_websocket_request().await;
```

## Sending Response Data

### try_send

> [!tip]
>
> Send data to the client while retaining the `TCP` connection. Returns `Result` for error handling.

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
> Send data to the client while retaining the `TCP` connection. Panics on failure.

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
> Send multiple response-body chunks in a batch, useful for lists of `WebSocket` frames and similar cases, while retaining the `TCP` connection. Returns `Result`.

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
> Send multiple response-body chunks in a batch, useful for lists of `WebSocket` frames and similar cases, while retaining the `TCP` connection. Panics on failure.

```rust
let body: &ResponseBody = ctx.get_response().get_body();
let frame_list: Vec<ResponseBody> = WebSocketFrame::create_frame_list(body);
stream.send_list(&frame_list).await;
```

## Flushing the Buffer

### try_flush

> [!tip]
>
> Force-flush the network buffer so data is sent immediately. Returns `Result`.

```rust
let flush_result: Result<(), ResponseError> = stream.try_flush().await;
```

### flush

> [!tip]
>
> Force-flush the network buffer so data is sent immediately. Panics on failure.

```rust
stream.flush().await;
```

## Connection-State Management

### Marking the Connection as Closed

> [!tip]
>
> Mark the `Stream` as closed; subsequent sends return `ConnectionClosed`, and the pipeline will not reuse the connection. This does not immediately shut down the underlying transport; call `stream.shutdown().await` for explicit closure.

```rust
stream.set_closed(true);
```

### is_keep_alive

> [!tip]
>
> Whether the connection should remain active depends on both the `keep_alive` argument and the connection-closure state.

```rust
let keep_alive: bool = stream.is_keep_alive(ctx.get_request().is_enable_keep_alive());
```

## Attribute Macro Forms

> [!tip]
>
> `hyperlane` provides attribute macros that simplify `Stream` operations.

### try_send Attribute Macro

> [!tip]
>
> Automatically send the response after the function executes. The no-argument form calls `ctx.try_send_response(stream).await` and discards the `Result`.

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

### send Attribute Macro

> [!tip]
>
> Automatically send the response after the function executes. The no-argument form calls `ctx.try_send_response(stream).await.unwrap()` and panics on the first send failure.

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

### try_flush Attribute Macro

```rust
#[response_body("try_flush")]
#[try_send]
#[try_flush]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### flush Attribute Macro

> [!warning]
>
> Panics if flushing fails.

```rust
#[response_body("flush")]
#[send]
#[flush]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### closed Attribute Macro

> [!tip]
>
> `#[closed]` injects `stream.set_closed(true)` at the start of the function body; it does not detect closed connections and is not a closure-event callback. Sends after the injection fail; call `stream.shutdown().await` when the transport must be closed explicitly.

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

### try_get_http_request Attribute Macro

> [!tip]
>
> The `#[try_get_http_request]` attribute macro keeps reading HTTP requests until a read fails or the connection closes. The no-variable form fills the current request in place; the variable form binds a variable for each request. The macro includes the final `Status::Continue`.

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

### try_get_websocket_request Attribute Macro

> [!tip]
>
> The `#[try_get_websocket_request]` attribute macro keeps reading WebSocket data until a failure or connection closure; with a variable name it binds the current payload. The macro includes the final `Status::Continue`.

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