> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

# Request Timeout Plugin

Use `hyperlane-plugin-timeout` for global and path-prefix-based request deadlines, with a response hook that automatically generates `504 Gateway Timeout`. Do not pass `Context` through raw pointers into background tasks that outlive the request lifecycle.

## Minimal Working Example

```rust
use hyperlane::*;
use hyperlane_macros::*;
use hyperlane_plugin_timeout::{TimeoutConfig, TimeoutPlugin};

#[hyperlane(server: Server)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    TimeoutPlugin::init(
        TimeoutConfig::default()
            .with_default_timeout_ms(1_000)
            .with_prefix_timeout("/slow", 5_000),
    );

    let control: ServerControlHook = server.run().await?;
    control.wait().await;
    Ok(())
}
```

`TimeoutPlugin::init` returns `&'static TimeoutPlugin`. The request hook has priority `-112`, and the response hook has priority `82`; `#[hyperlane(server: Server)]` collects them from inventory. When unconfigured, the plugin transparently returns `Status::Continue`.

## Configuration and Helper API

`TimeoutConfig` supports:

```text
with_default_timeout_ms(ms)
with_prefix_timeout(prefix, ms)
with_honor_client_header(enabled)
with_expose_remaining_header(enabled)
```

It also exposes generated accessors for `default_timeout_ms`, `prefix_timeouts`, `honor_client_header`, `client_header_name`, `expose_remaining_header`, `timeout_status`, `timeout_content_type`, and `timeout_body`.

- `RequestDeadline::from_context(ctx) -> Option<RequestDeadline>`
- `RequestDeadline::remaining()`, `elapsed()`, `is_expired()`
- `timeout_future(ctx, future).await -> Result<T, TimeoutError>`

`X-Request-Timeout` participates in budget reduction only when `honor_client_header` is enabled. See [plugins](plugins.md) for the complete plugin inventory and [api-plugins](api-plugins.md) for all public exports.