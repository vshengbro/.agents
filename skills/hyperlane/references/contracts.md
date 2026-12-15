# Hyperlane contracts that must not drift

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Source: `core/src/`, `macros/src/`, `type/src/`, and `plugin/*/src/` at the baseline above. Names and behavior were checked against source and tests; examples are not compiled unless a test command is explicitly cited.

## Server and hooks

- `ServerHook::new(&mut Stream, &mut Context)` and `handle(self, &mut Stream, &mut Context)` are async; registration methods on `Server` are synchronous.
- `Server::run().await` returns `Result<ServerControlHook, Box<ServerError>>`; it starts listeners and does not wait for shutdown.
- Attribute macros submit `HookType` values to `inventory`. `#[hyperlane(server: Server)]` collects, validates and sorts them. A manually built `Server` must collect, validate, sort, and install them explicitly; adding a dependency alone does not mutate an existing server.
- Smaller hook orders run first. `None` sorts before `Some(isize)`; uniqueness is checked per hook kind.

See [api-core.md](api-core.md) and [plugins.md](plugins.md).

## Send, request, and composition macros

- No-argument `#[try_send]` discards the `Result`. No-argument `#[send]` calls `ctx.try_send_response(stream).await.unwrap()` and panics on the first error; there is no NUL-byte retry.
- `#[try_get_http_request]` and `#[try_get_websocket_request]` loop until read failure/closure and append the final `Status::Continue`; decorated bodies must not end with an unsemicolonized tail expression. The HTTP form without a variable fills the current request in place; the WebSocket form stores each payload in the request body.
- `prologue_hooks`/`epilogue_hooks` await each expression and discard its return value; returning `Status::Reject` from such a helper does not reject the pipeline.
- `epilogue_macros` executes generated statements in macro-list order; use `try_send, flush` when the response must be sent before flushing. Direct `#[try_flush]` / `#[flush]` inject at function entry; `prologue_macros` forces every listed injection before the body, while `epilogue_macros` places it after the body.
- Prefer `ctx.build_response()` or `ctx.try_send_response(stream)` for HEAD-aware serialization. Explicit `stream.send(...)` writes bytes verbatim.
- `#[closed]` is not a closed-connection detector: it injects `stream.set_closed(true)` at function entry, before the body.

See [wire-behaviour.md](wire-behaviour.md), [send.md](send.md), [stream.md](stream.md), and [hyperlane-macros-composition.md](hyperlane-macros-composition.md).

## WebSocket and OpenAPI

- Neither core WebSocket helpers nor `hyperlane-plugin-websocket` sends the `101` handshake automatically; applications must send it before entering the WebSocket read/broadcast loop.
- `#[openapi]` only registers static metadata; it does not register a route or install a plugin. Apply `#[route]` separately, and initialize `OpenApiPlugin` before `#[hyperlane(server: Server)]` installs `OpenapiHook`.
- `#[derive(OpenApiSchema)]` emits `OPENAPI_SCHEMA_NAME` and `OPENAPI_SCHEMA_JSON`; attach them with `request_schema = Type` or `response(status = 200, schema = Type)`.

See [websocket.md](websocket.md), [hyperlane-plugin-websocket.md](hyperlane-plugin-websocket.md), and [openapi.md](openapi.md).

## Plugin initialization

- All 48 attribute-registered plugin hooks return `Status::Continue` when uninitialized. Explicit helpers and special plugins follow their own contracts (for example, negotiate can still perform default compression negotiation before initialization).
- `ShardedMemoryCache::get_or_load` releases its in-flight slot and wakes followers with `None` if the leader is cancelled or panics.
- `ShardedRateLimiter` and `InMemorySessionStore` allow at most one concurrent capacity-triggered expired-entry purge.
- Read each `init` signature and plugin contract; fallible initializers may validate before returning an existing singleton.

See [plugins.md](plugins.md) and [api-plugins.md](api-plugins.md).
