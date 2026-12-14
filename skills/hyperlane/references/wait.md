> Source baseline: Hyperlane `23.6.3` / `0451299b089f06ab01de1593f41a133c1f890a5c`.


> [!tip]
>
> After `hyperlane` starts running, call `wait` explicitly to wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
control.wait().await;
```