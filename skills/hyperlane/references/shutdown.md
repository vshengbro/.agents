> Source baseline: Hyperlane `23.6.3` / `0451299b089f06ab01de1593f41a133c1f890a5c`.


> [!tip]
>
> `hyperlane` supports graceful shutdown: request a stop with `ServerControlHook::shutdown().await`.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
control.shutdown().await;
```