# OpenAPI 3.1.0 metadata and serving

> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.

Source: `core/src/openapi/`, `macros/src/openapi/`, and `plugin/openapi/src/`.

Hyperlane has two cooperating OpenAPI surfaces:

- `hyperlane::openapi` registers compile-time endpoint metadata through `inventory`.
- `hyperlane-plugin-openapi` turns that metadata, or a manually built document, into pre-serialized `/openapi.json` and `/docs` responses.

`#[openapi]` does **not** register a route, install a hook, or initialize the plugin. Use `#[route]` for runtime routing and initialize `OpenApiPlugin` before `#[hyperlane(server: Server)]` installs `OpenapiHook`.

## Minimal usable example

```rust
use hyperlane::*;
use hyperlane_plugin_openapi::{OpenApiConfig, OpenApiPlugin, OpenApiSpec};

#[route("/users/{id:[0-9]+}")]
struct UserRoute;

/// Fetch one user.
///
/// Returns the user selected by the path parameter.
#[openapi(
    tag = "users",
    response(status = 404, description = "User not found"),
    response(
        status = 200,
        description = "User found",
        content_type = "application/json"
    )
)]
impl ServerHook for UserRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_get_method]
    #[try_get_route_param("id" => id)]
    #[response_status_code(200)]
    #[response_header(CONTENT_TYPE => APPLICATION_JSON)]
    #[response_body("{\"id\":1,\"name\":\"Ada\"}")]
    async fn handle(self, _stream: &mut Stream, _ctx: &mut Context) -> Status {
        let _: Option<String> = id;
        Status::Continue
    }
}

#[hyperlane(server: Server)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    let spec: OpenApiSpec = OpenApiSpec::from_inventory("Example API", "1.0.0");
    OpenApiPlugin::init(OpenApiConfig::from_spec(spec));

    let control: ServerControlHook = server.run().await?;
    control.wait().await;
    Ok(())
}
```

The macro reads the route path from `UserRoute::__HYPERLANE_ROUTE_PATH`, which `#[route]` generates as a hidden public associated constant. It infers the `get` method and required `id` path parameter from the handler attributes. The explicit `404` response is merged with the inferred `200` response.

Verification: the server example above is source-checked but was not recompiled against this baseline. Runtime metadata rendering, ETag, and prebuilt response bytes require separate probes; no HTTP listener was exercised.

## `#[openapi(...)]` syntax

The attribute accepts an `impl ServerHook`, a route struct, or a standalone function. A standalone function must provide `path = "..."`; structs and `impl ServerHook` items can inherit the `#[route]` path.

| option | form | meaning |
|---|---|---|
| `path` | `path = "/users/{id}"` | explicit route path expression |
| `method` | `method = "GET"` | one method; lowercased |
| `methods` | `methods("GET", "POST")` | method list; lowercased and deduplicated |
| `summary` | `summary = "Fetch user"` | operation summary |
| `description` | `description = "..."` | operation description |
| `operation_id` | `operation_id = "get_user"` | OpenAPI `operationId` |
| `tag` / `tags` | `tag = "users"`, `tags("users", "admin")` | grouping tags |
| `deprecated` | `deprecated`, `deprecated = false` | deprecation marker |
| `param` | `param(name = "id", location = "path", required = true, description = "...")` | parameter descriptor; `in` is an alias for `location` |
| `response` | `response(status = 404, description = "Not found", content_type = "application/json")` | response descriptor; optional `schema = Type` or `schema_json = "..."` adds a schema and implies JSON when `content_type` is omitted |
| `request_body` | `request_body = "application/json"` | request body media type |
| `request_schema` | `request_schema = CreateUser` | request schema from `Type::OPENAPI_SCHEMA_JSON`; implies JSON when no body media type is set |
| `request_schema_json` | `request_schema_json = "{\"type\":\"string\"}"` | raw request JSON Schema; implies JSON when no body media type is set |

Parameter locations are `path`, `query`, `header`, and `cookie`. Path parameters default to required; other locations default to optional. Response status is required; description defaults for common statuses and otherwise becomes `Response`.

### Inference rules

The macro inspects handler attributes directly and inside `prologue_macros` / `epilogue_macros`:

