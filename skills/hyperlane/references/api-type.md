# http-type public API and internal index

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

Source: `type/src/`. Crate name: `http-type` (directory `type/`). Use `http_type::*` directly or the `hyperlane::*` facade; `hyperlane::http_type` is not a public module path.

The crate root glob-re-exports public items from private implementation modules, plus `http_compress`, `http_constant`, `serde_json`, and `tokio`. Public data fields are crate-internal; generated accessors remain public. Internal entries below are not consumer API.


### `any::trait`

- `trait` **`AnySend`** — `pub trait AnySend: Any + Send {}`
- `trait` **`AnySendClone`** — `pub trait AnySendClone: Any + Send + Clone {}`
- `trait` **`AnySync`** — `pub trait AnySync: Any + Sync {}`
- `trait` **`AnySyncClone`** — `pub trait AnySyncClone: Any + Sync + Clone {}`
- `trait` **`AnySendSync`** — `pub trait AnySendSync: Any + Send + Sync {}`
- `trait` **`AnySendSyncClone`** — `pub trait AnySendSyncClone: Any + Send + Sync + Clone {}`

### `any::type`

- `type` **`ArcAnySendSync`** — `pub type ArcAnySendSync = Arc<dyn Any + Send + Sync>;`

### `arc_mutex::fn`

- `fn` **`arc_mutex`** — `pub fn arc_mutex<T>(data: T) -> Arc<Mutex<T>> {...}`

### `arc_rwlock::fn`

- `fn` **`arc_rwlock`** — `pub fn arc_rwlock<T>(data: T) -> Arc<RwLock<T>> {...}`

### `attribute::enum`

- `enum` **`Attribute`** — `pub enum Attribute {`
- `enum` **`InternalAttribute`** — `pub enum InternalAttribute {`

### `attribute::type`

- `type` **`ThreadSafeAttributeStore`** — `pub type ThreadSafeAttributeStore = HashMap<String, ArcAnySendSync>;`

### `box_leak::fn`

- `fn` **`box_leak_new`** — `pub fn box_leak_new<T>(data: T) -> &'static mut T {...}`

### `box_rwlock::fn`

- `fn` **`box_rwlock`** — `pub fn box_rwlock<T>(data: T) -> Box<RwLock<T>> {...}`

### `body::impl`

- `fn` **`get_boundary`** — `pub fn get_boundary<C>(content_type: C) -> Option<String> where C: AsRef<str>, {...}`
- `fn` **`is_form_data`** — `pub fn is_form_data<C>(content_type: C) -> bool where C: AsRef<str>, {...}`
- `fn` **`parse`** — `pub fn parse<B>(body: B, boundary: &str) -> Option<Vec<BodyPart>> where B: AsRef<[u8]>, {...}`
- `fn` **`try_get_part`** — `pub fn try_get_part<K>(parts: &[BodyPart], name: K) -> Option<&BodyPart> where K: AsRef<str>, {...}`
- `fn` **`try_get_part_text`** — `pub fn try_get_part_text<K>(parts: &[BodyPart], name: K) -> Option<String> where K: AsRef<str>, {...}`
- `fn` **`parse_url_encoded`** — `pub fn parse_url_encoded<B>(body: B) -> HashMapXxHash3_64<String, String> where B: AsRef<[u8]>, {...}`
- `fn` **`try_get_name`** — `pub fn try_get_name(&self) -> Option<&String> {...}`
- `fn` **`try_get_file_name`** — `pub fn try_get_file_name(&self) -> Option<&String> {...}`
- `fn` **`try_get_content_type`** — `pub fn try_get_content_type(&self) -> Option<&String> {...}`
- `fn` **`try_get_header`** — `pub fn try_get_header<K>(&self, key: K) -> Option<&String> where K: AsRef<str>, {...}`
- `fn` **`try_get_data`** — `pub fn try_get_data(&self) -> Option<&[u8]> {...}`
- `fn` **`try_get_text`** — `pub fn try_get_text(&self) -> Option<String> {...}`

### `body::struct`

- `struct` **`BodyPart`** — `pub struct BodyPart {`
- `struct` **`MultipartFormData`** — `pub struct MultipartFormData;`

### `content_type::enum`

- `enum` **`ContentType`** — `pub enum ContentType {`

### `content_type::impl`

- `fn` **`get_body_string`** — `pub fn get_body_string<T>(&self, data: &T) -> String where T: Serialize + Debug + Clone + Default + Display, {...}`
- `fn` **`format_content_type_with_charset`** — `pub fn format_content_type_with_charset<T, S>(content_type: T, charset: S) -> String where T: AsRef<str>, S: AsRef<str>, {...}`
- `fn` **`format_content_type_with_charset_declaration`** — `pub fn format_content_type_with_charset_declaration<T, S>( content_type: T, charset_with_key: S, ) -> String where T: AsRef<str>, S: AsRef<str>, {...}`

### `cookie::impl`

