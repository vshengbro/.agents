# Hyperlane pitfall index

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Use this as a pre-change checklist. Details live in the linked reference; source and compiler output remain authoritative.

## Server, hooks, and wire

| Pitfall | Correct rule | Detail |
|---|---|---|
| Awaiting registration | `route`, `request_middleware`, `response_middleware`, `server_config`, and `request_config` are synchronous | [run](run.md), [auth](auth.md) |
| Masking startup failure | `Server::run().await?`; never `unwrap_or_default()` | [run](run.md) |
| Wrong hook signature | `new(&mut Stream, &mut Context)` then `handle(self, &mut Stream, &mut Context)` | [api-core](api-core.md) |
| Treating `Reject` as forced close | It stops later hooks; keep-alive is decided separately | [process](process.md) |
| Assuming missing routes always write zero bytes | Response middleware still runs and may send a default 200 | [process](process.md), [wire](wire-behaviour.md) |
| Using `build()` for wire HEAD | Use `ctx.build_response()` or `ctx.try_send_response(stream)` | [send](send.md), [wire](wire-behaviour.md) |
| Claiming HEAD never has `Content-Length` | HEAD omits the body but may declare the unencoded representation length | [wire](wire-behaviour.md) |
| Assuming `build()` always writes a body | `1xx`, `204`, `205`, `304` are bodyless; `205` declares length 0 | [wire](wire-behaviour.md) |
| One universal 64 MiB limit | Codec cap 64 MiB; plugin default 16 MiB; core default body 2 MiB | [plugins](plugins.md), [wire](wire-behaviour.md) |
| Ignoring chunk metadata bounds | 8 KiB line, 64 KiB extensions, 64 KiB trailers | [wire](wire-behaviour.md) |
| Sending before `Reject` | If a rejection needs a response, send it explicitly before returning | [send](send.md) |
| Confusing `set_closed(true)` with transport shutdown | It marks the stream closed; sends then fail. `Stream::shutdown().await` shuts down the transport | [stream](stream.md), [api-type](api-type.md) |

## Macros and request data

| Pitfall | Correct rule | Detail |
|---|---|---|
| Wrong macro crate | Macros come from `hyperlane_macros` (also re-exported by `hyperlane`); there is no `hyperlane-utils` crate here | [api-macros](api-macros.md) |
| Assuming no-arg `#[try_send]` returns an error | It discards the `Result` | [send/flush](hyperlane-macros-send-flush.md) |
| Assuming no-arg `#[send]` has a retry | It unwraps the first send result and panics on failure | [send/flush](hyperlane-macros-send-flush.md) |
| Assuming `prologue_hooks` can reject | Helper return values are discarded; use a normal hook or filter macro | [composition](hyperlane-macros-composition.md) |
| Assuming stream macros read once | `try_get_http_request` / `try_get_websocket_request` loop until failure or closure | [send/flush](hyperlane-macros-send-flush.md) |
| Assuming direct flush macros run last | `#[try_flush]` / `#[flush]` inject at entry; use `#[epilogue_macros(try_send, flush)]` for post-body flushing | [send/flush](hyperlane-macros-send-flush.md), [composition](hyperlane-macros-composition.md) |
| Assuming filter macros reject the connection | `filter`, `reject`, method/host/version filters return `Status::Continue` to skip the current function | [filter](hyperlane-macros-filter.md) |
| Wrong dynamic route syntax | Use `{id}`; `[id]` is literal and `:id` is not a parameter | [route params](hyperlane-macros-route-params.md) |
| Wrong regex escaping | In a Rust string, write `/users/{id:\\d+}` | [route params](hyperlane-macros-route-params.md) |
| Allocating for a borrowed cookie | Use `Request::try_get_cookie_ref` or `Cookie::find_value` | [cookie](cookie.md), [api-type](api-type.md) |
| Assuming requests are immutable | `Context` exposes mutable request access; the pipeline resets request state per request | [request](request.md), [process](process.md) |

## Workspace, plugins, and tooling

| Pitfall | Correct rule | Detail |
|---|---|---|
| Stale package counts | 49 packages, 40 plugin crates, 49 workspace members | [plugins](plugins.md), [release](release-bump-flow.md) |
| Confusing compression with negotiate | `plugin/compression` and `plugin/negotiate` both exist with different responsibilities | [plugins](plugins.md#compression-and-negotiate-coexist) |
| Assuming a dependency mutates a manual `Server` | Attribute hooks enter inventory; `#[hyperlane]` or explicit `handle_hook` installs them | [plugins](plugins.md#attachment-model) |
| One plugin `init` contract | Most return `&'static Self`; logger/negotiate/static-files/rewrite have fallible contracts | [plugins](plugins.md#configuration-contracts-are-not-uniform) |
| Assuming a cancelled cache load strands waiters | The leader drop guard publishes `None`, removes the key, and wakes followers | [api-plugins](api-plugins.md#hyperlane-plugin-cache) |
| Assuming every capacity check starts a purge | Rate-limit and session stores single-flight capacity-triggered purges | [api-plugins](api-plugins.md), [plugins](plugins.md) |
| Six CLI subcommands | Four subcommands: `watch`, `new`, `template`, `fmt`; help/version are flags | [api-cli](api-cli.md) |
| Duplicate fmt passes | Unified fmt already runs `cargo fmt`; Hyperlane reruns it only after attribute changes | [api-cli](api-cli.md) |
| Treating `Cargo.lock` as generated/ignored | The root lock is tracked and authoritative; use `--locked` and require no diff after formatting/sync | [bench](bench.md), [release](release-bump-flow.md) |
| Formatting changes `Cargo.lock` | Review and stage the lock change before committing; CI and pre-commit reject an unexpected diff | [release](release-bump-flow.md) |
| Relying on route registration order | Static routes win; dynamic/regex candidates use `RoutePattern` order, then tail regex | [route params](hyperlane-macros-route-params.md) |
| Publishing from `PACKAGES` order | `crate publish` publishes; `PACKAGES` only builds release notes | [release](release-bump-flow.md) |
| Editing every member version manually | Bump the root version and internal workspace pins together; run `crate sync`, never member-file `sed` | [release](release-bump-flow.md) |
| Treating external cascade policy as source fact | Tier/cascade and English-gate requirements are not verified by this repository | [SKILL](../SKILL.md) |
| Calling private codec modules | Only `Compress` and `XxHash3_64` are public exports | [api-compress](api-compress.md) |
| Treating `#[openapi]` as route registration | It only submits static metadata; add `#[route]` and initialize `OpenApiPlugin` separately | [openapi](openapi.md) |
| Treating `OpenApiSchema` as recursive or runtime registration | The derive emits two static string constants; unknown nested types remain generic objects | [openapi](openapi.md#compile-time-json-schema-derive) |
| Wrong constant import path | Use `hyperlane::{CONTENT_TYPE, HOST, GET, POST, ...}`; `hyperlane::http_constant` is not a public module path | [api-constant](api-constant.md) |

## Quick diagnosis

- **Hook does not fire:** wrong macro import, duplicate `inventory::collect!`, or filter returned `Continue`.
- **No response:** route did not send and no response middleware sender is registered.
- **Unexpected 200 on missing route:** a response middleware sender ran after route resolution.
- **Bind failure hidden:** `run().await.unwrap_or_default()` replaced the error with a no-op control hook.
- **Wrong hook order:** read the attribute in `src/struct.rs`; smaller values run first.
- **Publish/version mismatch:** run `crate sync` through CI policy, not a manual member-file `sed` loop.
