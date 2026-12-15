# hyperlane-core public API and internal index

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Source: `core/src/`. Public items are re-exported by `hyperlane-core::*` and then `hyperlane::*`. The `config`, `context`, `error`, `hook`, `openapi`, `route`, and `server` modules are private implementation modules whose public items are glob-re-exported at the crate root; they are not public module paths. `listener`, `protocol`, and `tls` are `pub(crate)`.

### `config`

```text
pub enum ServerProtocol { Http1, Http2, Http3 }
pub struct TlsConfig
pub struct ServerConfig

impl TlsConfig {
    pub fn new(certificate_path: String, private_key_path: String) -> Self
}

impl ServerConfig {
    pub fn new(address: String, nodelay: Option<bool>, ttl: Option<u32>) -> Self
    pub fn from_json<C>(json: C) -> Result<Self, serde_json::Error> where C: AsRef<str>
    pub fn get_alpn_protocol(&self) -> &'static [u8]
}

impl ServerProtocol {
    pub fn get_alpn_protocol(&self) -> &'static [u8]
    pub fn get_version(&self) -> HttpVersion
    pub fn is_quic(&self) -> bool
}
```

`ServerConfig` and `TlsConfig` expose generated accessors for their fields:

```text
TlsConfig: certificate_path / private_key_path
ServerConfig: address / nodelay / ttl / protocol / tls
```

`ServerProtocol` defaults to `Http1`; `Http2` supports cleartext prior knowledge or TLS ALPN, while `Http3` always uses QUIC and requires TLS. `run().await` returns `ServerError::MissingTlsForHttp3` when HTTP/3 has no TLS configuration. `ServerConfig::from_json` (not `ServerProtocol::from_json`) accepts snake-case protocol names and nested TLS paths.

Configuration example (source-checked; not recompiled against this source SHA):

```rust
let config = ServerConfig::from_json(
    r#"{"address":"127.0.0.1:8080","protocol":"http3","tls":{"certificate_path":"cert.pem","private_key_path":"key.pem"}}"#,
)?;
assert!(config.get_protocol().is_quic());
let _ = config.get_alpn_protocol();
```

Each field has `get_*`; mutable fields also have `get_mut_*` and `set_*`. `ServerConfig::new(address, nodelay, ttl)` skips `protocol` and `tls`, which default to HTTP/1 and plaintext until set.

### `context`

```text
pub struct Context

impl Context {
    pub fn build_response(&mut self) -> Vec<u8>
    pub fn build_response_into(&mut self, out: &mut Vec<u8>)
    pub async fn try_send_response(&mut self, stream: &mut Stream) -> Result<(), ResponseError>
    pub fn try_get_route_param<T>(&self, name: T) -> Option<String> where T: AsRef<str>
    pub fn get_route_param<T>(&self, name: T) -> String where T: AsRef<str>
    pub fn get_request_target(&self) -> Option<String>
    pub fn try_get_attribute_ref<V, K>(&self, key: K) -> Option<&V> where V: AnySendSyncClone, K: AsRef<str>
    pub fn try_get_attribute<V, K>(&self, key: K) -> Option<V> where V: AnySendSyncClone, K: AsRef<str>
    pub fn get_attribute<V, K>(&self, key: K) -> V where V: AnySendSyncClone, K: AsRef<str>
    pub fn set_attribute<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AnySendSyncClone
    pub fn remove_attribute<K>(&mut self, key: K) -> &mut Self where K: AsRef<str>
    pub fn clear_attribute(&mut self) -> &mut Self
    pub fn set_task_panic(&mut self, panic_data: PanicData) -> &mut Self
    pub fn try_get_task_panic_data(&self) -> Option<PanicData>
    pub fn get_task_panic_data(&self) -> PanicData
    pub fn try_get_request_error_data(&self) -> Option<RequestError>
    pub fn get_request_error_data(&self) -> RequestError
}
```

Generated accessors include `get_request`, `get_mut_request`, `set_request`, `get_response`, `get_mut_response`, `set_response`, `get_route_params`, `get_mut_route_params`, `set_route_params`, `get_attributes`, `get_mut_attributes`, `set_attributes`, and `get_original_target` / `try_get_original_target`. `get_request_target()` returns the original wire target, including query, before routing/query conversion.

`build_response` and `try_send_response` use the recorded original wire HEAD before falling back to the current request method. `build_response_into(&mut out)` applies the same HEAD decision and appends to a caller-owned buffer. Explicit raw stream writes are not HEAD-aware.

### `error`

```text
pub enum ServerError
pub enum RouteError
```

### `hook`

