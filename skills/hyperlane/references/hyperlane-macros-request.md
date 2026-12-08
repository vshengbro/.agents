> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides attribute macros for extracting request data in route handlers without manually calling `ctx.get_request()`.

## Request Body Extraction

### Raw Request Body

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/body")]
struct BodyRoute;

impl ServerHook for BodyRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[request_body(body)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // body can be used as &RequestBody (&Vec<u8>)
        Status::Continue
    }
}
```

Multiple-parameter extraction is supported:

```rust
#[request_body(body1, body2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### JSON Request Body (Panics on Parse Failure)

```rust
use serde::{Deserialize, Serialize};

#[derive(Clone, Debug, Deserialize, Serialize)]
struct User {
    name: String,
    age: u32,
}

#[route("/json")]
struct JsonRoute;

impl ServerHook for JsonRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[request_body_json(user: User)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // user can be used directly and has type User
        Status::Continue
    }
}
```

Multiple parameters are supported:

```rust
#[request_body_json(user: User, config: Config)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### JSON Request Body (Fallible Form, Returns Result)

```rust
#[request_body_json_result(user: User)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // user has type Result<User, serde_json::Error>
    if let Ok(user_data) = user {
        // Use user_data
    }
    Status::Continue
}
```

> [!warning]
>
> `#[request_body_json]` panics on parse failure; `#[request_body_json_result]` returns a `Result` so the developer can handle the error.

## Request Header Extraction

### Panicking Extraction

```rust
#[route("/header")]
struct HeaderRoute;

impl ServerHook for HeaderRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[request_header(HOST => host_value)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // host_value has type RequestHeadersValueItem
        Status::Continue
    }
}
```

### Fallible Extraction (Returns Option)

```rust
#[try_get_request_header(HOST => host_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // host_value has type Option<RequestHeadersValueItem>
    if let Some(host) = host_value {
        // Use host
    }
    Status::Continue
}
```

> [!tip]
>
> Request-header keys use framework constants (such as `HOST` and `CONTENT_TYPE`) or string literals (such as `"X-Custom-Header"`).

### Get All Request Headers

```rust
#[request_headers(headers)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // headers has type &RequestHeaders
    Status::Continue
}
```

Multiple parameters are supported:

```rust
#[request_headers(h1, h2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Query Parameter Extraction

### Panicking Extraction

```rust
#[request_query("key" => query_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // query_value has type RequestQuerysValue
    Status::Continue
}
```

### Fallible Extraction (Returns Option)

```rust
#[try_get_request_query("key" => query_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // query_value has type Option<RequestQuerysValue>
    Status::Continue
}
```

### Get All Query Parameters

```rust
#[request_querys(querys)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // querys has type &RequestQuerys
    Status::Continue
}
```

Multiple parameters are supported:

```rust
#[request_querys(q1, q2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Request Path Extraction

```rust
#[request_path(path)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // path has type &RequestPath (&String)
    Status::Continue
}
```

## Request Version Extraction

```rust
#[request_version(version)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // version has type &RequestVersion (&HttpVersion)
    Status::Continue
}
```

## Cookie Extraction

### Panicking Extraction

```rust
#[request_cookie("session_id" => session)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // session has type String
    Status::Continue
}
```

### Fallible Extraction (Returns Option)

```rust
#[try_get_request_cookie("session_id" => session)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // session has type Option<String>
    Status::Continue
}
```

### Get All Cookies

`#[request_cookies]` calls `Request::get_cookies()` and returns `HashMapXxHash3_64<String, String>`; it panics when the `Cookie` request header is missing. Use `Request::try_get_cookies()` in recoverable scenarios.

```rust
#[request_cookies(cookie_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // cookie_value has type HashMapXxHash3_64<String, String>
    Status::Continue
}
```

Multiple parameters are supported:

```rust
#[request_cookies(c1, c2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```