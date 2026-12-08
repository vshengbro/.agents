> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane` provides complete connection-state management through `Stream`, including connection-closure state and `Keep-Alive` support.

## Connection-State Management

### Marking the Connection as Closed

```rust
stream.set_closed(true);
```

## Reading Requests

### try_get_http_request

> [!tip]
>
> Read and parse the next HTTP request from the TCP stream. Returns `RequestError::ServerClosedConnection` if the connection is closed. Supports timeout configuration.

```rust
let request_result: Result<Request, RequestError> = stream.try_get_http_request().await;
```

## Keep-Alive Connections

### Check Whether Keep-Alive Is Enabled

```rust
let keep_alive: bool = ctx.get_request().is_enable_keep_alive();
```

### is_keep_alive

> [!tip]
>
> Whether the connection should remain active depends on both the `keep_alive` argument and the connection-closure state.

```rust
let keep_alive: bool = stream.is_keep_alive(ctx.get_request().is_enable_keep_alive());
```

## Basic Usage Examples

#### Native Form

##### Manual Keep-Alive Management

> The framework handles keep-alive connections by default and also provides a way for developers to manage them manually.

```rust
while stream.try_fill_http_request(ctx.get_mut_request()).await.is_ok() {
    if !ctx.get_request().is_enable_keep_alive() {
        stream.set_closed(true);
        break;
    }
}
```

##### Close the Connection

> [!tip]
>
> Mark the `Stream` as closed; subsequent sends return `ConnectionClosed`, and the pipeline will not reuse the connection. This does not immediately shut down the underlying transport; call `stream.shutdown().await` for explicit closure.

```rust
stream.set_closed(true);
```

#### Attribute Macro Form

##### Using the closed Attribute Macro

> [!tip]
>
> `#[closed]` injects `stream.set_closed(true)` at the start of the function body. It is not a "connection closed" event detector; after injection, subsequent sends in the same function body fail. Call `stream.shutdown().await` for explicit transport shutdown.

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