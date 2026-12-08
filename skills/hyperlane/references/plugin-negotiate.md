# hyperlane-plugin-negotiate

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

Source: `plugin/negotiate/src/` at the baseline above. The crate provides response coding negotiation and conditional `304` handling.

It is a publishable workspace member and depends on the `hyperlane` facade plus `http-compress`. `cargo metadata --no-deps --format-version 1` is the authority for membership.

## Opt-in, not attribute-registered

This is one of seven crates that break the "a plugin needs no registration call" rule.
It ships **no** `#[hyperlane::request_middleware]` / `#[hyperlane::response_middleware]`
attribute and therefore no `inventory::submit!`. Being a dependency does
nothing. The application registers each middleware explicitly on the server:

```rust
use hyperlane_plugin_negotiate::{CompressMiddleware, ConditionalMiddleware};

server
    .response_middleware::<CompressMiddleware>()
    .response_middleware::<ConditionalMiddleware>()
    .response_middleware::<SenderMiddleware>();
```

`Server::response_middleware::<S>()` where `S: ServerHook` is **synchronous**,
takes no argument and returns `&mut Self` — do not append `.await`. Both
middlewares run **after the route**. A route that returns `Status::Continue`
leaves its response available for negotiation and for the sender that writes
the bytes. A route that answers with `#[hyperlane::send]` writes the bytes
itself; later response middleware still executes, but it cannot change bytes
already on the wire.

Register the coding middleware **before** the conditional middleware: the
coding middleware declares `Vary: accept-encoding`, and the conditional
middleware can then turn the answer into a `304` that keeps it.

### The application supplies the sender

The current README has no server-registration snippet. `plugin/negotiate/src/lib.rs` exports `CompressConfig`, `CompressMiddleware`, `ConditionalMiddleware`, and `EntityTag`; it does not export a sender middleware.

Define a sender in the application and register it last:

```rust
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    let data: Vec<u8> = ctx.build_response();
    let _: Result<(), ResponseError> = stream.try_send(data).await;
    Status::Continue
}
```

Register it **last**: the coding and conditional middlewares run before it. A `#[hyperlane::send]` route writes the bytes itself, so later middleware can only mutate context, not the transmitted response.

## `CompressMiddleware`

Declares the negotiated coding on the response and lets the response builder
apply it. The middleware **never writes to the stream** — it only sets
`Content-Encoding`, and the sender serializes (and compresses) from there.

`negotiated_coding` reads every `Accept-Encoding` field of the request. When
the field occurs once it hands that value straight to
`Compress::from_accept_encoding`; when it occurs more than once it joins the
occurrences with a comma first, because every occurrence names codings the
client accepts.

A response is left alone — no coding, no `Vary` — when any of these holds:

| Skip | Check in source |
|---|---|
| The client accepts no implemented coding | `negotiated_coding` returned `None` |
| The response already declares a coding | `headers.contains_key(CONTENT_ENCODING)` |
| The response forbids transformation | `has_no_transform(response)` — any `Cache-Control` field carrying the `no-transform` directive |
| The body is below the threshold | `body.len() < config.min_length` |
| The status carries no body | `has_no_body(status)` |
| It is an event stream | `is_event_stream(response)` |

`has_no_body` covers the same bodyless statuses as the response builder:
`100..=199`, `204 NoContent`, `205 ResetContent` and `304 NotModified`.
`is_event_stream` matches the
`Content-Type` value against `text/event-stream` case-insensitively, because
a coded stream would hold bytes back until the whole stream was compressed.

A coded response gains `Vary: accept-encoding` unless its existing `Vary`
already covers it. An existing `Vary` is **extended, not replaced**:
if the response already declares `vary` it gains a second field entry
(`add_header`), so a wire response can carry both `vary: origin` and
`vary: accept-encoding`. If the response already declares `accept-encoding`
among its `Vary` entries (comma-split, case-insensitive), nothing is added —
and **neither is anything added when the response declares `Vary: *`**,
because a wildcard variance already covers every request header,
`accept-encoding` included.

### Configuration

| knob | default | meaning |
|---|---|---|
| `min_length` | `256` (`DEFAULT_MIN_LENGTH`) | the body length below which a response is answered without a coding |

```rust
CompressMiddleware::init(CompressConfig::new(1_024))?;  // Result<(), String>
```

