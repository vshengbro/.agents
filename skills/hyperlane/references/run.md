> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane` requires an explicit `run` call to start the service. `run().await` returns a startup control handle or an error; it does not wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
```