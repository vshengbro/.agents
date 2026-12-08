> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane` provides complete `Cookie` handling for `Cookie` operations in requests and responses.

## Request Cookie Operations

### Get All Request Cookies

```rust
// Try to get all request cookies
let cookies: Option<HashMapXxHash3_64<String, String>> = ctx.get_request().try_get_cookies();
// Get all request cookies (panics if unavailable)
let cookies: HashMapXxHash3_64<String, String> = ctx.get_request().get_cookies();
```

### Get a Specific Request Cookie

```rust
// Try to get a specific request cookie
let cookie_value: Option<String> = ctx.get_request().try_get_cookie("session_id");
// Borrow the cookie value without allocation
let cookie_ref: Option<&str> = ctx.get_request().try_get_cookie_ref("session_id");
// Get a specific request cookie (panics if unavailable)
let cookie_value: String = ctx.get_request().get_cookie("session_id");
```

> [!tip]
>
> `Cookie` names are usually custom, so use string literals. For standard header operations, framework constants are recommended.

Parse a single `Cookie` header directly and borrow its value:

```rust
let value: Option<&str> = Cookie::find_value("session_id=abc123; theme=dark", "session_id");
```

Scan multiple names at once; results follow the order of `target_names`:

```rust
let values: [Option<&str>; 2] =
    Cookie::find_values("session_id=abc123; theme=dark", ["session_id", "theme"]);
```

`find_value` / `find_values` do not allocate a map, skip invalid names and control-byte values, and retain the first valid match. `Cookie::parse` returns a deduplicated `HashMapXxHash3_64<String, String>`; use it when all cookies are needed or errors must be handled recoverably.

Verification: names and signatures were checked against this source baseline. Examples were not recompiled during this reconciliation; browser cookie policy remains untested.

## Response Cookie Operations

### Set Response Cookies

#### Set Directly with a String

```rust
ctx.get_mut_response().set_header(SET_COOKIE, "session_id=abc123; Path=/; HttpOnly");
```

#### Build with CookieBuilder

```rust
let cookie_value: String = CookieBuilder::new("session_id", "abc123")
    .set_path("/")
    .http_only()
    .build();
ctx.get_mut_response().set_header(SET_COOKIE, &cookie_value);
```

### Set Multiple Cookies

```rust
let session_cookie: String = CookieBuilder::new("session_id", "abc123")
    .set_max_age(3600)
    .set_path("/")
    .http_only()
    .secure()
    .build();

let pref_cookie: String = CookieBuilder::new("user_pref", "dark_mode")
    .set_max_age(86400)
    .set_path("/")
    .build();

ctx.get_mut_response()
    .add_header(SET_COOKIE, &session_cookie)
    .add_header(SET_COOKIE, &pref_cookie);
```

## Attribute Macro Forms

> [!tip]
>
> Use the `#[request_cookie]` or `#[try_get_request_cookie]` attribute macro to extract request cookies.

### Get a Specific Cookie (Fallible Form)

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/cookie")]
struct CookieRoute;

impl ServerHook for CookieRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body(&format!("Session cookie: {session_cookie1_option:?}, {session_cookie2_option:?}"))]
    #[try_get_request_cookie("test1" => session_cookie1_option, "test2" => session_cookie2_option)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### Get a Specific Cookie (Panicking Form)

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/cookie")]
struct CookieRoute;

impl ServerHook for CookieRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body(&format!("Session cookie: {session_cookie1}, {session_cookie2}"))]
    #[request_cookie("test1" => session_cookie1, "test2" => session_cookie2)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### Get All Cookies

> [!tip]
>
> The `#[request_cookies]` attribute macro gets all cookies and returns `HashMapXxHash3_64<String, String>`. It calls `Request::get_cookies()` and panics when the `Cookie` request header is missing; use `Request::try_get_cookies()` in recoverable scenarios.

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/cookies")]
struct CookiesRoute;

impl ServerHook for CookiesRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[request_cookies(cookie_value)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // cookie_value is available as HashMapXxHash3_64<String, String>
        Status::Continue
    }
}
```

## CookieBuilder Methods

### Basic Construction

```rust
let cookie: String = CookieBuilder::new("name", "value").build();
```

`build()` returns an empty string when the name, value, or attributes are invalid; call `try_build() -> Result<String, CookieError>` when the specific error must be distinguished. Invalid names, control bytes, `;` / `,` / quotes / backslashes in values, and control bytes or `;` in attributes are rejected.

### Set Attributes

```rust
let cookie: String = CookieBuilder::new("session", "token123")
    .set_expires("Wed, 21 Oct 2025 07:28:00 GMT")
    .set_domain("example.com")
    .set_same_site("Strict")
    .set_max_age(3600)
    .set_path("/")
    .secure()
    .http_only()
    .build();
```

### Parse an Existing Cookie

```rust
let cookie_builder: CookieBuilder = CookieBuilder::parse("name=value; Path=/; HttpOnly");
let rebuilt_cookie: String = cookie_builder.build();
```

## Basic Usage Examples

### Session Management

```rust
// Set the cookie in the response
let session_cookie: String = CookieBuilder::new("session", "token123")
    .set_max_age(3600)
    .http_only()
    .secure()
    .build();
ctx.get_mut_response().set_header(SET_COOKIE, &session_cookie);
// Read the cookie from the request
if let Some(session) = ctx.get_request().try_get_cookie("session") {}
```

### Clear Cookies

```rust
let clear_cookie: String = CookieBuilder::new("session", "")
    .set_max_age(0)
    .build();
ctx.get_mut_response().set_header(SET_COOKIE, &clear_cookie);
```