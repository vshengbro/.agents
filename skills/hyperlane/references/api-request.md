# http-request public API (client)

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Crate name: `http-request` (directory `request/`). Use `http_request::*` directly; the `hyperlane` facade does not expose a public `http_request` module.

## Minimal reusable client

```rust
use http_request::HttpClient;

let client: HttpClient = HttpClient::builder()
    .base_url("http://127.0.0.1:8080")
    .bearer_auth("token")
    .connect_timeout(1_000)
    .retry(2)
    .build();

let response: http_request::HttpResponse = client.get("/health").send_async().await?;
assert!(response.is_success());
```

`HttpClient` is cheaply cloneable; clones share immutable configuration and connection pools.

## `HttpClientBuilder`

```text
pub fn new() -> Self
pub fn base_url<T>(self, url: T) -> Self where T: Into<String>
pub fn default_header<K, V>(self, key: K, value: V) -> Self where K: AsRef<str>, V: AsRef<str>
pub fn bearer_auth<T>(self, token: T) -> Self where T: AsRef<str>
pub fn basic_auth<U, P>(self, username: U, password: P) -> Self where U: AsRef<str>, P: AsRef<str>
pub fn timeout(self, ms: u64) -> Self
pub fn connect_timeout(self, ms: u64) -> Self
pub fn retry(self, max_retries: usize) -> Self
pub fn keep_alive(self, enabled: bool) -> Self
pub fn http1_1_only(self) -> Self
pub fn http2_only(self) -> Self
pub fn redirect(self, max_redirects: usize) -> Self
pub fn no_redirect(self) -> Self
pub fn decode(self, enabled: bool) -> Self
pub fn proxy(self, proxy: Proxy) -> Self
pub fn root_cert_pem(self, pem_bytes: &[u8]) -> Result<Self, RequestError>
pub fn build(self) -> HttpClient
```

`Default` enables keep-alive. `connect_timeout = 0` inherits `timeout`; `retry = 0` disables retries.

## `HttpClient`

```text
pub fn new() -> Self
pub fn builder() -> HttpClientBuilder
pub fn request<T>(&self, method: Method, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn get<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn post<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn put<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn delete<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn patch<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn head<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
pub fn options<T>(&self, path_or_url: T) -> RequestBuilder where T: AsRef<str>
```

Relative targets are resolved against `base_url`; absolute URLs are left unchanged. For methods without a convenience helper, use `request(Method::Trace, url)` or `request(Method::Connect, url)`.

## `RequestBuilder`

Except `new`, `build`, `send`, and `send_async`, the configuration methods below take `&mut self` and return `&mut Self`; `root_cert_pem` wraps that return in `Result`. Generated accessors `get_request`, `get_mut_request`, and `set_request` expose the inner `HttpRequest`; prefer the fluent methods for normal construction.

```text
pub fn new() -> Self
pub fn get<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn post<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn put<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn delete<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn patch<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn head<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn options<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn method(&mut self, method: Method) -> &mut Self
pub fn url<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn query<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>
pub fn query_pairs<I, K, V>(&mut self, pairs: I) -> &mut Self
  where I: IntoIterator<Item = (K, V)>, K: AsRef<str>, V: AsRef<str>
pub fn header<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>
pub fn headers<K, V>(&mut self, headers: HashMap<K, V>) -> &mut Self where K: AsRef<str>, V: AsRef<str>
pub fn remove_header<K: AsRef<str>>(&mut self, key: K) -> &mut Self
pub fn clear_headers(&mut self) -> &mut Self
pub fn bearer_auth<T: AsRef<str>>(&mut self, token: T) -> &mut Self
pub fn basic_auth<U, P>(&mut self, username: U, password: P) -> &mut Self where U: AsRef<str>, P: AsRef<str>
pub fn cookie<K, V>(&mut self, name: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>
pub fn body<B: Into<Vec<u8>>>(&mut self, bytes: B) -> &mut Self
pub fn body_text<T: Into<String>>(&mut self, text: T) -> &mut Self
pub fn body_json<V: Serialize>(&mut self, value: &V) -> &mut Self
pub fn try_body_json<V: Serialize>(&mut self, value: &V) -> Result<&mut Self, RequestError>
pub fn body_form<I, K, V>(&mut self, fields: I) -> &mut Self
  where I: IntoIterator<Item = (K, V)>, K: AsRef<str>, V: AsRef<str>
pub fn body_multipart(&mut self, parts: &[BodyPart]) -> &mut Self
pub fn root_cert_pem(&mut self, pem_bytes: &[u8]) -> Result<&mut Self, RequestError>
pub fn timeout(&mut self, ms: u64) -> &mut Self
pub fn connect_timeout(&mut self, ms: u64) -> &mut Self
pub fn retry(&mut self, max_retries: usize) -> &mut Self
pub fn keep_alive(&mut self, enabled: bool) -> &mut Self
pub fn buffer_size(&mut self, n: usize) -> &mut Self
pub fn http1_1_only(&mut self) -> &mut Self
pub fn http2_only(&mut self) -> &mut Self
pub fn redirect(&mut self) -> &mut Self
pub fn no_redirect(&mut self) -> &mut Self
pub fn max_redirect_times(&mut self, n: usize) -> &mut Self
pub fn decode(&mut self) -> &mut Self
pub fn no_decode(&mut self) -> &mut Self
pub fn proxy(&mut self, proxy: Proxy) -> &mut Self
pub fn no_proxy(&mut self) -> &mut Self
pub fn build(&mut self) -> HttpRequest
pub fn send(&mut self) -> Result<HttpResponse, RequestError>
pub async fn send_async(&mut self) -> Result<HttpResponse, RequestError>
```