```text
pub enum HookType
pub struct DefaultServerHook
pub struct Hook
pub struct ServerControlHook

pub trait ServerHook: Send + Sync + 'static {
    fn new(stream: &mut Stream, ctx: &mut Context) -> impl Future<Output = Self> + Send;
    fn handle(self, stream: &mut Stream, ctx: &mut Context) -> impl Future<Output = Status> + Send;
    #[doc(hidden)]
    fn try_handle_sync(_stream: &mut Stream, _ctx: &mut Context) -> Option<Status> { None }
}

impl ServerControlHook {
    pub async fn wait(&self)
    pub async fn shutdown(&self)
    pub fn get_wait_hook(&self) -> &Arc<dyn FutureFn<()>>
    pub fn get_shutdown_hook(&self) -> &Arc<dyn FutureFn<()>>
}

impl Hook {
    pub fn default_control_handler() -> Arc<dyn FutureFn<()>>
    pub fn default_handler() -> ServerHookHandler
    pub fn factory<R>() -> ServerHookHandler where R: ServerHook
}

impl HookType {
    pub fn try_get_order(&self) -> Option<isize>
    pub fn try_get_hook(&self) -> Option<fn() -> ServerHookHandler>
    pub fn assert_unique_order(list: Vec<HookType>)
}
```

`ServerControlHook::default()` installs no-op wait/shutdown handlers. It is not evidence that `Server::run()` succeeded.

Public support traits/types include `FnContext`, `FnContextPinBox`, `FnContextStatic`, `FutureSendStatic`, `FutureSend`, `FutureFn`, `FutureBox`, `ServerHookHandler`, and `ServerHookPatternRoute`.

### `route`

```text
pub enum RouteSegment
pub struct RoutePattern
pub struct RouteMatcher

impl RouteMatcher {
    pub fn try_resolve_route<'a>(&'a self, ctx: &mut Context, path: &str) -> Option<&'a ServerHookHandler>
}
```

Route-pattern construction and matching helpers are crate-internal.

### `server`

```text
pub struct Server

impl Server {
    pub fn handle_hook(&mut self, hook: HookType)
    pub fn config_from_json<C>(&mut self, json: C) -> &mut Self where C: AsRef<str>
    pub fn server_config(&mut self, config: ServerConfig) -> &mut Self
    pub fn request_config(&mut self, config: RequestConfig) -> &mut Self
    pub fn task_panic<S>(&mut self) -> &mut Self where S: ServerHook
    pub fn request_error<S>(&mut self) -> &mut Self where S: ServerHook
    pub fn route<S>(&mut self, path: impl AsRef<str>) -> &mut Self where S: ServerHook
    pub fn request_middleware<S>(&mut self) -> &mut Self where S: ServerHook
    pub fn response_middleware<S>(&mut self) -> &mut Self where S: ServerHook
    pub fn format_bind_address<H>(host: H, port: u16) -> String where H: AsRef<str>
    pub fn try_flush_stdout() -> io::Result<()>
    pub fn flush_stdout()
    pub fn try_flush_stderr() -> io::Result<()>
    pub fn flush_stderr()
    pub fn try_flush_stdout_and_stderr() -> io::Result<()>
    pub fn flush_stdout_and_stderr()
    pub async fn handle_request_error(&self, stream: &mut Stream, ctx: &mut Context, error: &RequestError)
    pub async fn run(&self) -> Result<ServerControlHook, Box<ServerError>>
}
```

Registration methods are synchronous. `run().await` performs TLS/DNS/TCP/QUIC setup and returns startup errors; propagate them. `Server::config_from_json` unwraps deserialization and panics on invalid JSON; use `ServerConfig::from_json` when configuration errors are recoverable. `route` and the `HookType::Route` arm of `handle_hook` unwrap `RouteError`, so an invalid regex, duplicate dynamic/regex parsed pattern, or exact duplicate static pattern panics during registration. Static duplicate detection uses the raw string; `/foo` and `foo` can both register.

Generated server accessors expose configuration and hook collections where intended; route/middleware registration should go through the methods above:

```text
Server: server_config / request_config / route_matcher / request_error / task_panic
        / request_middleware / response_middleware
RouteMatcher: static_route / dynamic_route / regex_route
RoutePattern: get_0
```

Mutable collections expose `get_mut_*`, but `#[set(skip)]` on `route_matcher`, `request_error`, `task_panic`, `request_middleware`, and `response_middleware` suppresses generated `set_*` methods for those fields; only `server_config` and `request_config` have generated `set_*`.

### `openapi`

The crate root also re-exports compile-time OpenAPI 3.1.0 metadata:

```text
pub struct OpenApiParamMeta
pub struct OpenApiResponseMeta
pub struct OpenApiEndpointMeta

pub fn collect_openapi_endpoints() -> Vec<&'static OpenApiEndpointMeta>
pub fn normalize_openapi_path(raw_path: &str) -> String
pub fn extract_openapi_path_params(raw_path: &str) -> Vec<String>
pub fn render_openapi_json(title: &str, version: &str) -> String
```

`OpenApiEndpointMeta` has const constructors/builders for static `inventory::submit!`; all three types expose generated getters. The `#[openapi]` macro registers these descriptors, while `hyperlane-plugin-openapi` serves them. Full signatures, inference rules, and an end-to-end example are in [OpenAPI](openapi.md).

