> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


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
> `Context` 实现 `Clone`；请求结束后框架会回收并重置上下文。需要跨请求生命周期保留数据时，请克隆所需值或存入独立的 `Arc`/同步容器，不要持有指向被回收 `Context` 的引用或裸指针。
