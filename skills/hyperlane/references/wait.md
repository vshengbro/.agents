> Source baseline: Hyperlane `23.6.1` / `cd1bf39bdcc26d67fd0c365da8a17930274f7548`.


> [!tip]
>
> After `hyperlane` starts running, call `wait` explicitly to wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
control.wait().await;
```