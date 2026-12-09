> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides route-parameter extraction attribute macros for retrieving parameter values from dynamic route URLs.

## Panicking Extraction

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/user/{id}")]
struct UserRoute;

impl ServerHook for UserRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[route_param("id" => id)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // id has type String (panics if unavailable)
        Status::Continue
    }
}
```

Multiple parameters are supported:

```rust
#[route("/user/{id}/post/{post_id}")]
struct UserPostRoute;

impl ServerHook for UserPostRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[route_param("id" => id, "post_id" => post_id)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

## Fallible Extraction (Returns Option)

```rust
#[try_get_route_param("id" => id)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // id has type Option<String>
    if let Some(user_id) = id {
        // Use user_id
    }
    Status::Continue
}
```

## Get All Route Parameters

```rust
#[route_params(params)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // params has type &HashMapXxHash3_64<String, String>
    Status::Continue
}
```

Multiple parameters are supported:

```rust
#[route_params(p1, p2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Dynamic Route Registration

Route parameters use `{param_name}` syntax in the path:

```rust
#[route("/user/{id}")]
struct UserRoute;

#[route("/post/{post_id}")]
struct PostRoute;

// Regex dynamic route: /user/{id:\\d+}
#[route("/user/{id:\\d+}")]
struct UserWithIdRoute;

// Trailing regex match: /files/{path:^.*$}
#[route("/files/{path:^.*$}")]
struct FileRoute;
```

> [!tip]
>
> - `{key}` — simple dynamic route matching one path segment
> - `{key:regex}` — regex dynamic route matching all remaining path segments when placed at the end of the path

Do not rely on registration order for overlapping patterns. Exact static routes win first; dynamic routes for the segment count are searched in `RoutePattern` order, then same-count regex routes in `RoutePattern` order, then shorter tail-regex routes. `RouteSegment` orders static literals before dynamic parameter names before regex segments, with lexical comparison inside each class. Dynamic/regex duplicate parsed patterns and invalid regexes are rejected; static duplicates are rejected only when the raw pattern strings match (so `/foo` and `foo` can both register). `Server::route` and `Server::handle_hook` unwrap the resulting error and panic.