- `fn` **`new`** — `pub fn new<N, V>(name: N, value: V) -> Self where N: AsRef<str>, V: AsRef<str>, {...}`
- `fn` **`parse`** — `pub fn parse<C>(cookie: C) -> Self where C: AsRef<str>, {...}`
- `fn` **`set_expires`** — `pub fn set_expires<E>(&mut self, expires: E) -> &mut Self where E: AsRef<str>, {...}`
- `fn` **`set_max_age`** — `pub fn set_max_age<M>(&mut self, max_age: M) -> &mut Self where M: Into<i64>, {...}`
- `fn` **`set_domain`** — `pub fn set_domain<D>(&mut self, domain: D) -> &mut Self where D: AsRef<str>, {...}`
- `fn` **`set_path`** — `pub fn set_path<T>(&mut self, path: T) -> &mut Self where T: AsRef<str>, {...}`
- `fn` **`secure`** — `pub fn secure(&mut self) -> &mut Self {...}`
- `fn` **`http_only`** — `pub fn http_only(&mut self) -> &mut Self {...}`
- `fn` **`disable_secure`** — `pub fn disable_secure(&mut self) -> &mut Self {...}`
- `fn` **`disable_http_only`** — `pub fn disable_http_only(&mut self) -> &mut Self {...}`
- `fn` **`set_same_site`** — `pub fn set_same_site<T>(&mut self, same_site: T) -> &mut Self where T: AsRef<str>, {...}`
- `fn` **`build`** — `pub fn build(&self) -> String {...}`
- `fn` **`parse`** — `pub fn parse<C>(cookie: C) -> HashMapXxHash3_64<String, String> where C: AsRef<str>, {...}`
- `fn` **`find_value`** — `pub fn find_value<'a>(cookie: &'a str, target_name: &str) -> Option<&'a str>`
- `fn` **`find_values`** — `pub fn find_values<'a, const N: usize>(cookie: &'a str, target_names: [&str; N]) -> [Option<&'a str>; N]`
- `fn` **`try_build`** — `pub fn try_build(&self) -> Result<String, CookieError> {...}`

### `cookie::struct`

- `struct` **`CookieBuilder`** — `pub struct CookieBuilder {`
- `struct` **`Cookie`** — `pub struct Cookie;`

### `file_extension::enum`

- `enum` **`FileExtension`** — `pub enum FileExtension {`

### `file_extension::impl`

- `fn` **`parse`** — `pub fn parse<F>(file_extension: F) -> Self where F: AsRef<str>, {...}`
- `fn` **`get_extension_name`** — `pub fn get_extension_name<F>(full_path: F) -> String where F: AsRef<str>, {...}`
- `fn` **`get_content_type`** — `pub fn get_content_type(&self) -> &'static str {...}`

### `hash_map_xx_hash3_64::fn`

- `fn` **`hash_map_xx_hash3_64`** — `pub fn hash_map_xx_hash3_64<K: Eq + Hash, V>() -> HashMapXxHash3_64<K, V> {...}`

### `hash_map_xx_hash3_64::type`

- `type` **`HashMapXxHash3_64`** — `pub type HashMapXxHash3_64<K, V> = HashMap<K, V, BuildHasherDefault<XxHash3_64>>;`

### `hash_set_xx_hash3_64::fn`

- `fn` **`hash_set_xx_hash3_64`** — `pub fn hash_set_xx_hash3_64<K: Eq + Hash>() -> HashSetXxHash3_64<K> {...}`

### `hash_set_xx_hash3_64::type`

- `type` **`HashSetXxHash3_64`** — `pub type HashSetXxHash3_64<K> = HashSet<K, BuildHasherDefault<XxHash3_64>>;`

### `http_status::enum`

- `enum` **`HttpStatus`** — `pub enum HttpStatus {`

### `http_status::impl`

- `fn` **`code`** — `pub fn code(&self) -> ResponseStatusCode {...}`
- `fn` **`phrase`** — `pub fn phrase(code: ResponseStatusCode) -> String {...}`
- `fn` **`phrase_ref`** — `pub fn phrase_ref(code: ResponseStatusCode) -> &'static str {...}`
- `fn` **`same`** — `pub fn same<C>(&self, code_str: C) -> bool where C: AsRef<str>, {...}`

### `http_url::enum`

- `enum` **`HttpUrlError`** — `pub enum HttpUrlError {`

### `http_url::impl`

- `fn` **`parse`** — `pub fn parse<U>(url: U) -> Result<Self, HttpUrlError> where U: AsRef<str>, {...}`

### `http_url::struct`

- `struct` **`HttpUrlComponents`** — `pub struct HttpUrlComponents {`

`HttpUrlComponents` is the URL component type at this baseline; there are no `HttpUrl` or `HttPUrl` types. `HttpUrlComponents::parse` accepts any absolute URL accepted by `url::Url::parse`, including non-HTTP schemes. The lowercase `http://` / `https://` fast path omits default ports `80` / `443` and normalizes an empty path to `/`; the fallback preserves the same `Url` semantics, including an explicitly empty query. Fields stay crate-private, while generated `get_*` and `set_*` accessors are public. See `type/tests/http_url/fn.rs` and `request/tests/url/fn.rs` for the parsed-component contracts.

### `http_version::enum`

- `enum` **`HttpVersion`** — `pub enum HttpVersion {`

### `http_version::impl`

- `fn` **`as_str`** — `pub fn as_str(&self) -> &str {...}`
- `fn` **`is_http0_9`** — `pub fn is_http0_9(&self) -> bool {...}`
- `fn` **`is_http1_0`** — `pub fn is_http1_0(&self) -> bool {...}`
- `fn` **`is_http1_1`** — `pub fn is_http1_1(&self) -> bool {...}`
- `fn` **`is_http2`** — `pub fn is_http2(&self) -> bool {...}`
- `fn` **`is_http3`** — `pub fn is_http3(&self) -> bool {...}`
- `fn` **`is_unknown`** — `pub fn is_unknown(&self) -> bool {...}`
- `fn` **`is_http1_1_or_higher`** — `pub fn is_http1_1_or_higher(&self) -> bool {...}`
- `fn` **`is_http`** — `pub fn is_http(&self) -> bool {...}`

### `lifetime::trait`

- `trait` **`Lifetime`** — `pub trait Lifetime {`

### `methods::enum`

- `enum` **`Method`** — `pub enum Method {`

### `methods::impl`

