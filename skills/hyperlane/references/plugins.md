# Hyperlane plugin crates

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

The workspace has **40 plugin crates**. Together with the root facade, core, macros, CLI, four HTTP support crates, and performance harness, `cargo metadata --no-deps --format-version 1` reports **49 packages / 49 workspace members**, all at `23.9.0`.

## Current plugin inventory

Orders are the literal `#[hyperlane::request_middleware(N)]` / `#[hyperlane::response_middleware(N)]` values in each crate's `src/struct.rs`. `—` means no attribute hook of that kind.

| crate | directory | req order | resp order |
|---|---|---:|---:|
| `hyperlane-plugin-audit` | `plugin/audit` | -118 | 92 |
| `hyperlane-plugin-auth` | `plugin/auth` | -90 | — |
| `hyperlane-plugin-body-limit` | `plugin/body_limit` | -106 | — |
| `hyperlane-plugin-cache` | `plugin/cache` | -80 | -65 |
| `hyperlane-plugin-canary` | `plugin/canary` | -88 | -68 |
| `hyperlane-plugin-circuit-breaker` | `plugin/circuit_breaker` | -92 | 88 |
| `hyperlane-plugin-compression` | `plugin/compression` | -104 | -55 |
| `hyperlane-plugin-concurrency` | `plugin/concurrency` | -108 | 85 |
| `hyperlane-plugin-cors` | `plugin/cors` | -100 | -80 |
| `hyperlane-plugin-env` | `plugin/env` | — | — |
| `hyperlane-plugin-etag` | `plugin/etag` | -72 | -58 |
| `hyperlane-plugin-gateway` | `plugin/gateway` | -50 | — |
| `hyperlane-plugin-graphql` | `plugin/graphql` | -62 | — |
| `hyperlane-plugin-grpc` | `plugin/grpc` | -65 | — |
| `hyperlane-plugin-health` | `plugin/health` | -110 | — |
| `hyperlane-plugin-idempotency` | `plugin/idempotency` | -78 | -60 |
| `hyperlane-plugin-ip-filter` | `plugin/ip_filter` | -125 | — |
| `hyperlane-plugin-logger` | `plugin/logger` | -120 | 100 |
| `hyperlane-plugin-maintenance` | `plugin/maintenance` | -109 | — |
| `hyperlane-plugin-mcp` | `plugin/mcp` | -60 | — |
| `hyperlane-plugin-metrics` | `plugin/metrics` | -115 | 95 |
| `hyperlane-plugin-mq` | `plugin/mq` | — | — |
| `hyperlane-plugin-multipart` | `plugin/multipart` | -76 | — |
| `hyperlane-plugin-negotiate` | `plugin/negotiate` | — | — |
| `hyperlane-plugin-openapi` | `plugin/openapi` | -52 | — |
| `hyperlane-plugin-problem-details` | `plugin/problem_details` | — | -62 |
| `hyperlane-plugin-rate-limit` | `plugin/rate_limit` | -95 | — |
| `hyperlane-plugin-rewrite` | `plugin/rewrite` | -102 | — |
| `hyperlane-plugin-rpc` | `plugin/rpc` | -70 | — |
| `hyperlane-plugin-scheduler` | `plugin/scheduler` | — | — |
| `hyperlane-plugin-security` | `plugin/security` | -105 | -75 |
| `hyperlane-plugin-session` | `plugin/session` | -85 | -70 |
| `hyperlane-plugin-shutdown` | `plugin/shutdown` | — | — |
| `hyperlane-plugin-sse` | `plugin/sse` | — | — |
| `hyperlane-plugin-static-files` | `plugin/static_files` | -55 | — |
| `hyperlane-plugin-tenant` | `plugin/tenant` | -98 | — |
| `hyperlane-plugin-timeout` | `plugin/timeout` | -112 | 82 |
| `hyperlane-plugin-tracing` | `plugin/tracing` | -130 | 90 |
| `hyperlane-plugin-webhook` | `plugin/webhook` | -58 | — |
| `hyperlane-plugin-websocket` | `plugin/websocket` | — | — |

## Attachment model

**33 of 40** attach through attribute macros. The macro expands to `inventory::submit!`; `#[hyperlane(server: Server)]` collects submitted hooks, checks order uniqueness, sorts them, and installs them. A manually constructed `Server` must collect the submitted hooks, check order uniqueness, sort them, and then call `handle_hook` for each; adding a dependency alone does not mutate a server. The 33 crates register 48 request/response hooks in total.

The seven non-attribute crates are:

