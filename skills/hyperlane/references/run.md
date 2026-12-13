> Source baseline: Hyperlane `23.6.1` / `cd1bf39bdcc26d67fd0c365da8a17930274f7548`.


> [!tip]
>
> `hyperlane` requires an explicit `run` call to start the service. `run().await` returns a startup control handle or an error; it does not wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
```