- `fn` **`is_get`** — `pub fn is_get(&self) -> bool {...}`
- `fn` **`is_post`** — `pub fn is_post(&self) -> bool {...}`
- `fn` **`is_put`** — `pub fn is_put(&self) -> bool {...}`
- `fn` **`is_delete`** — `pub fn is_delete(&self) -> bool {...}`
- `fn` **`is_patch`** — `pub fn is_patch(&self) -> bool {...}`
- `fn` **`is_head`** — `pub fn is_head(&self) -> bool {...}`
- `fn` **`is_options`** — `pub fn is_options(&self) -> bool {...}`
- `fn` **`is_connect`** — `pub fn is_connect(&self) -> bool {...}`
- `fn` **`is_trace`** — `pub fn is_trace(&self) -> bool {...}`
- `fn` **`is_unknown`** — `pub fn is_unknown(&self) -> bool {...}`

### `panic::impl`

- `fn` **`from_join_error`** — `pub fn from_join_error(join_error: JoinError) -> Self {...}`

### `panic::struct`

- `struct` **`PanicData`** — `pub struct PanicData {`

### `protocol::impl`

- `fn` **`is_http`** — `pub fn is_http(protocol: &str) -> bool {...}`
- `fn` **`is_https`** — `pub fn is_https(protocol: &str) -> bool {...}`
- `fn` **`get_port`** — `pub fn get_port(protocol: &str) -> u16 {...}`

### `protocol::struct`

- `struct` **`Protocol`** — `pub struct Protocol;`

### `rc_rwlock::fn`

- `fn` **`rc_rwlock`** — `pub fn rc_rwlock<T>(data: T) -> Rc<RwLock<T>> {...}`

### `request::enum`

- `enum` **`RequestFraming`** — `pub(crate) enum RequestFraming {`
- `enum` **`RequestError`** — `pub enum RequestError {`

### `request::impl`

