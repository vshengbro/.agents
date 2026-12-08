> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides request-filtering and rejection attribute macros that conditionally control whether request processing continues.

## filter (Conditional Filtering)

Continue when the condition is `true`; otherwise return `Status::Continue` and skip the current processing:

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/filter")]
struct FilterRoute;

impl ServerHook for FilterRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[filter(ctx.get_request().get_method().is_get())]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // Only GET requests reach here
        Status::Continue
    }
}
```

## reject (Conditional Skipping)

Skip the current function and return `Status::Continue` when the condition is `true`; continue when it is `false`. This does not force the connection closed:

```rust
#[reject(ctx.get_request().get_method().is_post())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // POST requests skip the current function and do not reach here
    Status::Continue
}
```

## Host Filtering

Host matching uses the complete `Request::get_host()` value and ignores ASCII case; the port is part of that value, so `example.com` does not match `example.com:8080`. Both `host` and `reject_host` support multiple comma-separated expressions.

### host — Match Only the Specified Host

Execute only when the request Host header matches the specified value:

```rust
#[route("/host-filter")]
struct HostFilterRoute;

impl ServerHook for HostFilterRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[host("example.com")]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // Only requests with Host: example.com reach here
        Status::Continue
    }
}
```

### reject_host — Skip the Current Function for a Matching Host

Skip the current function and return `Status::Continue` when the request Host header matches the specified value:

```rust
#[reject_host("blocked.com")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Requests with Host: blocked.com skip the current function
    Status::Continue
}
```

## Referer Filtering

Matching reads the last `Referer` field value and compares the complete string exactly, with case sensitivity; it is not origin, prefix, or URL-parsing matching. When `Referer` is missing, `referer` skips the current function and `reject_referer` continues. Both support multiple expressions.

### referer — Match Only the Specified Referer

Execute only when the request Referer header matches the specified value:

```rust
#[route("/referer-filter")]
struct RefererFilterRoute;

impl ServerHook for RefererFilterRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[referer("https://trusted-site.com")]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // Only requests from trusted-site.com reach here
        Status::Continue
    }
}
```

### reject_referer — Skip the Current Function for a Matching Referer

Skip the current function and return `Status::Continue` when the request Referer header matches the specified value:

```rust
#[reject_referer("https://malicious.com")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Requests from malicious.com skip the current function
    Status::Continue
}
```

## Combining with prologue_macros

```rust
#[prologue_macros(
    reject_host("spam.example.com"),
    filter(ctx.get_request().get_method().is_get()),
    response_body("filtered response"),
    send
)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```