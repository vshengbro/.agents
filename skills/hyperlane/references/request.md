> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `Context` exposes `get_request()` / `get_mut_request()` and generated request-field accessors; it does not flatten child methods such as `get_method` onto `Context`. Read or mutate through `ctx.get_request().get_method()` / `ctx.get_mut_request().set_method(...)`. The pipeline resets request state between keep-alive requests.

## Getting Request Information

#### Get `request`

```rust
let request: &Request = ctx.get_request();
```

#### Get `method`

```rust
let method: &RequestMethod = ctx.get_request().get_method();
```

#### Get `host`

```rust
let host: &RequestHost = ctx.get_request().get_host();
```

#### Get `path`

```rust
let path: &RequestPath = ctx.get_request().get_path();
```

#### Get `version`

```rust
let version: &RequestVersion = ctx.get_request().get_version();
```

#### Get `querys`

```rust
let querys: &RequestQuerys = ctx.get_request().get_querys();
```

#### Get a Specific Query Parameter

```rust
// Try to get the query parameter
let query_value: Option<RequestQuerysValue> = ctx.get_request().try_get_query("key");
// Get the query parameter (panics if unavailable)
let query_value: RequestQuerysValue = ctx.get_request().get_query("key");
```

#### Get `header`

> [!tip]
>
> `hyperlane` normalizes request-header `key` values to lowercase; framework-defined constants are recommended. Names up to 64 bytes are lowercased into a stack buffer. For longer names, the current parser detects uppercase only after byte 64, so mixed-case uppercase within the first 64 bytes can be inserted unchanged; the client response parser has the same edge case. Use lowercase constants and do not assume every long mixed-case name is normalized.

```rust
// Try to get the request header
let header: Option<RequestHeadersValue> = ctx.get_request().try_get_header(CONTENT_TYPE);
// Get the request header (panics if unavailable)
let header: RequestHeadersValue = ctx.get_request().get_header(CONTENT_TYPE);
```

#### Get `headers`

```rust
let headers: &RequestHeaders = ctx.get_request().get_headers();
```

#### Get the First Request-Header Value

```rust
// Try to get the first request-header value
let header_value: Option<RequestHeadersValueItem> = ctx.get_request().try_get_header_front(CONTENT_TYPE);
// Get the first request-header value (panics if unavailable)
let header_value: RequestHeadersValueItem = ctx.get_request().get_header_front(CONTENT_TYPE);
```

#### Get the Last Request-Header Value

```rust
// Try to get the last request-header value
let header_value: Option<RequestHeadersValueItem> = ctx.get_request().try_get_header_back(ACCEPT);
// Get the last request-header value (panics if unavailable)
let header_value: RequestHeadersValueItem = ctx.get_request().get_header_back(ACCEPT);
```

#### Get the Number of Request-Header Values

```rust
// Try to get the number of request-header values
let header_count: Option<usize> = ctx.get_request().try_get_header_size(ACCEPT_ENCODING);
// Get the number of request-header values (panics if unavailable)
let header_count: usize = ctx.get_request().get_header_size(ACCEPT_ENCODING);
```

#### Get the Total Number of Request-Header Values

```rust
let total_values: usize = ctx.get_request().get_headers_values_size();
```

#### Get the Number of Request Headers

```rust
let headers_count: usize = ctx.get_request().get_headers_size();
```

#### Check Whether a Specific Request Header Exists

```rust
let has_header: bool = ctx.get_request().has_header(CONTENT_TYPE);
```

#### Check Whether a Request Header Contains a Specific Value

```rust
let has_value: bool = ctx.get_request().has_header_value(CONTENT_TYPE, APPLICATION_JSON);
```

#### Get the Request Body

```rust
let body: &RequestBody = ctx.get_request().get_body();
```

#### Get the Request Body as a `string`

```rust
let body: String = ctx.get_request().get_body_string();
```

#### Get the Request Body as `json`

```rust
// Deserialize the request body
let body: Result<T, serde_json::Error> = ctx.get_request().try_get_body_json::<T>();
// Deserialize the request body (panics on deserialization failure)
let body: T = ctx.get_request().get_body_json::<T>();
```

#### Get the Request Upgrade Type

```rust
let upgrade_type: UpgradeType = ctx.get_request().get_upgrade_type();
```

#### Check for a WebSocket Upgrade

```rust
let is_ws: bool = ctx.get_request().is_ws_upgrade_type();
```

## Attribute Macro Forms

> [!tip]
>
> `hyperlane` provides attribute macros that simplify request-information extraction and can automatically extract request data on a `handle` method.