- `fn` **`get_http_status`** — `pub fn get_http_status(&self) -> HttpStatus {...}`
- `fn` **`get_http_status_code`** — `pub fn get_http_status_code(&self) -> ResponseStatusCode {...}`
- `fn` **`from_json`** — `pub fn from_json<C>(json: C) -> Result<RequestConfig, serde_json::Error> where C: AsRef<str>, {...}`
- `fn` **`low_security`** — `pub fn low_security() -> Self {...}`
- `fn` **`high_security`** — `pub fn high_security() -> Self {...}`
- `fn` **`reset`** — `pub fn reset(&mut self) -> &mut Self {...}`
- `fn` **`get_http_first_line`** — `pub(crate) fn get_http_first_line( line: &str, ) -> Result<(RequestMethod, &str, RequestVersion), RequestError> {...}`
- `fn` **`check_http_path_size`** — `pub(crate) fn check_http_path_size(path: &str, max_size: usize) -> Result<(), RequestError> {...}`
- `fn` **`get_http_query`** — `pub(crate) fn get_http_query( path: &str, query_index: Option<usize>, hash_index: Option<usize>, ) -> &str {...}`
- `fn` **`get_http_path`** — `pub(crate) fn get_http_path( path: &str, query_index: Option<usize>, hash_index: Option<usize>, ) -> &str {...}`
- `fn` **`fill_http_querys`** — `pub(crate) fn fill_http_querys(query: &str, querys: &mut RequestQuerys, max_count: usize) -> Result<(), RequestError> {...}`
- `fn` **`check_http_header_count`** — `pub(crate) fn check_http_header_count( count: usize, max_count: usize, ) -> Result<(), RequestError> {...}`
- `fn` **`check_http_header_key_size`** — `pub(crate) fn check_http_header_key_size( key: &str, max_size: usize, ) -> Result<(), RequestError> {...}`
- `fn` **`check_http_header_value_size`** — `pub(crate) fn check_http_header_value_size( value: &str, max_size: usize, ) -> Result<(), RequestError> {...}`
- `fn` **`check_http_body_size`** — `pub(crate) fn check_http_body_size( value: &str, max_size: usize, ) -> Result<usize, RequestError> {...}`
- `fn` **`get_http_headers`** — `pub(crate) async fn get_http_headers<R>( &mut self, reader: &mut R, config: &RequestConfig, header_line_buffer: &mut String, ) -> Result<RequestFraming, RequestError> where R: AsyncBufReadExt + Unpin, {...}`
- `fn` **`normalize_chunked_headers`** — `pub(crate) fn normalize_chunked_headers(&mut self) {...}`
- `fn` **`fill_http_body`** — `pub(crate) async fn fill_http_body<R>( reader: &mut R, body: &mut RequestBody, content_size: usize, ) -> Result<(), RequestError> where R: AsyncRead + Unpin, {...}`
- `fn` **`try_get_query`** — `pub fn try_get_query<K>(&self, key: K) -> Option<RequestQuerysValue> where K: AsRef<str>, {...}`
- `fn` **`get_query`** — `pub fn get_query<K>(&self, key: K) -> RequestQuerysValue where K: AsRef<str>, {...}`
- `fn` **`try_get_header`** — `pub fn try_get_header<K>(&self, key: K) -> Option<RequestHeadersValue> where K: AsRef<str>, {...}`
- `fn` **`get_header`** — `pub fn get_header<K>(&self, key: K) -> RequestHeadersValue where K: AsRef<str>, {...}`
- `fn` **`try_get_header_front`** — `pub fn try_get_header_front<K>(&self, key: K) -> Option<RequestHeadersValueItem> where K: AsRef<str>, {...}`
- `fn` **`get_header_front`** — `pub fn get_header_front<K>(&self, key: K) -> RequestHeadersValueItem where K: AsRef<str>, {...}`
- `fn` **`try_get_header_back`** — `pub fn try_get_header_back<K>(&self, key: K) -> Option<RequestHeadersValueItem> where K: AsRef<str>, {...}`
- `fn` **`get_header_back`** — `pub fn get_header_back<K>(&self, key: K) -> RequestHeadersValueItem where K: AsRef<str>, {...}`
- `fn` **`try_get_header_size`** — `pub fn try_get_header_size<K>(&self, key: K) -> Option<usize> where K: AsRef<str>, {...}`
- `fn` **`get_header_size`** — `pub fn get_header_size<K>(&self, key: K) -> usize where K: AsRef<str>, {...}`
- `fn` **`get_headers_values_size`** — `pub fn get_headers_values_size(&self) -> usize {...}`
- `fn` **`get_headers_size`** — `pub fn get_headers_size(&self) -> usize {...}`
- `fn` **`has_header`** — `pub fn has_header<K>(&self, key: K) -> bool where K: AsRef<str>, {...}`
- `fn` **`has_header_value`** — `pub fn has_header_value<K, V>(&self, key: K, value: V) -> bool where K: AsRef<str>, V: AsRef<str>, {...}`
- `fn` **`try_get_cookies`** — `pub fn try_get_cookies(&self) -> Option<HashMapXxHash3_64<String, String>> {...}`
- `fn` **`get_cookies`** — `pub fn get_cookies(&self) -> HashMapXxHash3_64<String, String> {...}`
- `fn` **`try_get_cookie`** — `pub fn try_get_cookie<K>(&self, key: K) -> Option<String> where K: AsRef<str>, {...}`
- `fn` **`try_get_cookie_ref`** — `pub fn try_get_cookie_ref<K>(&self, key: K) -> Option<&str> where K: AsRef<str>`
- `fn` **`get_cookie`** — `pub fn get_cookie<K>(&self, key: K) -> String where K: AsRef<str>, {...}`
- `fn` **`get_upgrade_type`** — `pub fn get_upgrade_type(&self) -> UpgradeType {...}`
- `fn` **`get_body_string`** — `pub fn get_body_string(&self) -> String {...}`
- `fn` **`try_get_body_json`** — `pub fn try_get_body_json<T>(&self) -> Result<T, serde_json::Error> where T: DeserializeOwned, {...}`
- `fn` **`get_body_json`** — `pub fn get_body_json<T>(&self) -> T where T: DeserializeOwned, {...}`
- `fn` **`matches_if_none_match`** — `pub fn matches_if_none_match(&self, current_etag: &str) -> bool {...}`
- `fn` **`is_ws_upgrade_type`** — `pub fn is_ws_upgrade_type(&self) -> bool {...}`
- `fn` **`is_h2c_upgrade_type`** — `pub fn is_h2c_upgrade_type(&self) -> bool {...}`
- `fn` **`is_tls_upgrade_type`** — `pub fn is_tls_upgrade_type(&self) -> bool {...}`
- `fn` **`is_unknown_upgrade_type`** — `pub fn is_unknown_upgrade_type(&self) -> bool {...}`
- `fn` **`is_enable_keep_alive`** — `pub fn is_enable_keep_alive(&self) -> bool {...}`
- `fn` **`is_disable_keep_alive`** — `pub fn is_disable_keep_alive(&self) -> bool {...}`
- `fn` **`try_get_query_front`** — `pub fn try_get_query_front<K>(&self, key: K) -> Option<RequestQuerysValueItem> where K: AsRef<str>, {...}`
- `fn` **`try_get_query_back`** — `pub fn try_get_query_back<K>(&self, key: K) -> Option<RequestQuerysValueItem> where K: AsRef<str>, {...}`
- `fn` **`try_get_query_size`** — `pub fn try_get_query_size<K>(&self, key: K) -> Option<usize> where K: AsRef<str>, {...}`
- `fn` **`has_query`** — `pub fn has_query<K>(&self, key: K) -> bool where K: AsRef<str>, {...}`
- `fn` **`get_query_front`** — `pub fn get_query_front<K>(&self, key: K) -> RequestQuerysValueItem where K: AsRef<str>, {...}`
- `fn` **`get_querys_size`** — `pub fn get_querys_size(&self) -> usize {...}`
- `fn` **`is_multipart_form_data`** — `pub fn is_multipart_form_data(&self) -> bool {...}`
- `fn` **`try_get_content_type`** — `pub fn try_get_content_type(&self) -> Option<String> {...}`
- `fn` **`try_get_content_type_parameter`** — `pub fn try_get_content_type_parameter<K>(&self, name: K) -> Option<String> where K: AsRef<str>, {...}`
- `fn` **`try_get_body_form_data`** — `pub fn try_get_body_form_data(&self) -> Option<Vec<BodyPart>> {...}`
- `fn` **`get_body_form`** — `pub fn get_body_form(&self) -> HashMapXxHash3_64<String, String> {...}`
- `fn` **`try_get_body_form_data_text`** — `pub fn try_get_body_form_data_text<K>(&self, name: K) -> Option<String> where K: AsRef<str>, {...}`

### `request::struct`

- `struct` **`RequestConfig`** — `pub struct RequestConfig {`
- `struct` **`Request`** — `pub struct Request {`

`RequestConfig` generated accessors:

```text
get_buffer_size / set_buffer_size
get_max_path_size / set_max_path_size
get_max_header_count / set_max_header_count
get_max_header_key_size / set_max_header_key_size
get_max_header_value_size / set_max_header_value_size
get_max_body_size / set_max_body_size
get_read_timeout_ms / set_read_timeout_ms
```

`Request` generated accessors include `get_method`, `get_host`, `get_version`, `get_path`, `get_querys`, `get_headers`, `get_body`, and mutable variants. The pipeline resets request state between keep-alive requests.

### `request::type`

