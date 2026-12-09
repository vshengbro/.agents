> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides four macro-composition forms: `prologue_macros` / `epilogue_macros` for composing attribute macros, `prologue_hooks` / `epilogue_hooks` for composing function calls.

## prologue_macros

Injects code before the function body; macros are applied in head-insertion order (the first macro is outermost). Useful for composing multiple attribute macros:

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/prologue")]
struct PrologueRoute;

impl ServerHook for PrologueRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[prologue_macros(is_post_method, response_body("prologue"), send)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

## epilogue_macros

Injects code after the function body; macros are applied in list order, and generated statements execute in list order; for example, to send before flushing, write `try_send, flush`. The composition position overrides each macro's direct default: a macro that normally injects at entry (such as `flush`) runs after the body inside `epilogue_macros`, and a macro that normally injects at exit (such as `send`) runs before the body inside `prologue_macros`:

```rust
#[response_middleware(1)]
struct ResponseMiddleware;

impl ServerHook for ResponseMiddleware {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[epilogue_macros(try_send, flush)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

## prologue_hooks

Injects code before the function body, but accepts **function names or method expressions** rather than attribute macros. Each expression is called in argument order with `(stream, ctx).await`, and its return value is discarded; therefore, returning `Status::Reject` does not stop the pipeline. Use a regular `ServerHook` or filter macro when rejection is required:

```rust
async fn check_auth(stream: &mut Stream, ctx: &mut Context) -> Status {
    if ctx.get_request().has_header(AUTHORIZATION) {
        Status::Continue
    } else {
        Status::Reject
    }
}

#[route("/auth")]
struct AuthRoute;

impl ServerHook for AuthRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[prologue_hooks(check_auth)]
    #[response_body("authenticated")]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

Supports method expressions:

```rust
impl AuthRoute {
    async fn log_request(_: &mut Stream, ctx: &mut Context) -> Status {
        println!("Request: {}", ctx.get_request().get_path());
        Status::Continue
    }
}

#[prologue_hooks(AuthRoute::log_request, check_auth)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## epilogue_hooks

Injects code after the function body and accepts function names or method expressions. Expressions are called in argument order with `(stream, ctx).await`, and their return values are also discarded:

```rust
async fn cleanup(stream: &mut Stream, ctx: &mut Context) -> Status {
    // Clean up resources
    Status::Continue
}

#[epilogue_hooks(cleanup)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Combining Forms

```rust
#[prologue_macros(
    try_get_route_param("id" => id),
    response_body(&format!("id: {id:?}")),
    send
)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```