| handler attribute | inferred metadata |
|---|---|
| `is_get_method`, `is_post_method`, `is_put_method`, `is_delete_method`, `is_patch_method`, `is_head_method`, `is_options_method` | corresponding method |
| `methods(get, post)` | method list |
| `route_param` / `try_get_route_param` | required path parameter |
| `request_query` | required query parameter |
| `try_get_request_query` | optional query parameter |
| `request_header` | required header parameter |
| `try_get_request_header` | optional header parameter |
| `request_cookie` | required cookie parameter |
| `try_get_request_cookie` | optional cookie parameter |
| `request_body_json`, `try_get_request_body_json`, `request_body_json_result` | `application/json` request body |
| `response_status_code(201)` | response status `201` |
| `request_body(raw)` | `application/octet-stream` request body |
| `response_header(CONTENT_TYPE => APPLICATION_JSON)` | response content type `application/json`; also recognizes string literals and `TEXT_PLAIN`, `TEXT_HTML`, `APPLICATION_XML`, `TEXT_EVENT_STREAM` |
| `is_connect_method`, `is_trace_method` | corresponding method |

Arrow-key identifiers are lowercased and underscores become hyphens, matching header naming (`X_TRACE_ID` becomes `x-trace-id`). With no method, metadata defaults to `get`; with no response, it emits `200 OK`. Explicit options override or merge with inferred values; parameters deduplicate by `(name, location)` and responses by status.

## Compile-time JSON Schema derive

`#[derive(hyperlane::OpenApiSchema)]` supports structs and enums (not unions) and emits public associated constants `OPENAPI_SCHEMA_NAME: &'static str` and `OPENAPI_SCHEMA_JSON: &'static str`. It does not generate Serde implementations, register components, or alter runtime routing. The facade re-exports the derive, so `use hyperlane::*;` is sufficient.

```rust
// Source-checked shape; not compiled during this reconciliation.
#[derive(OpenApiSchema, serde::Serialize, serde::Deserialize)]
#[serde(rename_all = "camelCase")]
struct CreateUser {
    #[openapi_schema(description = "Display name", example = "Ada")]
    display_name: String,
    #[openapi_schema(format = "email")]
    email: Option<String>,
    #[serde(skip)]
    internal_id: u64,
}
```

Container `#[serde(rename_all = "...")]` and `#[openapi_schema(rename_all = "...")]` accept `lowercase`, `UPPERCASE`, `snake_case`, `SCREAMING_SNAKE_CASE`, `kebab-case`, `camelCase`, and `PascalCase`. Fields and variants accept `rename`, `skip`, `skip_serializing`, or `skip_deserializing`; `description`, `format`, `example`, and `nullable` are `openapi_schema` options. Doc comments supply descriptions, and `#[openapi_schema(description = "...")]` overrides them. `example` is a string, not an arbitrary JSON expression.

Supported type mappings include booleans, integers with integer formats, floats, strings/chars, `Option<T>` (optional field), references, slices/arrays/Vec/sets, tuples (`prefixItems`), maps (`additionalProperties` from the value type), and smart-pointer wrappers. Unknown named types become generic objects; the derive does not recursively inline other derived types or emit `$ref`/`components`. `format` and `example` are descriptive metadata, not validation constraints. `Option<T>` removes a struct field from `required` but does not automatically add null to its schema. Unit structs become objects, one-field tuple structs unwrap their field type, all-unit enums become string enums, and mixed enums use `oneOf` tagged by variant name. Named variant fields currently use their raw field names; do not assume container `rename_all` is applied inside them.

Attach a derived schema with:

```rust
// Source-checked shape; not compiled during this reconciliation.
#[openapi(
    path = "/users",
    request_schema = CreateUser,
    response(status = 201, schema = UserResponse)
)]
async fn create_user(_stream: &mut Stream, _ctx: &mut Context) -> Status {
    Status::Continue
}
```

Raw alternatives are `request_schema_json = "..."` and `response(status = 200, schema_json = "...")`. The renderer inserts the supplied schema under `content.<media_type>.schema`; it does not validate that the string is JSON Schema or populate `components`.

## Core metadata API

These types and functions are re-exported by `hyperlane-core` and the `hyperlane` facade.

