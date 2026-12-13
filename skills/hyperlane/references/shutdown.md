> Source baseline: Hyperlane `23.6.1` / `cd1bf39bdcc26d67fd0c365da8a17930274f7548`.


> [!tip]
>
> `hyperlane` supports graceful shutdown: request a stop with `ServerControlHook::shutdown().await`.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
control.shutdown().await;
```