`body_json` ignores serialization failure; `try_body_json` propagates it and sets `Content-Type: application/json` when absent. `body_form` and `body_multipart` set their matching content type.

## `HttpRequest`

```text
pub fn get<T: Into<String>>(url: T) -> Self
pub fn post<T: Into<String>>(url: T) -> Self
pub fn set_method(&mut self, method: Method) -> &mut Self
pub fn set_url<T: Into<String>>(&mut self, url: T) -> &mut Self
pub fn set_header<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>
pub fn remove_header<K: AsRef<str>>(&mut self, key: K) -> &mut Self
pub fn clear_headers(&mut self) -> &mut Self
pub fn set_body(&mut self, body: Body) -> &mut Self
pub fn set_config(&mut self, config: RequestConfig) -> &mut Self
pub fn send(&mut self) -> Result<HttpResponse, RequestError>
pub async fn send_async(&mut self) -> Result<HttpResponse, RequestError>
```

Generated getters include `get_method`, `get_url`, `get_headers`, `get_body`, and `get_config`. Mutable generated accessors are `get_mut_headers` and `get_mut_config`; method, URL, and body mutation goes through the hand-written setters above. `get_tmp` / `get_mut_tmp` expose crate-internal client scratch (`Tmp` is not publicly re-exported) and are not consumer API. `get_config` and `set_config` use the crate-internal `RequestConfig` described below, which downstream code cannot name.

## `HttpResponse`

Generated getters are `get_version`, `get_status_code`, `get_reason_phrase`, `get_headers`, and `get_body`; setters are `set_version`, `set_status_code`, `set_reason_phrase`, `set_headers`, and `set_body`. Convenience API:

```text
pub fn from_bytes(response: &[u8]) -> Self
pub fn is_informational(&self) -> bool
pub fn is_success(&self) -> bool
pub fn is_redirect(&self) -> bool
pub fn is_client_error(&self) -> bool
pub fn is_server_error(&self) -> bool
pub fn get_header<K: AsRef<str>>(&self, key: K) -> Option<&str>
pub fn text(&self) -> String
pub fn text_strict(&self) -> Result<&str, Utf8Error>
pub fn bytes(&self) -> &[u8]
pub fn json<T: DeserializeOwned>(&self) -> Result<T, serde_json::Error>
pub fn error_for_status(self) -> Result<Self, RequestError>
pub fn content_type(&self) -> Option<&str>
pub fn content_length(&self) -> Option<usize>
pub fn location(&self) -> Option<&str>
pub fn set_cookies(&self) -> Vec<&str>
pub fn try_get_cookies(&self) -> Option<HashMapXxHash3_64<String, String>>
pub fn decode(&self, buffer_size: usize) -> HttpResponse
```

`error_for_status` converts `>=400` into `RequestError`; `decode` returns a new response and leaves the original untouched.

## `RequestConfig` (crate-internal)

`RequestConfig` is re-exported from `request/` only with `pub(crate)`; it is not
publicly nameable as `http_request::RequestConfig`. Its fields are also
crate-internal, with generated `get_*` / `set_*` accessors for internal use:

```text
buffer_size: usize
timeout: u64
max_redirect_times: usize
http_version: HttpVersion
redirect: bool
decode: bool
proxy: Option<Proxy>
connect_timeout: u64
max_retries: usize
keep_alive: bool
```

Downstream code should configure requests through `RequestBuilder` rather than
naming or constructing this type. Values obtained from `HttpRequest::get_config`
can still be cloned and passed back to `set_config` by type inference.

## Other public items

- `Body`: `empty`, `from_bytes`, `as_slice`, `as_str`, plus generated `get_bytes`.
- `Proxy`: `http`, `https`, `socks5`, `auth`, plus generated accessors for `proxy_type`, `host`, `port`, `username`, and `password`. Optional credentials use `try_get_username` / `try_get_password`; mutable accessors and `set_host` / `set_port` / `set_username` / `set_password` are also generated.
- `ProxyType`: public proxy-family enum used by `Proxy::get_proxy_type` / `set_proxy_type`.
- `ProxyTunnelStream` and `SyncProxyTunnelStream`: public transport wrappers; their constructors are crate-internal.
- `AsyncRequestTrait` and `RequestTrait`: public send traits with an associated `RequestResult`; concrete send methods return `Result<HttpResponse, RequestError>`.

Parser modules and framing helpers are `pub(crate)`; they are not consumer API.

## Sending and response helpers

`RequestTrait::send(&mut self)` returns `Self::RequestResult` directly. `AsyncRequestTrait::send(&mut self)` returns a pinned, boxed `Send` future borrowing the request; await it before reusing the request. `ProxyTunnelStream` and `SyncProxyTunnelStream` deliver buffered tunnel bytes first and have no public field constructor. Use `Proxy` on the builder rather than constructing a tunnel by hand. `new_response_headers()` creates an empty response header map.

```rust
use http_request::{AsyncRequestTrait, RequestTrait, new_response_headers};

fn send_sync<T: RequestTrait>(request: &mut T) -> T::RequestResult {
    request.send()
}

async fn send_async<T: AsyncRequestTrait>(request: &mut T) -> T::RequestResult {
    request.send().await
}

fn main() {
    let headers = new_response_headers();
    assert!(headers.is_empty());
}
```
