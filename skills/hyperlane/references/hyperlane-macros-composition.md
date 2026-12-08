> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane-macros` 提供了四种宏组合方式：`prologue_macros` / `epilogue_macros` 用于组合属性宏，`prologue_hooks` / `epilogue_hooks` 用于组合函数调用。

## prologue_macros

在函数体之前注入代码，宏列表按头部插入顺序应用（第一个宏是最外层）。适用于组合多个属性宏：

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

在函数体之后注入代码，宏按列表顺序应用，生成语句也按列表顺序执行；例如先发送再刷新应写成 `try_send, flush`：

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

在函数体之前注入代码，但接受的是**函数名或方法表达式**（而非属性宏）。每个表达式按参数顺序以 `(stream, ctx).await` 调用，返回值被丢弃；因此返回 `Status::Reject` 不会终止 pipeline。需要拒绝时请使用普通 `ServerHook` 或过滤宏：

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

支持方法表达式：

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

在函数体之后注入代码，接受函数名或方法表达式。表达式按参数顺序以 `(stream, ctx).await` 调用，返回值同样被丢弃：

```rust
async fn cleanup(stream: &mut Stream, ctx: &mut Context) -> Status {
    // 清理资源
    Status::Continue
}

#[epilogue_hooks(cleanup)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## 组合使用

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
