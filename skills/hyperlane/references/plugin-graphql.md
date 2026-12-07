# hyperlane-plugin-graphql

> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.

Source: `plugin/graphql/src/`.

The plugin provides GraphQL-over-HTTP `GET` / `POST`, root query and mutation resolvers, aliases, variables, nested selection projection, a bounded parsed-AST cache, and depth/field/query-size limits. `GraphqlHook` is attribute-registered at request-middleware order `-62`; initialize the singleton before `#[hyperlane(server: Server)]` installs it.

## Minimal usable example

```rust
use hyperlane::*;
use hyperlane_macros::*;
use hyperlane_plugin_graphql::{GraphqlConfig, GraphqlPlugin};
use serde_json::{Value, json};

#[hyperlane(server: Server)]
#[tokio::main]
async fn main() -> Result<(), Box<ServerError>> {
    let plugin: GraphqlPlugin = GraphqlPlugin::new(
        GraphqlConfig::default()
            .with_endpoint("/graphql")
            .with_max_depth(16)
            .with_max_fields(64),
    )
    .with_query("user", |args: &hyperlane_plugin_graphql::GraphqlFieldArgs| {
        let id: i64 = args.arg_i64("id").unwrap_or(0);
        Ok(json!({ "id": id, "name": "Ada", "private": "hidden" }))
    })
    .with_mutation("ping", |args: &hyperlane_plugin_graphql::GraphqlFieldArgs| {
        Ok(json!(args.arg_str("msg").unwrap_or("pong")))
    });

    GraphqlPlugin::init(plugin);
    let control: ServerControlHook = server.run().await?;
    control.wait().await;
    Ok(())
}
```

A client can then send:

```json
{"query":"query GetUser($id: Int) { user(id: $id) { id name } }","variables":{"id":7}}
```

`GraphqlRequest` implements `Deserialize` / `Serialize`; its fields are private, so external code should decode it with `serde_json` rather than struct-literal construction.

Verification: a scratch consumer probe compiled the builder shape, decoded a request with variables, executed the resolvers, and asserted projection plus same-response-key overwrite behavior; it did not start an HTTP listener.

## Resolver arguments

`GraphqlFieldArgs` exposes borrowed accessors and typed helpers:

```text
get_arguments(&self) -> &BTreeMap<String, Value>
get_variables(&self) -> &Map<String, Value>
arg(&self, name: &str) -> Option<&Value>
arg_str(&self, name: &str) -> Option<&str>
arg_i64(&self, name: &str) -> Option<i64>
```

`FnGraphqlResolver<F>` adapts any `F: Fn(&GraphqlFieldArgs) -> Result<Value, String> + Send + Sync + 'static`. Custom resolvers implement `GraphqlResolver::resolve(&self, &GraphqlFieldArgs) -> Result<Value, String>`.

## Configuration and execution API

`GraphqlConfig::default()` uses `/graphql`, depth `16`, field count `64`, query size `64 KiB`, and `allow_get = true`. Builders are `with_endpoint`, `with_max_depth`, and `with_max_fields`; generated accessors cover all fields, including `max_query_bytes` and `allow_get`.

`GraphqlPlugin` exposes `new`, `with_query`, `with_mutation`, `init`, `get`, `endpoint`, `execute`, and `handle_http_request`. `execute(&GraphqlRequest, allow_mutation)` returns `GraphqlResponse`; `handle_http_request(&hyperlane::Request)` returns `(HttpStatus, Vec<u8>)`.

`POST` accepts a JSON `GraphqlRequest` and permits mutations. `GET` reads the first `query` query parameter and never permits mutations. Other methods return `405`; malformed JSON or a missing GET query returns `400`. The hook sends the response and returns `Status::Reject`; non-GraphQL paths remain `Status::Continue`.

## Parser and cache behavior

`parse_graphql_document(query: &str, vars: &Map<String, Value>, max_depth: usize, max_fields: usize) -> Result<ParsedOperation, String>` and the exported `OperationKind`, `FieldSelection`, and `ParsedOperation` types expose parsing. `FieldSelection::response_key` returns the alias when present, otherwise the field name. Parsed operations are cached by exact query text in 16 shards with 64 entries per shard; eviction is FIFO per shard. Resolver results are projected onto the requested nested selection. Distinct aliases for the same field are preserved; when selections produce the same response key, the later value overwrites the earlier one at both top-level and nested projection.
