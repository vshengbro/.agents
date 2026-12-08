> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane` uses `tokio` as its asynchronous runtime

#### Native Form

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

#### Attribute Macro Form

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
> `Context` implements `Clone`; the framework reclaims and resets the context after a request ends. To retain data across request lifecycles, clone the required values or store them in a separate `Arc`/synchronous container; do not retain references or raw pointers to a reclaimed `Context`.