The configuration is **process wide**: the framework registers a middleware
by its type and builds a hook per request, so a server cannot carry a
configuration of its own. It lives in a `OnceLock` behind `static CONFIG`, so
`init` refuses a second set with `"the compress configuration was already
set"`. `CompressConfig::get_min_length()` reads the threshold;
`CompressConfig::default()` is `256`. Unlike the logger plugin, a missing
configuration is **not** a no-op — the middleware falls back to the default
threshold and still negotiates.

## `ConditionalMiddleware`

For a successful (`2xx`) response with a body under a safe method, declares
a strong entity-tag unless the response already declares one, and answers
`304 Not Modified` when the request's `If-None-Match` matches it.

`entity_tag` reads the response's existing `ETag` (the **last** value) and
keeps it when present — "the application knows what its representation is
better than a digest of the bytes it happens to produce". Otherwise it
computes `EntityTag::strong(body)`.

`EntityTag::strong(&[u8])` is the quoted hexadecimal digest of the data:
`XxHash3_64` over the body, `format!("{:016x}")` rendered into an inline ASCII buffer without `format!`, wrapped in `"`. `EntityTag` stores `[u8; 20]` plus an active `len` (`18` strong, `20` weak) and derives `Clone + Copy + Eq + PartialEq`, with a manual `Debug` implementation. The same
body therefore always produces the same tag, across processes and across
restarts. `EntityTag::as_str()` renders it as the `ETag` field carries it.
The field name is `ETAG` and the tag the middleware computes is always
**strong** (no `W/` prefix).

**A weak tag is a first-class value, not a string the middleware invents.**
`EntityTag::weak(&[u8])` builds `W/"<hex>"`, `is_weak()` reports the prefix,
`opaque_tag()` returns the quoted portion without it, and `weak_eq()` /
`strong_eq()` perform the RFC 9110 §8.8.3.2 weak and strong comparisons.
`ConditionalMiddleware` itself only ever computes a strong tag — an application
that wants a weak validator calls `EntityTag::weak` itself and declares the
field, and `existing_etag` then keeps it, because "the application knows what
its representation is better than a digest of the bytes it happens to produce".

`handle` skips when:

| Skip | Check in source |
|---|---|
| The method is unsafe | `!method.is_get() && !method.is_head()` |
| The status is not a success | `!(200..300).contains(&status_code)` |
| The status carries no body | `has_no_body(status)` |

The `200..300` guard is the newer of the three: a redirect or an error answer
carries no representation to validate, so the middleware leaves it alone. It
also means the middleware never rewrites a `3xx` into a `304`.

On a match — `ctx.get_request().matches_if_none_match(etag.as_str())`, the
public `http-type` helper — it sets the status to `304 NotModified` and
replaces the body with `EMPTY_STR`. The response keeps its representation
metadata, so the validator, the variance and the content type survive the
`304`. On a mismatch the response is answered as it stands.

A HEAD request is treated as safe, so it can be answered with a `304` — which
matches the wire rule that a HEAD response ends at the headers and carries no
body.

## Wire evidence

`plugin/negotiate/tests/negotiate/` drives a real `HTTP/1.1` server on
loopback and asserts on the exact bytes. The routes it registers are
`LargeRoute`, `SmallRoute`, `CodedRoute`, `StreamRoute`, `NoContentRoute`,
`VaryRoute` and `ValidatedRoute`, each behind
`.response_middleware::<CompressMiddleware>()`
`.response_middleware::<ConditionalMiddleware>()`
`.response_middleware::<SenderMiddleware>()`.

- A coded response declares `content-encoding`, `vary: accept-encoding`, and a
  `content-length` equal to the **coded** body length; the gzip body starts
  with the `1f 8b` magic.
- A small body is sent as it is, with no coding and no variance.
- A route that already declares `content-encoding: br` keeps it.
- A `text/event-stream` response is sent as it is.
- A `204` is sent plain.
- An absent field, an unimplemented coding (`zstd`) and a refused coding
  (`br;q=0`) all leave the response plain.
- A HEAD of a coded body declares the coding but no `content-length` and no
  body.
- A response that declared `vary: origin` carries two `vary` fields.
- A first response declares an `ETag`; a repeat carrying
  `If-None-Match: <that tag>` answers `304` with no body and the same `ETag`.
- A request carrying a non-matching `If-None-Match` answers `200` with the
  plain body.
- `test_security_conditional_never_turns_error_status_into_304_and_honors_no_transform`
  locks the two newer guards: a non-`2xx` answer is never rewritten into a
  `304`, and a response that declares `Cache-Control: public, no-transform` is
  answered plain.
