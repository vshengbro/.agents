# Public-field narrowing and the `protocol/` layout

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

## Why many public structs keep fields crate-internal

A `pub` field on a `pub` struct is published API. Consumers could bypass invariants by writing `response.status_code` directly, and renaming the field would become a breaking change.

The common pattern is:

```rust
pub struct Response {
    pub(crate) status_code: ResponseStatusCode,
    // ...
}
```

Consumers use generated `get_status_code()` / `set_status_code()` accessors. The accessors remain public; the fields do not. `#[derive(Data)]` from `lombok-macros` generates accessors, with per-field attributes controlling copy/clone/skip behavior.

Exceptions are deliberate. `hyperlane-cli`'s binary-facing `Args` keeps public fields because the binary is an external consumer of its library target.

## Public versus internal core modules

| half | modules | visibility |
|---|---|---|
| root-exported | `config`, `context`, `error`, `hook`, `openapi`, `route`, `server` | private modules; items re-exported at crate root |
| internal | `listener`, `protocol`, `tls` | `pub(crate)` |

`protocol/` has **eight modules plus Linux-only `uring`**:

| module | responsibility |
|---|---|
| `constants` | wire constants and error strings |
| `http2` | HTTP/2 framer, request task, fail path |
| `http3` | QPACK, shards, stream framing, request task, fail path |
| `inline` | stack-allocated hook dispatch and compiled route pipeline |
| `pump` | pooled buffers, body budget, status validation |
| `request` | protocol head to framework request |
| `response` | response-head parsing and request-error replies |
| `transport` | TLS transport and connection environment |
| `uring` | io_uring reactor, `#[cfg(target_os = "linux")]` |

The `protocol/` modules are exactly the eight modules plus Linux-only `uring` listed above.

`INLINE_FUTURE_WORDS` is **96** machine words. `SMALL_STATIC_ROUTE_LIMIT` is 8, `MAX_STACK_ROUTE_SEGS` is 16, and `SMALL_TRIE_STATIC_LIMIT` is 4. `inline` owns `InlineHookGuard`, `RouteTrie`, `InlineRequestFuture`, `CompiledPipeline`, and the compiled route tables.

## Verification rule

A change limited to public accessors is not a wire change. A change in `protocol/`, chunked decoding, response serialization, or transport is a wire change: assert exact bytes and exercise the relevant protocol tests.

Linux-gated `uring` code is not covered by a macOS-only run. Use the workspace CI matrix or a Linux checkout for that path.
