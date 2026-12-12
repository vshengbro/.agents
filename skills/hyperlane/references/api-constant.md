# http-constant public API

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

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

## Declaration index

These links list all 8,986 constant declarations by source file. Import names directly from `http_constant` or `hyperlane`; the file groups are private. `OK` is a reason phrase. Get the numeric code with `HttpStatus::Ok.code()`.

| `http_constant` | `pub const` | API |
| --- | ---: | --- |
| [`body`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/body/const.rs) | 1 | `BODY` |
| [`common`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/common/const.rs) | 6305 | `SPACE`, `MB_944`, `PB_1024` |
| [`content_type_value`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/content_type_value/const.rs) | 784 | `APPLICATION_VND_LOTUS_1_2_3`, `APPLICATION_VND_MSEQ`, `APPLICATION_X_NDJSON` |
| [`file_extension`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/file_extension/const.rs) | 1060 | `FILE_EXTENSION_123`, `FILE_EXTENSION_NNW`, `FILE_EXTENSION_CJ` |
| [`header_key`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/header_key/const.rs) | 132 | `HEADERS`, `REFERRER_POLICY`, `IF_RANGE` |
| [`header_value`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/header_value/const.rs) | 262 | `BASIC`, `NO_REFERRER`, `COOKIE_SAME_SITE_ATTRIBUTE_LOWERCASE` |
| [`http2`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/http2/const.rs) | 11 | `CONNECTION_PREFACE`, `SETTINGS_MAX_FRAME_SIZE`, `STATIC_TABLE` |
| [`http_status`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/http_status/const.rs) | 127 | `STATUS_CODE`, `NETWORK_AUTHENTICATION_REQUIRED`, `STATUS_CODE_500` |
| [`http_version`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/http_version/const.rs) | 11 | `VERSION`, `HTTP_VERSION_1_1`, `EMPTY_HTTP_VERSION` |
| [`method`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/method/const.rs) | 216 | `METHOD`, `PUT_OPTIONS_TRACE`, `ALL_METHODS` |
| [`path`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/path/const.rs) | 1 | `PATH` |
| [`protocol`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/protocol/const.rs) | 40 | `HTTP_LOWERCASE`, `WS_UPPERCASE`, `EMPTY_PROTOCOL` |
| [`query`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/query/const.rs) | 1 | `QUERYS` |
| [`session`](https://github.com/hyperlane-dev/hyperlane/blob/2748202b1b32b42730b1be121cf45ae4b7aa44d3/constant/src/session/const.rs) | 35 | `SESSION_COOKIE_NAME`, `SESSION_STATE_INVALID`, `SESSION_CONCURRENT_ACCESS_LIMIT` |
