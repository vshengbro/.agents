# hyperlane-macros complete proc_macro signatures (80)

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

Source: `macros/src/lib.rs`; 80 public proc macros at this baseline: 79 attribute/function-like macros and the `OpenApiSchema` derive.

No-argument `#[try_send]` expands to:

```rust
let _: Result<(), ResponseError> = ctx.try_send_response(stream).await;
```

The `Result` is discarded. No-argument `#[send]` expands to:

```rust
let _: () = ctx.try_send_response(stream).await.unwrap();
```

It panics on the first send failure; there is no NUL-byte retry. With an attribute argument, `#[try_send(expr)]` discards `stream.try_send(expr).await`'s result and `#[send(expr)]` calls `stream.send(expr).await`; the expression is sent verbatim and is not made HEAD-aware. See [Wire behaviour](wire-behaviour.md).

`#[try_get_http_request]` loops until `try_fill_http_request` fails. Without a variable it fills the current context request in place; with a variable it clones each parsed request into the context. `#[try_get_websocket_request]` likewise loops and stores each payload in the request body. Both macros append the final `Status::Continue`; decorated function bodies must not end with an unsemicolonized tail expression. `#[closed]` injects `stream.set_closed(true)` at function entry; it is not a closed-event hook.

Direct `#[try_flush]` and `#[flush]` are registered with `Position::Prologue`, so they run at function entry rather than after the body. Use `#[epilogue_macros(try_send, flush)]` when bytes must be sent before flushing. `prologue_macros` places every listed injection before the body; `epilogue_macros` places them after the body and executes simple injected statements in list order.

Macros require stream/context parameters named or positionally compatible with `&mut Stream` and `&mut Context`; do not replace them with `_` when using generated code. The facade re-exports the macros, so `use hyperlane::*` is sufficient; `use hyperlane_macros::*` is an alternative, not an additional requirement.

`expr_to_isize` accepts negative integer literals and string forms, so `#[request_middleware(-120)]` and `#[request_middleware("-120")]` produce the same order.

## Full list