- `type` **`RequestMethod`** — `pub type RequestMethod = Method;`
- `type` **`RequestHost`** — `pub type RequestHost = String;`
- `type` **`RequestVersion`** — `pub type RequestVersion = HttpVersion;`
- `type` **`RequestPath`** — `pub type RequestPath = String;`
- `type` **`RequestQuerysKey`** — `pub type RequestQuerysKey = String;`
- `type` **`RequestQuerysValue`** — `pub type RequestQuerysValue = VecDeque<RequestQuerysValueItem>;`
- `type` **`RequestQuerys`** — `pub type RequestQuerys = HashMapXxHash3_64<RequestQuerysKey, RequestQuerysValue>;`
- `type` **`RequestBody`** — `pub type RequestBody = Vec<u8>;`
- `type` **`RequestBodyString`** — `pub type RequestBodyString = String;`
- `type` **`RequestHeadersKey`** — `pub type RequestHeadersKey = String;`
- `type` **`RequestHeadersValueItem`** — `pub type RequestHeadersValueItem = String;`
- `type` **`RequestHeadersValue`** — `pub type RequestHeadersValue = VecDeque<RequestHeadersValueItem>;`
- `type` **`RequestHeaders`** — `pub type RequestHeaders = HashMapXxHash3_64<RequestHeadersKey, RequestHeadersValue>;`
- `type` **`RwLockReadGuardRequest`** — `pub type RwLockReadGuardRequest<'a> = RwLockReadGuard<'a, Request>;`
- `type` **`RwLockWriteGuardRequest`** — `pub type RwLockWriteGuardRequest<'a> = RwLockWriteGuard<'a, Request>;`
- `type` **`RequestQuerysValueItem`** — `pub type RequestQuerysValueItem = String;`

### `response::enum`

- `enum` **`ResponseError`** — `pub enum ResponseError {`

### `response::impl`

- `fn` **`set_reason_phrase`** — `pub fn set_reason_phrase(&mut self, val: impl AsRef<str>) -> &mut Self`
- `fn` **`set_body`** — `pub fn set_body(&mut self, val: impl AsRef<[u8]>) -> &mut Self`
- `fn` **`reset`** — `pub fn reset(&mut self) -> &mut Self {...}`
- `fn` **`try_get_header`** — `pub fn try_get_header<K>(&self, key: K) -> Option<ResponseHeadersValue> where K: AsRef<str>, {...}`
- `fn` **`get_header`** — `pub fn get_header<K>(&self, key: K) -> ResponseHeadersValue where K: AsRef<str>, {...}`
- `fn` **`try_get_header_front`** — `pub fn try_get_header_front<K>(&self, key: K) -> Option<ResponseHeadersValueItem> where K: AsRef<str>, {...}`
- `fn` **`get_header_front`** — `pub fn get_header_front<K>(&self, key: K) -> ResponseHeadersValueItem where K: AsRef<str>, {...}`
- `fn` **`try_get_header_back`** — `pub fn try_get_header_back<K>(&self, key: K) -> Option<ResponseHeadersValueItem> where K: AsRef<str>, {...}`
- `fn` **`get_header_back`** — `pub fn get_header_back<K>(&self, key: K) -> ResponseHeadersValueItem where K: AsRef<str>, {...}`
- `fn` **`has_header`** — `pub fn has_header<K>(&self, key: K) -> bool where K: AsRef<str>, {...}`
- `fn` **`has_header_value`** — `pub fn has_header_value<K, V>(&self, key: K, value: V) -> bool where K: AsRef<str>, V: AsRef<str>, {...}`
- `fn` **`get_headers_size`** — `pub fn get_headers_size(&self) -> usize {...}`
- `fn` **`try_get_header_size`** — `pub fn try_get_header_size<K>(&self, key: K) -> Option<usize> where K: AsRef<str>, {...}`
- `fn` **`get_header_size`** — `pub fn get_header_size<K>(&self, key: K) -> usize where K: AsRef<str>, {...}`
- `fn` **`get_headers_values_size`** — `pub fn get_headers_values_size(&self) -> usize {...}`
- `fn` **`get_body_string`** — `pub fn get_body_string(&self) -> String {...}`
- `fn` **`try_get_body_json`** — `pub fn try_get_body_json<T>(&self) -> Result<T, serde_json::Error> where T: DeserializeOwned, {...}`
- `fn` **`get_body_json`** — `pub fn get_body_json<T>(&self) -> T where T: DeserializeOwned, {...}`
- `fn` **`set_header`** — `pub fn set_header<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>, {...}`
- `fn` **`set_headers_batch`** — `pub fn set_headers_batch<K, V>(&mut self, pairs: &[(K, V)]) -> &mut Self where K: AsRef<str>, V: AsRef<str>`
- `fn` **`add_header`** — `pub fn add_header<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>, {...}`
- `fn` **`remove_header`** — `pub fn remove_header<K>(&mut self, key: K) -> &mut Self where K: AsRef<str>, {...}`
- `fn` **`remove_header_value`** — `pub fn remove_header_value<K, V>(&mut self, key: K, value: V) -> &mut Self where K: AsRef<str>, V: AsRef<str>, {...}`
- `fn` **`clear_headers`** — `pub fn clear_headers(&mut self) -> &mut Self {...}`
- `fn` **`try_get_cookies`** — `pub fn try_get_cookies(&self) -> Option<HashMapXxHash3_64<String, String>> {...}`
- `fn` **`get_cookies`** — `pub fn get_cookies(&self) -> HashMapXxHash3_64<String, String> {...}`
- `fn` **`try_get_cookie`** — `pub fn try_get_cookie<K>(&self, key: K) -> Option<String> where K: AsRef<str>, {...}`
- `fn` **`get_cookie`** — `pub fn get_cookie<K>(&self, key: K) -> String where K: AsRef<str>, {...}`
- `fn` **`build`** — `pub fn build(&mut self) -> ResponseData {...}`
- `fn` **`build_into`** — `pub fn build_into(&mut self, out: &mut Vec<u8>)`
- `fn` **`build_head`** — `pub fn build_head(&mut self) -> ResponseData {...}`
- `fn` **`build_head_into`** — `pub fn build_head_into(&mut self, out: &mut Vec<u8>)`

