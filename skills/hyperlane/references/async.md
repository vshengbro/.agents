> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.


> [!tip]
>
> 由于 `hyperlane` 框架使用 `tokio` 作为异步运行时

#### 原生写法

```rust
use hyperlane::*;

#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    let mut server: Server = Server::default();
    let server_control_hook: ServerControlHook = server.run().await?;
    server_control_hook.wait().await;
    Ok(())
}
```

#### 属性宏写法

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[hyperlane(server: Server)]
#[hyperlane(server_config: ServerConfig)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    server.server_config(server_config);
    let server_control_hook: ServerControlHook = server.run().await?;
    server_control_hook.wait().await;
    Ok(())
}
```

> [!tip]
>
> 如果需要在异步中使用 `Context` 请使用 `Context` 中的 `clone` 方法，原因是框架内 `Context` 分配在堆上，请求完成后会回收堆上内存，不保证线程安全（例如并发更新 `Context` 上的数据），如果需要安全操作请使用上述方法。
