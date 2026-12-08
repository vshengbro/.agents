> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides HTTP-version filter attribute macros that restrict route handlers to specific HTTP protocol versions.

## Version Filter Macros

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/http11-only")]
struct Http11Only;

impl ServerHook for Http11Only {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_http1_1_version]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### Available Macros

| Macro                              | Matching HTTP Version |
| --------------------------------- | -------------------- |
| `#[is_http0_9_version]`           | HTTP/0.9             |
| `#[is_http1_0_version]`           | HTTP/1.0             |
| `#[is_http1_1_version]`           | HTTP/1.1             |
| `#[is_http2_version]`             | HTTP/2               |
| `#[is_http3_version]`             | HTTP/3               |
| `#[is_http1_1_or_higher_version]` | HTTP/1.1 and later  |
| `#[is_http_version]`               | Known HTTP version; does not check the `Upgrade` header |
| `#[is_unknown_version]`           | Unrecognized HTTP version |

## Standard HTTP Request Filtering

`#[is_http_version]` only checks `RequestVersion::is_http()`, that is, whether the version is a known HTTP version. It does not check the `Upgrade` header, so WebSocket, h2c, or TLS upgrade requests over HTTP/1.1 may still pass:

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/http-only")]
struct HttpOnly;

impl ServerHook for HttpOnly {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_http_version]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

> [!tip]
>
> `#[is_http_version]` **accepts no arguments**; it only checks for known HTTP versions and does not exclude protocol-upgrade requests. Use the `is_*_upgrade_type` macros when upgrade types must be matched.