| proc_macro | kind | signature |
|---|---|---|
| `try_get_websocket_request` | `#[proc_macro_attribute]` | `pub fn try_get_websocket_request(attr: TokenStream, item: TokenStream)` |
| `try_get_http_request` | `#[proc_macro_attribute]` | `pub fn try_get_http_request(attr: TokenStream, item: TokenStream)` |
| `is_get_method` | `#[proc_macro_attribute]` | `pub fn is_get_method(_attr: TokenStream, item: TokenStream)` |
| `is_post_method` | `#[proc_macro_attribute]` | `pub fn is_post_method(_attr: TokenStream, item: TokenStream)` |
| `is_put_method` | `#[proc_macro_attribute]` | `pub fn is_put_method(_attr: TokenStream, item: TokenStream)` |
| `is_delete_method` | `#[proc_macro_attribute]` | `pub fn is_delete_method(_attr: TokenStream, item: TokenStream)` |
| `is_patch_method` | `#[proc_macro_attribute]` | `pub fn is_patch_method(_attr: TokenStream, item: TokenStream)` |
| `is_head_method` | `#[proc_macro_attribute]` | `pub fn is_head_method(_attr: TokenStream, item: TokenStream)` |
| `is_options_method` | `#[proc_macro_attribute]` | `pub fn is_options_method(_attr: TokenStream, item: TokenStream)` |
| `is_connect_method` | `#[proc_macro_attribute]` | `pub fn is_connect_method(_attr: TokenStream, item: TokenStream)` |
| `is_trace_method` | `#[proc_macro_attribute]` | `pub fn is_trace_method(_attr: TokenStream, item: TokenStream)` |
| `is_unknown_method` | `#[proc_macro_attribute]` | `pub fn is_unknown_method(_attr: TokenStream, item: TokenStream)` |
| `methods` | `#[proc_macro_attribute]` | `pub fn methods(attr: TokenStream, item: TokenStream)` |
| `is_http0_9_version` | `#[proc_macro_attribute]` | `pub fn is_http0_9_version(_attr: TokenStream, item: TokenStream)` |
| `is_http1_0_version` | `#[proc_macro_attribute]` | `pub fn is_http1_0_version(_attr: TokenStream, item: TokenStream)` |
| `is_http1_1_version` | `#[proc_macro_attribute]` | `pub fn is_http1_1_version(_attr: TokenStream, item: TokenStream)` |
| `is_http2_version` | `#[proc_macro_attribute]` | `pub fn is_http2_version(_attr: TokenStream, item: TokenStream)` |
| `is_http3_version` | `#[proc_macro_attribute]` | `pub fn is_http3_version(_attr: TokenStream, item: TokenStream)` |
| `is_http1_1_or_higher_version` | `#[proc_macro_attribute]` | `pub fn is_http1_1_or_higher_version(_attr: TokenStream, item: TokenStream)` |
| `is_http_version` | `#[proc_macro_attribute]` | `pub fn is_http_version(_attr: TokenStream, item: TokenStream)` |
| `is_unknown_version` | `#[proc_macro_attribute]` | `pub fn is_unknown_version(_attr: TokenStream, item: TokenStream)` |
| `is_ws_upgrade_type` | `#[proc_macro_attribute]` | `pub fn is_ws_upgrade_type(_attr: TokenStream, item: TokenStream)` |
| `is_h2c_upgrade_type` | `#[proc_macro_attribute]` | `pub fn is_h2c_upgrade_type(_attr: TokenStream, item: TokenStream)` |
| `is_tls_upgrade_type` | `#[proc_macro_attribute]` | `pub fn is_tls_upgrade_type(_attr: TokenStream, item: TokenStream)` |
| `is_unknown_upgrade_type` | `#[proc_macro_attribute]` | `pub fn is_unknown_upgrade_type(_attr: TokenStream, item: TokenStream)` |
| `response_status_code` | `#[proc_macro_attribute]` | `pub fn response_status_code(attr: TokenStream, item: TokenStream)` |
| `response_reason_phrase` | `#[proc_macro_attribute]` | `pub fn response_reason_phrase(attr: TokenStream, item: TokenStream)` |
| `response_header` | `#[proc_macro_attribute]` | `pub fn response_header(attr: TokenStream, item: TokenStream)` |
| `response_body` | `#[proc_macro_attribute]` | `pub fn response_body(attr: TokenStream, item: TokenStream)` |
| `clear_response_headers` | `#[proc_macro_attribute]` | `pub fn clear_response_headers(_attr: TokenStream, item: TokenStream)` |
| `response_version` | `#[proc_macro_attribute]` | `pub fn response_version(attr: TokenStream, item: TokenStream)` |
| `closed` | `#[proc_macro_attribute]` | `pub fn closed(_attr: TokenStream, item: TokenStream)` |
| `filter` | `#[proc_macro_attribute]` | `pub fn filter(attr: TokenStream, item: TokenStream)` |
| `reject` | `#[proc_macro_attribute]` | `pub fn reject(attr: TokenStream, item: TokenStream)` |
| `host` | `#[proc_macro_attribute]` | `pub fn host(attr: TokenStream, item: TokenStream)` |
| `reject_host` | `#[proc_macro_attribute]` | `pub fn reject_host(attr: TokenStream, item: TokenStream)` |
| `referer` | `#[proc_macro_attribute]` | `pub fn referer(attr: TokenStream, item: TokenStream)` |
| `reject_referer` | `#[proc_macro_attribute]` | `pub fn reject_referer(attr: TokenStream, item: TokenStream)` |
| `prologue_hooks` | `#[proc_macro_attribute]` | `pub fn prologue_hooks(attr: TokenStream, item: TokenStream)` |
| `epilogue_hooks` | `#[proc_macro_attribute]` | `pub fn epilogue_hooks(attr: TokenStream, item: TokenStream)` |
| `request_body` | `#[proc_macro_attribute]` | `pub fn request_body(attr: TokenStream, item: TokenStream)` |
| `request_body_json_result` | `#[proc_macro_attribute]` | `pub fn request_body_json_result(attr: TokenStream, item: TokenStream)` |
| `request_body_json` | `#[proc_macro_attribute]` | `pub fn request_body_json(attr: TokenStream, item: TokenStream)` |
| `try_get_attribute` | `#[proc_macro_attribute]` | `pub fn try_get_attribute(attr: TokenStream, item: TokenStream)` |
| `attribute` | `#[proc_macro_attribute]` | `pub fn attribute(attr: TokenStream, item: TokenStream)` |
| `attributes` | `#[proc_macro_attribute]` | `pub fn attributes(attr: TokenStream, item: TokenStream)` |
| `try_get_task_panic_data` | `#[proc_macro_attribute]` | `pub fn try_get_task_panic_data(attr: TokenStream, item: TokenStream)` |
| `task_panic_data` | `#[proc_macro_attribute]` | `pub fn task_panic_data(attr: TokenStream, item: TokenStream)` |
| `try_get_request_error_data` | `#[proc_macro_attribute]` | `pub fn try_get_request_error_data(attr: TokenStream, item: TokenStream)` |
| `request_error_data` | `#[proc_macro_attribute]` | `pub fn request_error_data(attr: TokenStream, item: TokenStream)` |
| `try_get_route_param` | `#[proc_macro_attribute]` | `pub fn try_get_route_param(attr: TokenStream, item: TokenStream)` |
| `route_param` | `#[proc_macro_attribute]` | `pub fn route_param(attr: TokenStream, item: TokenStream)` |
| `route_params` | `#[proc_macro_attribute]` | `pub fn route_params(attr: TokenStream, item: TokenStream)` |
| `try_get_request_query` | `#[proc_macro_attribute]` | `pub fn try_get_request_query(attr: TokenStream, item: TokenStream)` |
| `request_query` | `#[proc_macro_attribute]` | `pub fn request_query(attr: TokenStream, item: TokenStream)` |
| `request_querys` | `#[proc_macro_attribute]` | `pub fn request_querys(attr: TokenStream, item: TokenStream)` |
| `try_get_request_header` | `#[proc_macro_attribute]` | `pub fn try_get_request_header(attr: TokenStream, item: TokenStream)` |
| `request_header` | `#[proc_macro_attribute]` | `pub fn request_header(attr: TokenStream, item: TokenStream)` |
| `request_headers` | `#[proc_macro_attribute]` | `pub fn request_headers(attr: TokenStream, item: TokenStream)` |
| `try_get_request_cookie` | `#[proc_macro_attribute]` | `pub fn try_get_request_cookie(attr: TokenStream, item: TokenStream)` |
| `request_cookie` | `#[proc_macro_attribute]` | `pub fn request_cookie(attr: TokenStream, item: TokenStream)` |
| `request_cookies` | `#[proc_macro_attribute]` | `pub fn request_cookies(attr: TokenStream, item: TokenStream)` |
| `request_version` | `#[proc_macro_attribute]` | `pub fn request_version(attr: TokenStream, item: TokenStream)` |
| `request_path` | `#[proc_macro_attribute]` | `pub fn request_path(attr: TokenStream, item: TokenStream)` |
| `hyperlane` | `#[proc_macro_attribute]` | `pub fn hyperlane(attr: TokenStream, item: TokenStream)` |
| `route` | `#[proc_macro_attribute]` | `pub fn route(attr: TokenStream, item: TokenStream)` |
| `request_middleware` | `#[proc_macro_attribute]` | `pub fn request_middleware(attr: TokenStream, item: TokenStream)` |
| `response_middleware` | `#[proc_macro_attribute]` | `pub fn response_middleware(attr: TokenStream, item: TokenStream)` |
| `task_panic` | `#[proc_macro_attribute]` | `pub fn task_panic(attr: TokenStream, item: TokenStream)` |
| `request_error` | `#[proc_macro_attribute]` | `pub fn request_error(attr: TokenStream, item: TokenStream)` |
| `prologue_macros` | `#[proc_macro_attribute]` | `pub fn prologue_macros(attr: TokenStream, item: TokenStream)` |
| `epilogue_macros` | `#[proc_macro_attribute]` | `pub fn epilogue_macros(attr: TokenStream, item: TokenStream)` |
| `try_send` | `#[proc_macro_attribute]` | `pub fn try_send(attr: TokenStream, item: TokenStream)` |
| `send` | `#[proc_macro_attribute]` | `pub fn send(attr: TokenStream, item: TokenStream)` |
| `try_flush` | `#[proc_macro_attribute]` | `pub fn try_flush(_attr: TokenStream, item: TokenStream)` |
| `flush` | `#[proc_macro_attribute]` | `pub fn flush(_attr: TokenStream, item: TokenStream)` |
| `import` | `#[proc_macro_attribute]` | `pub fn import(attr: TokenStream, item: TokenStream)` |
| `context` | `#[proc_macro]` | `pub fn context(input: TokenStream)` |
| `openapi` | `#[proc_macro_attribute]` | `pub fn openapi(attr: TokenStream, item: TokenStream)` |
| `openapi_schema` | `#[proc_macro_derive(OpenApiSchema, attributes(openapi_schema))]` | `pub fn openapi_schema(input: TokenStream) -> TokenStream` |

