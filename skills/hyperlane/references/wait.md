> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> After `hyperlane` starts running, call `wait` explicitly to wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
control.wait().await;
```