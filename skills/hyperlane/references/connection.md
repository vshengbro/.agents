> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.


> [!tip]
>
> `hyperlane` 框架提供了完整的连接状态管理功能，通过 `Stream` 对象管理连接的关闭状态，以及 `Keep-Alive` 连接支持。

## 连接状态管理

### 设置连接关闭

```rust
stream.set_closed(true);
```

## 读取请求

### try_get_http_request

> [!tip]
>
> 从 TCP 流中读取并解析下一个 HTTP 请求。如果连接已关闭，返回 `RequestError::ServerClosedConnection` 错误。支持超时配置。

```rust
let request_result: Result<Request, RequestError> = stream.try_get_http_request().await;
```

## Keep-Alive 连接

### 检查是否启用 Keep-Alive

```rust
let keep_alive: bool = ctx.get_request().is_enable_keep_alive();
```

### is_keep_alive

> [!tip]
>
> 判断连接是否应该保持活跃，需要结合 `keep_alive` 参数和连接关闭状态综合判断。

```rust
let keep_alive: bool = stream.is_keep_alive(ctx.get_request().is_enable_keep_alive());
```

## 基本使用示例

#### 原生写法

##### 手动管理长连接

> 框架默认会处理长连接，对开发者也提供了手动管理长连接的方式。

```rust
while stream.try_fill_http_request(ctx.get_mut_request()).await.is_ok() {
    if !ctx.get_request().is_enable_keep_alive() {
        stream.set_closed(true);
        break;
    }
}
```

##### 关闭连接

> [!tip]
>
> 将 `Stream` 标记为已关闭；后续发送会返回 `ConnectionClosed`，pipeline 不会继续复用该连接。它不会立即 shutdown 底层 transport；需要显式关闭时调用 `stream.shutdown().await`。

```rust
stream.set_closed(true);
```

#### 属性宏写法

##### 使用 closed 属性宏

> [!tip]
>
> 可以使用 `#[closed]` 在函数体开头注入 `stream.set_closed(true)`。它不是“连接已关闭”事件检测器；注入后，同一函数体内的后续发送会失败。需要显式 transport shutdown 时调用 `stream.shutdown().await`。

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
