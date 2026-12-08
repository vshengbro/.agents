> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides attribute macros for setting HTTP response fields in route handlers without manually calling `ctx.get_mut_response()`.

## Set the Response Status Code

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/ok")]
struct OkRoute;

impl ServerHook for OkRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_status_code(200)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

Global constants are also supported:

```rust
const CUSTOM_STATUS: i32 = 201;

#[response_status_code(CUSTOM_STATUS)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Set the Response Reason Phrase

```rust
#[response_reason_phrase("OK")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

Global constants are supported:

```rust
const CUSTOM_REASON: &str = "Accepted";

#[response_reason_phrase(CUSTOM_REASON)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Set Response Headers

`#[response_header]` supports two syntaxes:

### Replace Response Headers (set Operation)

Use `=>` syntax to replace existing values for same-named response headers:

```rust
#[response_header(SERVER => HYPERLANE)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Add Response Headers (add Operation)

Use comma-separated syntax to preserve existing values for same-named response headers:

```rust
#[response_header(SET_COOKIE, "session_id=abc123")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

> [!tip]
>
> Arguments can be string literals or global constants: `#[response_header(CONTENT_TYPE => APPLICATION_JSON)]`

## Set the Response Body

```rust
#[response_body("Hello World")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

Global constants are supported:

```rust
const RESPONSE_DATA: &str = "{\"status\": \"success\"}";

#[response_body(&RESPONSE_DATA)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Set the Response Version

```rust
#[response_version(HttpVersion::Http1_1)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Clear All Response Headers

```rust
#[clear_response_headers]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Combining Forms

```rust
#[prologue_macros(
    response_status_code(200),
    response_version(HttpVersion::Http1_1),
    response_header(CONTENT_TYPE => APPLICATION_JSON),
    response_body("{\"status\":\"ok\"}"),
    send
)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```