`build_into` and `build_head_into` append to a caller-owned buffer instead of allocating a separate response vector; `out` can still grow when its capacity is insufficient. Unlike `build` / `build_head`, the `_into` forms do not write generated default framing headers back into `Response::headers`. `build` / `build_into` never serialize bodies for `1xx`, `204`, `205`, or `304`; `205` emits `Content-Length: 0`.

### `response::struct`

- `struct` **`Response`** — `pub struct Response {`

### `response::type`

- `type` **`ResponseBody`** — `pub type ResponseBody = Vec<u8>;`
- `type` **`ResponseBodyString`** — `pub type ResponseBodyString = String;`
- `type` **`ResponseHeadersKey`** — `pub type ResponseHeadersKey = String;`
- `type` **`ResponseHeadersValueItem`** — `pub type ResponseHeadersValueItem = String;`
- `type` **`ResponseHeadersValue`** — `pub type ResponseHeadersValue = VecDeque<ResponseHeadersValueItem>;`
- `type` **`ResponseHeaders`** — `pub type ResponseHeaders = HashMapXxHash3_64<ResponseHeadersKey, ResponseHeadersValue>;`
- `type` **`ResponseVersion`** — `pub type ResponseVersion = HttpVersion;`
- `type` **`ResponseStatusCode`** — `pub type ResponseStatusCode = usize;`
- `type` **`ResponseReasonPhrase`** — `pub type ResponseReasonPhrase = String;`
- `type` **`ResponseData`** — `pub type ResponseData = Vec<u8>;`
- `type` **`ResponseDataString`** — `pub type ResponseDataString = String;`
- `type` **`RwLockReadGuardResponse`** — `pub type RwLockReadGuardResponse<'a> = RwLockReadGuard<'a, Response>;`
- `type` **`RwLockWriteGuardResponse`** — `pub type RwLockWriteGuardResponse<'a> = RwLockWriteGuard<'a, Response>;`

### `response::fn`

- `fn` **`default_content_type`** — `pub(crate) fn default_content_type() -> &'static str {...}`
- `fn` **`render_length`** — `pub(crate) fn render_length(length: usize, buffer: &mut [u8]) -> &str {...}`

### `response::const`

- `const` **`DEFAULT_CONTENT_TYPE_VALUE`** — `pub(crate) const DEFAULT_CONTENT_TYPE_VALUE: &str = "text/html; charset=utf-8";`

### `status::enum`

- `enum` **`Status`** — `pub enum Status {`

### `status::impl`

- `fn` **`is_continue`** — `pub fn is_continue(&self) -> bool {...}`
- `fn` **`is_reject`** — `pub fn is_reject(&self) -> bool {...}`

### `stream::fn`

- `fn` **`fill_chunked_request`** — `pub(super) async fn fill_chunked_request( reader: &mut PooledReader<'_>, request: &mut Request, config: &RequestConfig, ) -> Result<(), RequestError> {...}`
- `fn` **`expects_http_continue`** — `pub(super) fn expects_http_continue(request: &Request) -> bool {...}`
- `fn` **`take_read_buffer`** — `pub(crate) fn take_read_buffer(capacity: usize) -> Vec<u8> {...}`
- `fn` **`return_read_buffer`** — `pub(crate) fn return_read_buffer(buffer: Vec<u8>) {...}`

- `fn` **`take_header_entry`** — `pub(crate) fn take_header_entry() -> Option<(String, VecDeque<String>)> {...}`
- `fn` **`return_header_entry`** — `pub(crate) fn return_header_entry(entry: (String, VecDeque<String>)) {...}`

### `stream::impl`

- `fn` **`get_parsed_keep_alive`** — `pub fn get_parsed_keep_alive(&self) -> Option<bool>`
- `fn` **`is_keep_alive`** — `pub fn is_keep_alive(&self, keep_alive: bool) -> bool {...}`
- `fn` **`clear_cached_addrs`** — `pub fn clear_cached_addrs(&mut self)`
- `fn` **`get_request_target_slice`** — `pub fn get_request_target_slice(&self) -> Option<&str>`
- `fn` **`try_get_http_request`** — `pub async fn try_get_http_request(&mut self) -> Result<Request, RequestError> {...}`
- `fn` **`try_get_websocket_request`** — `pub async fn try_get_websocket_request(&mut self) -> Result<RequestBody, RequestError> {...}`
- `fn` **`try_fill_http_request`** — `pub async fn try_fill_http_request( &mut self, request: &mut Request, ) -> Result<(), RequestError> {...}`
- `fn` **`try_send`** — `pub async fn try_send<D>(&mut self, data: D) -> Result<(), ResponseError> where D: AsRef<[u8]>, {...}`
- `fn` **`send`** — `pub async fn send<D>(&mut self, data: D) where D: AsRef<[u8]>, {...}`
- `fn` **`try_send_list`** — `pub async fn try_send_list<I, D>(&mut self, data_iter: I) -> Result<(), ResponseError> where I: IntoIterator<Item = D>, D: AsRef<[u8]>, {...}`
- `fn` **`send_list`** — `pub async fn send_list<I, D>(&mut self, data_iter: I) where I: IntoIterator<Item = D>, D: AsRef<[u8]>, {...}`
- `fn` **`try_flush`** — `pub async fn try_flush(&mut self) -> Result<(), ResponseError> {...}`
- `fn` **`try_flush_write_buffer`** — `pub async fn try_flush_write_buffer(&mut self) -> Result<(), ResponseError>`
- `fn` **`try_send_response`** — `pub async fn try_send_response(&mut self, response: &mut Response) -> Result<(), ResponseError>`
- `fn` **`try_send_response_head`** — `pub async fn try_send_response_head(&mut self, response: &mut Response) -> Result<(), ResponseError>`
- `fn` **`shutdown`** — `pub async fn shutdown(&mut self) -> Result<(), io::Error>`
- `fn` **`flush`** — `pub async fn flush(&mut self) {...}`
- `fn` **`from_transport`** — `pub fn from_transport<T>(transport: T, request_config: RequestConfig, closed: bool) -> Self where T: Transport + 'static, {...}`
- `fn` **`new`** — `pub fn new(stream: TcpStream, request_config: RequestConfig, closed: bool) -> Self {...}`
- `fn` **`get_peer_addr`** — `pub fn get_peer_addr(&self) -> Result<SocketAddr, io::Error> {...}`
- `fn` **`get_local_addr`** — `pub fn get_local_addr(&self) -> Result<SocketAddr, io::Error> {...}`

