> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.


> [!tip]
>
> `hyperlane` requires an explicit `run` call to start the service. `run().await` returns a startup control handle or an error; it does not wait for the service to exit.

```rust
// Inside an async function returning Result<(), Box<ServerError>>.
let control: ServerControlHook = server.run().await?;
```