### Get the Request Body

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/request_body")]
struct RequestBodyRoute;

impl ServerHook for RequestBodyRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[request_body(body)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // body is available as &RequestBody (&Vec<u8>)
        Status::Continue
    }
}
```

### Get the Request Body as JSON

```rust
#[request_body_json(body: TestData)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // body is available as the deserialized type
    Status::Continue
}
```

### Get the Request Body as JSON Safely (Returns Result)

```rust
#[request_body_json_result(body: TestData)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // body is available as Result<T, serde_json::Error>
    Status::Continue
}
```

### Get Request Headers

```rust
#[request_header(HOST => host_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // host_value is available
    Status::Continue
}
```

### Get Request Headers Safely (Returns Option)

```rust
#[try_get_request_header(HOST => host_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // host_value is available as Option<RequestHeadersValueItem>
    Status::Continue
}
```

### Get All Request Headers

```rust
#[request_headers(headers)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // headers is available as &RequestHeaders
    Status::Continue
}
```

### Get Query Parameters

```rust
#[request_query("key" => query_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // query_value is available
    Status::Continue
}
```

### Get Query Parameters Safely (Returns Option)

```rust
#[try_get_request_query("key" => query_value)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // query_value is available as Option<RequestQuerysValue>
    Status::Continue
}
```

### Get All Query Parameters

```rust
#[request_querys(querys)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // querys is available as &RequestQuerys
    Status::Continue
}
```

### Get the Request Path

```rust
#[request_path(path)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // path is available as &RequestPath (&String)
    Status::Continue
}
```

### Get the Request Version

```rust
#[request_version(version)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // version is available as &RequestVersion (&HttpVersion)
    Status::Continue
}
```

### Using the try_get_http_request Attribute Macro

> [!tip]
>
> The `#[try_get_http_request]` attribute macro keeps reading HTTP requests until a read fails or the connection closes. The no-variable form fills the current request in place; the variable form binds a variable for each request. The macro includes the final `Status::Continue`.

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/try_get_http_request")]
struct TryGetHttpRequestRoute;

impl ServerHook for TryGetHttpRequestRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[try_get_http_request]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    }
}
```

## Request Method Filtering

> [!tip]
>
> `hyperlane` provides request-method filter attribute macros; `handle` executes only for matching request methods.
> A mismatch returns `Status::Continue` immediately and skips the current route.

### Single-Method Filtering

```rust
#[is_get_method]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Only GET requests will reach here
    Status::Continue
}
```

Supported method-filter macros: `#[is_get_method]`, `#[is_post_method]`, `#[is_put_method]`, `#[is_delete_method]`, `#[is_patch_method]`, `#[is_head_method]`, `#[is_options_method]`, `#[is_connect_method]`, `#[is_trace_method]`, `#[is_unknown_method]`

### Multi-Method Filtering

> [!tip]
>
> Use `#[methods]` to match multiple request methods at once, with method names written as lowercase identifiers.

```rust
#[methods(get, post)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Only GET or POST requests will reach here
    Status::Continue
}
```

## Request Version Filtering

> [!tip]
>
> `hyperlane` provides HTTP-version filter attribute macros; `handle` executes only for matching versions.

```rust
#[is_http1_1_version]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Only HTTP/1.1 requests will reach here
    Status::Continue
}
```

Supported version-filter macros: `#[is_http0_9_version]`, `#[is_http1_0_version]`, `#[is_http1_1_version]`, `#[is_http2_version]`, `#[is_http3_version]`, `#[is_http1_1_or_higher_version]`, `#[is_unknown_version]`

## Standard HTTP Filtering

> [!tip]
>
> `#[is_http_version]` only checks `RequestVersion::is_http()` (known HTTP versions); it does not inspect the `Upgrade` header or exclude WebSocket, h2c, or TLS upgrades. Use the `is_*_upgrade_type` macros below when upgrade-type filtering is required.

```rust
#[is_http_version]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Known HTTP version only; Upgrade headers are not examined
    Status::Continue
}
```

## Protocol Upgrade Type Filtering

> [!tip]
>
> `hyperlane` provides protocol-upgrade type filter attribute macros.

```rust
#[is_ws_upgrade_type]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Only WebSocket upgrade requests will reach here
    Status::Continue
}
```

Supported upgrade-type filter macros: `#[is_ws_upgrade_type]`, `#[is_h2c_upgrade_type]`, `#[is_tls_upgrade_type]`, `#[is_unknown_upgrade_type]`

## Converting to a String

#### Via `to_string`

> [!tip]
>
> Returns the complete raw struct string representation.

```rust
ctx.get_request().to_string();
```