`Stream::get_parsed_keep_alive() -> Option<bool>` returns the HTTP/1.x keep-alive decision computed from the last parsed request head, or `None` when parsing used a fallback path. It reports parser state; connection closure still follows the pipeline's keep-alive policy.

Minimal buffer-reusing response send:

```rust
let mut wire: Vec<u8> = Vec::new();
ctx.build_response_into(&mut wire); // core Context API
// Or send directly through the reusable stream buffer:
let result: Result<(), ResponseError> = ctx.try_send_response(stream).await;
```

`Response::set_headers_batch(&[(key, value)])` applies normal header validation while amortizing header-pool access.

### `stream::struct`

- `struct` **`Stream`** — `pub struct Stream {`
- `struct` **`PooledReader`** — `pub(crate) struct PooledReader<'a> {`

- `struct` **`WebSocketReadState`** — `pub(super) struct WebSocketReadState {`

### `stream::static`

- `static` **`READ_BUFFER_POOL`** — `pub(crate) static READ_BUFFER_POOL: RefCell<Vec<Vec<u8>>> = const { RefCell::new(Vec::new()) };`

- `static` **`HEADER_ENTRY_POOL`** — `pub(crate) static HEADER_ENTRY_POOL: RefCell<Vec<(String, VecDeque<String>)>> = const { RefCell::new(Vec::new()) };`

### `stream::trait`

- `trait` **`Transport`** — `pub trait Transport: AsyncRead + AsyncWrite + Debug + Unpin + Send + Sync {`

### `task::impl`

- `fn` **`new`** — `pub fn new(worker_count: usize) -> Self {...}`
- `fn` **`try_spawn_local`** — `pub fn try_spawn_local<F>(&self, index_opt: Option<usize>, hook: F) -> bool where F: Future<Output = ()> + Send + 'static, {...}`
- `fn` **`shutdown`** — `pub fn shutdown(&self) {...}`

### `task::struct`

- `struct` **`Task`** — `pub struct Task {`

### `task::type`

- `type` **`AsyncTask`** — `pub type AsyncTask = Pin<Box<dyn Future<Output = ()> + Send + 'static>>;`

### `upgrade_type::enum`

- `enum` **`UpgradeType`** — `pub enum UpgradeType {`

### `upgrade_type::impl`

- `fn` **`is_ws`** — `pub fn is_ws(&self) -> bool {...}`
- `fn` **`is_h2c`** — `pub fn is_h2c(&self) -> bool {...}`
- `fn` **`is_tls`** — `pub fn is_tls(&self) -> bool {...}`
- `fn` **`is_unknown`** — `pub fn is_unknown(&self) -> bool {...}`

### `websocket_frame::enum`

- `enum` **`WebSocketOpcode`** — `pub enum WebSocketOpcode {`

### `websocket_frame::impl`

- `fn` **`from_u8`** — `pub fn from_u8(opcode: u8) -> Self {...}`
- `fn` **`to_u8`** — `pub fn to_u8(&self) -> u8 {...}`
- `fn` **`is_control`** — `pub fn is_control(&self) -> bool {...}`
- `fn` **`is_data`** — `pub fn is_data(&self) -> bool {...}`
- `fn` **`is_continuation`** — `pub fn is_continuation(&self) -> bool {...}`
- `fn` **`is_text`** — `pub fn is_text(&self) -> bool {...}`
- `fn` **`is_binary`** — `pub fn is_binary(&self) -> bool {...}`
- `fn` **`is_close`** — `pub fn is_close(&self) -> bool {...}`
- `fn` **`is_ping`** — `pub fn is_ping(&self) -> bool {...}`
- `fn` **`is_pong`** — `pub fn is_pong(&self) -> bool {...}`
- `fn` **`is_reserved`** — `pub fn is_reserved(&self) -> bool {...}`
- `fn` **`decode_ws_frame`** — `pub fn decode_ws_frame<D>(data: D) -> Option<(WebSocketFrame, usize)> where D: AsRef<[u8]>, {...}`
- `fn` **`create_frame_list`** — `pub fn create_frame_list<D>(data: D) -> Vec<ResponseBody> where D: AsRef<[u8]>, {...}`
- `fn` **`sha1`** — `pub fn sha1<D>(data: D) -> [u8; 20] where D: AsRef<[u8]>, {...}`
- `fn` **`try_generate_accept_key`** — `pub fn try_generate_accept_key<K>(key: K) -> Option<String> where K: AsRef<str>, {...}`
- `fn` **`generate_accept_key`** — `pub fn generate_accept_key<K>(key: K) -> String where K: AsRef<str>, {...}`
- `fn` **`try_base64_encode`** — `pub fn try_base64_encode<D>(data: D) -> Option<String> where D: AsRef<[u8]>, {...}`
- `fn` **`base64_encode`** — `pub fn base64_encode<D>(data: D) -> String where D: AsRef<[u8]>, {...}`
- `fn` **`is_continuation_opcode`** — `pub fn is_continuation_opcode(&self) -> bool {...}`
- `fn` **`is_text_opcode`** — `pub fn is_text_opcode(&self) -> bool {...}`
- `fn` **`is_binary_opcode`** — `pub fn is_binary_opcode(&self) -> bool {...}`
- `fn` **`is_close_opcode`** — `pub fn is_close_opcode(&self) -> bool {...}`
- `fn` **`is_ping_opcode`** — `pub fn is_ping_opcode(&self) -> bool {...}`
- `fn` **`is_pong_opcode`** — `pub fn is_pong_opcode(&self) -> bool {...}`
- `fn` **`is_reserved_opcode`** — `pub fn is_reserved_opcode(&self) -> bool {...}`

