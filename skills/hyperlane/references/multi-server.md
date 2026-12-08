> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane` supports multiple servers; create multiple `server` instances and have them listen.

### Multiple Servers

> [!tip]
>
> Start multiple services listening on multiple ports

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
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