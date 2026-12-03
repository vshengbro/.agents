> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.


> [!tip]
>
> `hyperlane` 框架支持多服务模式，仅需创建多个 `server` 实例并进行监听即可

### 多服务

> [!tip]
>
> 启动多个服务，监听多个端口

```rust
// 位于返回 Result<(), Box<ServerError>> 的异步函数中。
async fn serve(port: u16) -> Result<(), Box<ServerError>> {
    let mut config: ServerConfig = ServerConfig::default();
    config.set_address(Server::format_bind_address(DEFAULT_HOST, port));
    let mut server: Server = Server::default();
    server.server_config(config);
    let control: ServerControlHook = server.run().await?;
    control.wait().await;
    Ok(())
}

let app1 = tokio::spawn(serve(80));
let app2 = tokio::spawn(serve(81));
let (result1, result2) = tokio::join!(app1, app2);
result1??;
result2??;
```