| crate | attachment |
|---|---|
| `env` | configuration loader / `ServerConfig` builder; no attribute hook |
| `mq` | `MessageBroker` abstraction and in-memory broker |
| `negotiate` | register `CompressMiddleware` and `ConditionalMiddleware` explicitly |
| `scheduler` | construct a scheduler, add jobs, call `start()` |
| `shutdown` | joins the framework's `ServerControlHook` for graceful drain |
| `sse` | route helper plus topic pub/sub bus |
| `websocket` | trait/config surface wired into a route |

Explicit registration is synchronous:

```rust
server
    .response_middleware::<CompressMiddleware>()
    .response_middleware::<ConditionalMiddleware>()
    .response_middleware::<SenderMiddleware>();
```

Do not append `.await`. `#[send]` sends the response bytes but does not bypass later response middleware; the normal response-middleware phase still runs unless the route returns `Status::Reject`.

## Configuration contracts are not uniform

Most plugins expose `pub fn init(...) -> &'static Self` backed by `OnceLock`. Successful repeated calls return the first installed value; they do not report a duplicate-set error. Fallible initializers may still validate or construct a runtime before consulting `OnceLock`, so a later invalid configuration can fail even after initialization. Read each crate's signature instead of assuming one shape.

| contract | crates |
|---|---|
| `init(...) -> &'static Self` | most attribute plugins, plus `env`, `mq`, `shutdown`, `sse`, and `websocket` |
| `init(...) -> Result<(), String>` | `logger`, `negotiate` |
| `init(...) -> Result<&'static Self, String>` | `static-files` |
| `init(...) -> Result<&'static Self, RewriteError>` | `rewrite` |

`scheduler` has no process-global `init`; construct it, add interval/cron jobs, and call `start()`.

All 48 attribute-registered hooks return `Status::Continue` when their singleton/configuration is absent. This is not a universal transparency rule for explicit helpers: `negotiate` falls back to `CompressConfig::default()`, and configured hooks may reject after handling a request. Read each hook and `init` contract.

## Ordering traps

- Smaller values run first. `None` sorts before `Some(isize)` in `sort_by_key(try_get_order())`.
- Negative integer literals are parsed as negative orders; the string form still works.
- `assert_unique_order` checks collisions by `(HookKind, order)`. Different hook kinds may share a number; unordered hooks are not collision-checked.

## Compression and negotiate coexist

`hyperlane-plugin-compression` is a workspace member with request decompression and response hooks:

- `CompressionRequestHook` order `-104` decompresses `gzip`, `deflate`, or `br` request bodies and normalizes `Content-Length`.
- `CompressionResponseHook` order `-55` negotiates a response coding, applies MIME exclusions, and merges `Vary`.
- Defaults: response threshold 1024 bytes, decoded-request cap 16 MiB, decode buffer 8 KiB.
- The decode cap is checked **after** the complete body is decoded; the codec's internal 64 MiB cap is a separate lower layer.

`hyperlane-plugin-negotiate` remains a separate opt-in response middleware pair for coding negotiation and conditional `304` responses. It does not replace the compression plugin's request decompression or response hook. See [negotiate](plugin-negotiate.md).

```rust
use hyperlane_plugin_compression::{CompressionConfig, CompressionPlugin};

let plugin: &'static CompressionPlugin = CompressionPlugin::init(CompressionConfig::default());
```

## Other contracts worth reading

- Complete public root exports and primary `init` signatures for all 40 plugins: [api-plugins](api-plugins.md).
- `logger`: `init` installs the process logger and returns `Result<(), String>`; a second logger installation fails.
- `static-files`: `init` canonicalizes the configured root and can fail before serving files.
- `rewrite`: `init` compiles rewrite rules and returns `RewriteError` on invalid configuration.
- `websocket`: `WebSocketConfig::new(&mut stream, &mut ctx)` takes both arguments; hooks use the current `ServerHook` signature.
- `cache`: `ShardedMemoryCache::get_or_load` wakes followers with `None` when the leader is cancelled or panics, then allows a fresh load.
- `rate-limit`: capacity-triggered expired-key purging is single-flight across the 64 shards.
- `session`: capacity-triggered expired-session purging is single-flight across the 64 shards.
- `static-files`: total cache admission counts raw, Brotli, and Gzip payload bytes; the per-file cap applies to the raw file.
- `openapi`: `#[openapi]` registers metadata only; pair it with `#[route]`, then call `OpenApiPlugin::init` before server startup. See [OpenAPI](openapi.md).
