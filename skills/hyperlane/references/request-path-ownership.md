# Request path ownership

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

The request path performs hashing, response serialization, and buffer recycling
in place. The bytes on the wire are defined by the serializer and parser; memory
ownership stays with the request/response path.

## The hash secret stays on the stack

`http-compress` ships `XxHash3_64`. It holds the hash secret in the hasher
value, so header lookups do not allocate a separate secret buffer per hash.
The crate test
(`compress/tests/xx_hash3_64/fn.rs::xx_hash3_64_matches_the_allocating_hasher`)
checks compatibility with the allocating hasher across eight inputs, including
an empty input and an input past the small-input cutoff.

```rust
use http_compress::XxHash3_64;
use std::hash::Hasher;

let mut hasher: XxHash3_64 = XxHash3_64::default();
hasher.write(b"connection");
let _: u64 = hasher.finish();
```

## The response is built into bytes

`http-type` builds a response into a `ResponseData` (`Vec<u8>`) rather than a
`String`, and renders the body length into a caller-owned buffer
(`response::fn::render_length`). The reason phrase is borrowed rather than
copied: `HttpStatus::phrase_ref` returns `&'static str`, and `build()` writes
it into the phrase buffer the response already owns.

The serializer has full and header-only forms: `build()` / `build_into()` and `build_head()` / `build_head_into()`. `Context::build_response()` picks between them from the recorded wire method. No-argument `#[send]` / `#[try_send]` call `ctx.try_send_response(stream).await`, which uses the same HEAD decision and the stream's reusable buffer. The `_into` forms append to a caller-owned `Vec<u8>` and leave generated default framing headers out of `Response::headers`; `build` / `build_head` populate those headers. See [Wire behaviour](wire-behaviour.md).

These bytes are what the wire sees, so a change here is a change to the
protocol: check the exact bytes a response produces, not only that a route
answered.

## Buffers and header entries are recycled

`type/src/stream/static.rs` holds two thread-local pools: `READ_BUFFER_POOL`
for read buffers and `HEADER_ENTRY_POOL` for header entries. A header entry
keeps the buffers it owns when it is recycled, so the next request that needs
a header reuses them instead of allocating a fresh name, a fresh value list
and a fresh value. Pool-return helpers use `try_with`, making teardown-time
returns best-effort instead of panicking after thread-local destruction.

## Keep-alive headers stay in place

For HTTP/1.x keep-alive reuse, `Request::reset_preserving_headers`
(`type/src/request/impl.rs`) clears non-header fields but retains a small
header map. While parsing the next head, `try_update_reused_header` updates
matched values in place, new keys are staged, and `finalize_reused_headers`
removes stale entries. Maps above `MAX_REUSED_HEADERS` (16) are drained to the
connection-local pool instead. HTTP/2 and HTTP/3 apply the same ownership
model through `reset_protocol_slot_context` (`core/src/protocol/pump/fn.rs`)
and their boxed reusable request slots.

## Client response buffers

`HttpRequest::send` / `send_async` parse responses in
`request/src/request/http_request/impl.rs`. A response buffer whose capacity
exceeds `CLIENT_MAX_POOLED_BUFFER_CAP` is compacted in place and handed to the
response body; a pool-sized buffer is copied into the body and returned to the
client buffer pool. Chunked decoding still returns the wire buffer before
returning the decoded body.
