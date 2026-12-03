# hyperlane-plugin-websocket

> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.

Source: `plugin/websocket/`. The crate provides `WebSocket`, `WebSocketConfig`, broadcast types, and an opt-in `WebSocketPlugin` hook. It integrates with the workspace's `tokio-broadcast` dependency.

`WebSocketConfig::new` takes both the stream and context:

```rust
let config = WebSocketConfig::new(&mut stream, &mut ctx);
```

Hooks use the current `ServerHook` signature:

```rust
async fn new(stream: &mut Stream, ctx: &mut Context) -> Self;
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status;
```

Install with `cargo add hyperlane-plugin-websocket`. See [plugins](plugins.md) for attachment and initialization contracts.
