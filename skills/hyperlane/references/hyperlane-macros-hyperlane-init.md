> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides the `#[hyperlane]` attribute macro to simplify Server initialization and the `context!` function macro to convert Context pointer references in unsafe contexts.

## #[hyperlane] Attribute Macro

The `#[hyperlane]` attribute macro automatically creates an instance of the specified type and supports one or more variable/type pairs. For `Server`, it automatically collects and registers all hooks (routes, middleware, and so on) from the inventory registry.

### Basic Usage

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[hyperlane(server: Server)]
#[hyperlane(server_config: ServerConfig)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    server_config.set_nodelay(Some(false));
    server.server_config(server_config);
    let server_control_hook: ServerControlHook = server.run().await?;
    server_control_hook.wait().await;
    Ok(())
}
```

### Multiple Variables in One Call

```rust
#[hyperlane(server: Server, server_config: ServerConfig)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    server_config.set_nodelay(Some(false));
    server.server_config(server_config);
    let server_control_hook: ServerControlHook = server.run().await?;
    server_control_hook.wait().await;
    Ok(())
}
```

### Usage in impl Blocks

```rust
struct ServerInitializer;

impl ServerInitializer {
    #[hyperlane(server: Server)]
    #[hyperlane(server_config: ServerConfig)]
    async fn initialize() -> Server {
        server
    }

    #[hyperlane(server: Server)]
    async fn initialize_default() -> Server {
        server
    }
}
```

> [!tip]
>
> For `Server`, `#[hyperlane]` automatically calls `HookType::assert_unique_order` to check hook-order uniqueness, then injects all registered hooks (`#[route]`, `#[request_middleware]`, and so on) into the server instance in order.

## context! Function Macro

`context!` is a function-like macro that converts a Context pointer into a Rust reference, primarily to regain access to a `Box`-allocated `Context` or `Stream` in an unsafe context.

### Basic Usage

```rust
use hyperlane::*;
use hyperlane_macros::*;

async fn handle(ctx: &mut Context) {
    // Convert to a mutable reference
    let ctx_ref: &mut Context = unsafe { context!(ctx: &mut Context) };
    let _ = ctx_ref.get_mut_response();
}
```

### Immutable References

```rust
async fn read_only(ctx: &mut Context) {
    let ctx_ref: &Context = unsafe { context!(ctx: &Context) };
    let _ = ctx_ref.get_request();
}
```

### Omitting Type Annotations (Immutable by Default)

```rust
async fn default_ref(ctx: &mut Context) {
    let ctx_ref = unsafe { context!(ctx) };
    let _ = ctx_ref.get_request();
}
```

### Practical Use Cases

```rust
#[route("/context-demo")]
struct ContextDemo;

impl ServerHook for ContextDemo {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    async fn handle(self, _: &mut Stream, ctx: &mut Context) -> Status {
        let new_ctx: &mut Context = unsafe { context!(ctx: &mut Context) };
        let _ = new_ctx.get_mut_response();
        Status::Continue
    }
}
```

> [!warning]
>
> The `context!` macro generates unsafe code; callers must ensure the pointer is valid at conversion time. It is normally used in asynchronous callbacks inside the framework and is unnecessary in ordinary route handlers.