```text
OpenApiParamMeta::new(name: &'static str, location: &'static str, required: bool, description: Option<&'static str>) -> Self
OpenApiResponseMeta::new(status: u16, description: &'static str, content_type: Option<&'static str>) -> Self
OpenApiResponseMeta::with_schema(self, Option<&'static str>) -> Self
OpenApiEndpointMeta::new(path: &'static str, methods: &'static [&'static str], summary: &'static str) -> Self
OpenApiEndpointMeta::with_description(self, Option<&'static str>) -> Self
OpenApiEndpointMeta::with_operation_id(self, Option<&'static str>) -> Self
OpenApiEndpointMeta::with_tags(self, &'static [&'static str]) -> Self
OpenApiEndpointMeta::with_parameters(self, &'static [OpenApiParamMeta]) -> Self
OpenApiEndpointMeta::with_responses(self, &'static [OpenApiResponseMeta]) -> Self
OpenApiEndpointMeta::with_request_body_content_type(self, Option<&'static str>) -> Self
OpenApiEndpointMeta::with_request_body_schema(self, Option<&'static str>) -> Self
OpenApiEndpointMeta::with_deprecated(self, bool) -> Self

collect_openapi_endpoints() -> Vec<&'static OpenApiEndpointMeta>
normalize_openapi_path(raw_path: &str) -> String
extract_openapi_path_params(raw_path: &str) -> Vec<String>
render_openapi_json(title: &str, version: &str) -> String
```

The metadata structs are `Clone + Copy`; their fields stay crate-private and generated getters are public. `OpenApiParamMeta` exposes `get_name`, `get_location`, `get_required`, and `try_get_description`. `OpenApiResponseMeta` exposes `get_status`, `get_description`, `try_get_content_type`, and `try_get_schema`. `OpenApiEndpointMeta` exposes `get_path`, `get_methods`, `get_summary`, `try_get_description`, `try_get_operation_id`, `get_tags`, `get_parameters`, `get_responses`, `try_get_request_body_content_type`, `try_get_request_body_schema`, and `get_deprecated`.

`collect_openapi_endpoints` sorts by path, method slice, then optional operation id. `normalize_openapi_path` removes inline regexes (`/users/{id:[0-9]+}` becomes `/users/{id}`). `extract_openapi_path_params` returns ordered unique names. `render_openapi_json` emits OpenAPI `3.1.0`, merges operations by normalized path and lowercase method, infers required path parameters, and uses `200 OK` when responses are absent.

## Plugin document builders

`hyperlane-plugin-openapi` exports:

- `OpenApiInfo`, `OpenApiServer`, `OpenApiParameter`, `OpenApiResponse`, `OpenApiOperation`, and `OpenApiSpec` document types with generated accessors.
- `OpenApiSpec::new(title, version)`, `with_description`, `with_server`, `with_operation(path, method, operation)`, `from_inventory`, and `with_discovered_routes`.
- `OpenApiOperation::new(summary)`, `with_description`, `with_operation_id`, `with_deprecated`, `with_request_body`, `with_tag`, `with_parameter`, and `with_response`.
- `OpenApiConfig::from_spec`, `with_spec_path`, and `with_docs_path`; `Default` serves `/openapi.json` and `/docs` with `Cache-Control: public, max-age=300`.
- `OpenApiPlugin::new`, `init`, `get`, `get_spec_etag`, `get_spec_wire`, and `get_docs_wire`.
- `OpenapiHook`, an attribute-registered request middleware at order `-52`.

`OpenApiSpec` and `OpenApiInfo` implement `Deserialize` / `Serialize`, as do the operation, parameter, response, and server types. A document can therefore be loaded with `serde_json::from_slice` without constructing private fields.

## Serving behavior

`OpenApiPlugin::init` compiles the document once: it serializes JSON, computes a strong quoted `XxHash3_64` ETag, and prebuilds the `200`, `304`, and docs wire responses. `OpenapiHook` handles exact `GET` and `HEAD` requests for the configured paths, sends the selected bytes, and returns `Status::Reject`; other requests return `Status::Continue`. `If-None-Match` supports exact tags, lists, `*`, and weak comparison. `with_docs_path(None)` disables the HTML endpoint.

The plugin source and tests build complete HTTP/1.1 wire responses. Do not assume the prebuilt bytes are a framework-neutral response object for every transport; verify any HTTP/2 or HTTP/3 deployment separately.
