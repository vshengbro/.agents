> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.


> [!tip]
>
> `hyperlane` supports graceful shutdown: request a stop with `ServerControlHook::shutdown().await`.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
control.shutdown().await;
```