### `websocket_frame::struct`

- `struct` **`WebSocketFrame`** — `pub struct WebSocketFrame {`

## Generated accessor inventory

`lombok-macros` generates the accessor surface below in addition to the hand-written methods above. Fields remain non-public; generated visibility follows the field attributes (`pub`, `pub(crate)`, or `pub(super)`), and `skip` suppresses the corresponding accessor.

| type | generated public surface |
|---|---|
| `BodyPart` | `new`; generated field accessors are `pub(super)`, not public. Public reads are hand-written `try_get_name`, `try_get_file_name`, `try_get_content_type`, `try_get_header`, `try_get_data`, and `try_get_text` |
| `CookieBuilder` | generated getters for all fields; generated public setters only for `name` and `value`. Attribute mutators such as `expires`, `max_age`, `domain`, `path`, `secure`, `http_only`, and `same_site` use `#[set(skip)]`; use the hand-written builder methods |
| `HttpUrlComponents` | generated public getters and setters for `protocol`, `host`, `port`, `path`, `query`, and `fragment` |
| `PanicData` | `new`; getters for `message`, `location`, `payload` |
| `Protocol` | `new` |
| `Request` | getters/setters for `method`, `host`, `version`, `path`, `querys`, `headers`, `body` |
| `RequestConfig` | `new`; getters/setters for `buffer_size`, `max_path_size`, `max_header_count`, `max_header_key_size`, `max_header_value_size`, `max_body_size`, `read_timeout_ms` |
| `Response` | getters/setters for `version`, `status_code`, `reason_phrase`, `headers`, `body`; `set_reason_phrase` and `set_body` are hand-written |
| `Stream` | public getters for `stream`, `request_config`, `closed`, `leftover`, `leftover_start`, `leftover_end`, `line_buffer`, `header_line_buffer`; public `set_closed`; other mutators are crate-internal |
| `Task` | getters/setters for `pool`, `counter`, `shutdown`, `notifies` |
| `WebSocketFrame` | getters for `fin`, `opcode`, `mask`, `payload_data` |

`Transport` requires `peer_addr` and `local_addr`. Its optional `as_any_mut`, `supports_direct_response`, and `poll_write_response` methods are `#[doc(hidden)]` extension points for structured HTTP/2 and HTTP/3 transports; ordinary consumers should not implement them unless providing such a transport.

### `chunked::const`

- `const` **`MAX_CHUNK_LINE_BYTES`** — `pub(crate) const MAX_CHUNK_LINE_BYTES: usize = 8 * 1024;`
- `const` **`MAX_CHUNK_EXTENSION_BYTES`** — `pub(crate) const MAX_CHUNK_EXTENSION_BYTES: usize = 64 * 1024;`
- `const` **`MAX_CHUNK_TRAILER_BYTES`** — `pub(crate) const MAX_CHUNK_TRAILER_BYTES: usize = 64 * 1024;`
- `const` **`INVALID_CHUNK`** — `pub(crate) const INVALID_CHUNK: RequestError = RequestError::HttpRead(HttpStatus::BadRequest);`
- `const` **`CHUNK_METADATA_TOO_LARGE`** — `pub(crate) const CHUNK_METADATA_TOO_LARGE: RequestError = RequestError::HeaderLineTooLong(HttpStatus::RequestHeaderFieldsTooLarge);`

### `chunked::fn`

- `fn` **`fill_chunked_body`** — `pub(crate) async fn fill_chunked_body<R>( reader: &mut R, body: &mut RequestBody, config: &RequestConfig, ) -> Result<(), RequestError> where R: AsyncBufReadExt + Unpin, {...}`

### `cookie::enum`

- `enum` **`CookieError`** — `pub enum CookieError {`

### `cookie::fn` (crate-internal)

`cookie::fn` is private and its validators are re-exported only with `pub(crate)`. They are not consumer API; use `CookieBuilder::build` / `try_build` and the public cookie parsers instead.

- `fn` **`is_cookie_name_valid`** — `pub fn is_cookie_name_valid(name: &str) -> bool {...}` (crate-internal)
- `fn` **`is_cookie_value_valid`** — `pub fn is_cookie_value_valid(value: &str) -> bool {...}` (crate-internal)
- `fn` **`is_cookie_attribute_valid`** — `pub fn is_cookie_attribute_valid(attribute: &str) -> bool {...}` (crate-internal)
- `fn` **`is_control_byte`** — `pub fn is_control_byte(byte: u8) -> bool {...}` (crate-internal)
- `fn` **`is_token_byte`** — `pub fn is_token_byte(byte: u8) -> bool {...}` (crate-internal)