## Current internal layout

`protocol/` has eight modules — `constants`, `http2`, `http3`, `inline`, `pump`, `request`, `response`, `transport` — plus Linux-only `uring`. There is no `aliases`, `framing`, or `lifecycle` module.

### `inline`

```text
pub(crate) const INLINE_FUTURE_WORDS: usize = 48
pub(crate) const SMALL_STATIC_ROUTE_LIMIT: usize = 8
pub(crate) const MAX_STACK_ROUTE_SEGS: usize = 16
pub(crate) const SMALL_TRIE_STATIC_LIMIT: usize = 4

pub(crate) struct InlineHookGuard
pub(crate) struct RouteTrie
pub(crate) struct InlineRequestFuture<'a>
pub(crate) struct CompiledPipeline

impl CompiledPipeline {
    pub(crate) fn from_server(server: &Server) -> Self
    pub(crate) fn resolve_route(&self, params: &mut HashMapXxHash3_64<String, String>, path: &str) -> Option<&CompiledHook>
    pub(crate) fn run_request<'a>(&'a self, stream: &'a mut Stream, ctx: &'a mut Context, target: Option<String>) -> InlineRequestFuture<'a>
}
```

`run_request` returns a future that resolves to whether the connection should remain open. It records original HEAD, resets request-local state, runs request middleware, resolves the route through compiled static/dynamic/regex tables, runs the route if matched, runs response middleware, then computes keep-alive. See [process](process.md).

### HTTP/2 and HTTP/3

`H2ReusableSlot` (`protocol/http2/struct.rs`) and `H3ReusableSlot` (`protocol/http3/stream/struct.rs`) own the pooled context, target buffer, optional protocol stream, recycled headers, and read timer; the HTTP/3 slot also owns QPACK scratch buffers.

```text
pub(crate) async fn serve_h2_connection<T>(
    env: ConnectionEnv,
    peers: StreamPeers,
    connection: Result<ConnectionH2<T>, String>,
    shutdown_receiver: Receiver<()>,
) where T: AsyncRead + AsyncWrite + Unpin + Send + Sync + 'static

pub(crate) async fn h2_request_task(
    shared: &ConnectionShared,
    peers: StreamPeers,
    request: http::Request<h2::RecvStream>,
    send_response: SendResponse<H2BodyBuf>,
    slot: Box<H2ReusableSlot>,
) -> Box<H2ReusableSlot>

pub(crate) async fn h2_fail_request(
    server: &Server,
    request_config: RequestConfig,
    peers: StreamPeers,
    send_response: SendResponse<H2BodyBuf>,
    slot: &mut H2ReusableSlot,
    version: HttpVersion,
    error: RequestError,
)

pub(crate) async fn serve_h3_connection(
    env: ConnectionEnv,
    peers: StreamPeers,
    connection: Connection,
)

#[cfg(test)]
pub(crate) async fn h3_request_task(
    shared: &ConnectionShared,
    peers: StreamPeers,
    connection: &Connection,
    send_stream: SendStream,
    recv_stream: RecvStream,
)

pub(crate) async fn h3_request_task_with_slot(
    shared: &ConnectionShared,
    peers: StreamPeers,
    connection: &Connection,
    send_stream: SendStream,
    recv_stream: RecvStream,
    slot: Box<H3ReusableSlot>,
) -> Box<H3ReusableSlot>

pub(crate) async fn h3_fail_request(
    server: &Server,
    request_config: RequestConfig,
    peers: StreamPeers,
    send_stream: SendStream,
    slot: &mut H3ReusableSlot,
    version: HttpVersion,
    error: RequestError,
)
```

`ConnectionH2<T>` is `h2::server::Connection<T, H2BodyBuf>`. HTTP/3 uses Quinn's `Connection`, `SendStream`, and `RecvStream` directly. HTTP/2 and HTTP/3 request tasks return a cleaned boxed slot for connection-local reuse; the no-slot `h3_request_task` is a `#[cfg(test)]` wrapper.

### Other internal entry points

```text
pub(crate) async fn bind_tcp_listeners(bind_address: &str, nodelay: bool) -> Result<Vec<TcpListener>, Box<ServerError>>
pub(crate) async fn serve_h1_connection_stream(&self, pipeline: &CompiledPipeline, stream: &mut Stream)
pub(crate) async fn run_protocol_lifecycle_in_place(&self, pipeline: &CompiledPipeline, stream: &mut Stream, ctx: &mut Context, target: String)
pub(crate) async fn reply_to_request_error(server: &Server, stream: &mut Stream, ctx: &mut Context, error: &RequestError, version: Option<HttpVersion>)
pub(crate) async fn accept_unbuffered_tls<T>(config: Arc<rustls::ServerConfig>, tcp: T) -> Result<TlsTransport<T>, io::Error>
```

A wire/transport fix belongs in `protocol/`, not in `server` or a route handler.
