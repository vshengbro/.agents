# http-constant public API

> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.

Source: `constant/src/`. Crate name: `http-constant`. The crate root glob-re-exports the public items from its private constant modules; the `hyperlane` facade also re-exports those items through `hyperlane-core` / `http-type`.

## Modules

`body`, `common`, `content_type_value`, `file_extension`, `header_key`, `header_value`, `http2`, `http_status`, `http_version`, `method`, `path`, `protocol`, `query`, and `session`.

## Usage

Use the constant names directly. There is no public `hyperlane::http_constant` module path, and names such as `HEADER_CONTENT_TYPE` / `STATUS_200` do not exist at this baseline.

```rust
use hyperlane::{CONTENT_TYPE, GET, HOST, HTTP_VERSION_1_1, POST, HttpStatus};

let content_type: &str = CONTENT_TYPE;
let host: &str = HOST;
let get: &str = GET;
let post: &str = POST;
let version: &str = HTTP_VERSION_1_1;
let ok_status: usize = HttpStatus::Ok.code();
```

Status constants such as `OK` and `NOT_FOUND` are reason phrases (`&str`), not numeric status codes. Use `HttpStatus::<Variant>.code()` for numeric codes.
