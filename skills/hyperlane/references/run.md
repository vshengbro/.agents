> Source baseline: Hyperlane `23.6.3` / `0451299b089f06ab01de1593f41a133c1f890a5c`.


> [!tip]
>
> `hyperlane` requires an explicit `run` call to start the service. `run().await` returns a startup control handle or an error; it does not wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
```