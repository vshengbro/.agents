> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.


> [!warning]
>
> **HEAD-aware sending:** prefer `ctx.try_send_response(stream).await` or
> `ctx.build_response()`. They use the original wire method, so middleware
> rewrites do not turn HEAD into a body response. HEAD sends no body, but a
> nonempty, non-SSE, unencoded representation may generate `Content-Length`.
> `Response::build()` / `build_into()` also omit bodies for `1xx`, `204`, `205`,
> and `304`. No-argument `#[send]` / `#[try_send]` call
> `ctx.try_send_response(stream)`; explicit-argument forms send the expression
> verbatim. See [Wire behaviour](wire-behaviour.md).

> [!tip]
>
> `Response` defaults to `Http1_1` and status code `200`. `ctx.get_response()` returns the current response state; `ctx.get_mut_response()` is used to modify it. `build()` / `build_into()` or the send methods serialize it into wire bytes. Reuse a destination with `build_into` / `build_head_into`; these append without copying generated default framing headers back into the response, unlike `build` / `build_head`.

> [!tip]
>
> `Context` exposes `get_response()` / `get_mut_response()` and generated response-field accessors; it does not flatten child methods such as `get_status_code` onto `Context`. Use `ctx.get_response().get_status_code()` and `ctx.get_mut_response().set_status_code(...)`. `build()` / `build_into()` or the send methods serialize the response to wire bytes.

### Get the Response

#### Get `response`

```rust
let response: &Response = ctx.get_response();
```

#### Get the Response Version

```rust
let version: &ResponseVersion = ctx.get_response().get_version();
```

#### Get the Response Status Code

```rust
let status_code: ResponseStatusCode = ctx.get_response().get_status_code();
```

#### Get the Response Reason Phrase

```rust
let reason_phrase: &ResponseReasonPhrase = ctx.get_response().get_reason_phrase();
```

#### Get All Response Headers

```rust
let headers: &ResponseHeaders = ctx.get_response().get_headers();
```

#### Get a Response Header

```rust
// Try to get the response header
let value: Option<ResponseHeadersValue> = ctx.get_response().try_get_header(CONTENT_TYPE);
// Get the response header (panics if unavailable)
let value: ResponseHeadersValue = ctx.get_response().get_header(CONTENT_TYPE);
```

#### Get the First Response-Header Value

```rust
// Try to get the first response-header value
let header_value: Option<ResponseHeadersValueItem> = ctx.get_response().try_get_header_front(CONTENT_TYPE);
// Get the first response-header value (panics if unavailable)
let header_value: ResponseHeadersValueItem = ctx.get_response().get_header_front(CONTENT_TYPE);
```

#### Get the Last Response-Header Value

```rust
// Try to get the last response-header value
let header_value: Option<ResponseHeadersValueItem> = ctx.get_response().try_get_header_back(CONTENT_TYPE);
// Get the last response-header value (panics if unavailable)
let header_value: ResponseHeadersValueItem = ctx.get_response().get_header_back(CONTENT_TYPE);
```

#### Check Whether a Specific Response Header Exists

```rust
let has_header: bool = ctx.get_response().has_header(CONTENT_TYPE);
```

#### Check Whether a Response Header Contains a Specific Value

```rust
let has_value: bool = ctx.get_response().has_header_value(CONTENT_TYPE, APPLICATION_JSON);
```

#### Get the Number of Response Headers

```rust
let headers_count: usize = ctx.get_response().get_headers_size();
```

#### Get the Number of Response-Header Values

```rust
// Try to get the number of response-header values
let header_count: Option<usize> = ctx.get_response().try_get_header_size(CONTENT_TYPE);
// Get the number of response-header values (panics if unavailable)
let header_count: usize = ctx.get_response().get_header_size(CONTENT_TYPE);
```

#### Get the Total Number of Response-Header Values

```rust
let total_values: usize = ctx.get_response().get_headers_values_size();
```

#### Get the Response Body

```rust
let body: &ResponseBody = ctx.get_response().get_body();
```

#### Get the Response Body as a `string`

```rust
let body: String = ctx.get_response().get_body_string();
```

#### Get the Response Body as `json`

```rust
// Deserialize the response body
let body: Result<T, serde_json::Error> = ctx.get_response().try_get_body_json::<T>();
// Deserialize the response body (panics on deserialization failure)
let body: T = ctx.get_response().get_body_json::<T>();
```

### Set the Response

#### Set `response`

```rust
ctx.set_response(Response::default());
```

#### Set the Response Version

```rust
ctx.get_mut_response().set_version(HttpVersion::Http1_1);
```

#### Set the Response Status Code

```rust
ctx.get_mut_response().set_status_code(200);
```

#### Set the Response Reason Phrase

```rust
ctx.get_mut_response().set_reason_phrase("OK");
```

#### Set the Response Body

```rust
ctx.get_mut_response().set_body("Hello World");
```

#### Set (Add) Response Headers

> [!tip]
>
> `hyperlane` does not normalize the case of response-header `key` values; framework-defined constants are recommended.

```rust
ctx.get_mut_response().add_header(SERVER, "hyperlane");
```

#### Set (Replace) Response Headers

```rust
ctx.get_mut_response().set_header(CONTENT_TYPE, APPLICATION_JSON);
```

#### Set (Replace) Response Headers in Bulk

```rust
ctx.get_mut_response()
    .set_headers_batch(&[(CONTENT_TYPE, APPLICATION_JSON), (SERVER, HYPERLANE)]);
```

#### Remove Response Headers

```rust
ctx.get_mut_response().remove_header(CONTENT_TYPE);
```

#### Remove a Specific Response-Header Value

```rust
ctx.get_mut_response().remove_header_value(CONTENT_TYPE, APPLICATION_JSON);
```

#### Clear All Response Headers

```rust
ctx.get_mut_response().clear_headers();
```

## Attribute Macro Forms

> [!tip]
>
> `hyperlane` provides attribute macros that simplify response configuration and can automatically set response fields on a `handle` method.

### Set the Response Status Code

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/response_status_code")]
struct ResponseStatusCodeRoute;

impl ServerHook for ResponseStatusCodeRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_status_code(200)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### Set the Response Version

```rust
#[response_version(HttpVersion::Http1_1)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Set the Response Reason Phrase

```rust
#[response_reason_phrase("OK")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Set Response Headers

> [!tip]
>
> The `#[response_header]` attribute macro supports two syntaxes:
>
> - `KEY => VALUE`: replace (set) operation, replacing values for same-named response headers.
> - `KEY, VALUE`: add operation, preserving existing values for same-named response headers.

#### Replace Response Headers (set Operation)

```rust
#[response_header(SERVER => HYPERLANE)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

#### Add Response Headers (add Operation)

```rust
#[response_header(SET_COOKIE, "session_id=abc123")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Set the Response Body

```rust
#[response_body("Hello World")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Clear All Response Headers

```rust
#[clear_response_headers]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Convert to a String

#### Via `to_string`

> [!tip]
>
> Returns the complete raw struct string representation.

```rust
ctx.get_response().to_string();
```