## `openapi`

`#[openapi(...)]` accepts an `impl ServerHook`, a route `struct`, or a standalone `fn`. It leaves the runtime item unchanged and emits a static `OpenApiEndpointMeta` registration. On a route struct or `impl ServerHook`, the path defaults to the `__HYPERLANE_ROUTE_PATH` constant generated by `#[route]`; a standalone function or an item without `#[route]` must supply `path = "..."`.

Supported options are `path`, `method`, `methods("...", "...")`, `summary`, `description`, `operation_id`, `tag`, `tags("...", "...")`, `deprecated` (or `deprecated = false`), `param(...)`, `response(...)`, `request_body`, `request_schema`, and `request_schema_json`. Parameter keys are `name`, `location` (or `in`), `required`, and `description`; response keys are `status`, `description`, `content_type`, `schema`, and `schema_json`. See [OpenAPI](openapi.md) for the exported metadata API, schema derive, and example.

The macro infers methods, path/query/header/cookie parameters, raw or JSON request bodies, response statuses, and response content types from handler attributes, including nested `prologue_macros` / `epilogue_macros`. With no inferred or explicit method it defaults to `get`; with no responses it emits `200 OK`. It does not register a route or initialize the serving plugin. See [OpenAPI](openapi.md) for a complete example and the exported metadata API.
