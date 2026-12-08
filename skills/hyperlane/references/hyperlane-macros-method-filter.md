> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides HTTP method filter attribute macros that restrict route handlers to specific HTTP methods. A mismatch returns `Status::Continue` immediately and skips the current processing logic.

## Single-Method Filtering

Use attribute macros named `is_${method}_method` to restrict a function to a specific HTTP method:

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/get-only")]
struct GetOnly;

impl ServerHook for GetOnly {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_get_method]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### Available Macros

| Macro                   | Matching HTTP Method |
| ---------------------- | ---------------- |
| `#[is_get_method]`     | GET              |
| `#[is_post_method]`    | POST             |
| `#[is_put_method]`     | PUT              |
| `#[is_delete_method]`  | DELETE           |
| `#[is_patch_method]`   | PATCH            |
| `#[is_head_method]`    | HEAD             |
| `#[is_options_method]` | OPTIONS          |
| `#[is_connect_method]` | CONNECT          |
| `#[is_trace_method]`   | TRACE            |
| `#[is_unknown_method]` | Non-standard unknown method |

## Multi-Method Filtering

Use `#[methods(method1, method2, ...)]` to match multiple HTTP methods at once, with method names written as lowercase identifiers:

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/get-or-post")]
struct GetOrPost;

impl ServerHook for GetOrPost {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[methods(get, post)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

> [!tip]
>
> `#[methods]` arguments are Rust identifiers, **not strings**. Use `#[methods(get, post)]`, not `#[methods("GET", "POST")]`.

## Usage in impl Blocks

These macros can also be used on methods in `impl` blocks:

```rust
impl GetOrPost {
    #[is_get_method]
    async fn handle_get(&self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }

    #[methods(post, put)]
    async fn handle_post_or_put(&self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

## Usage in Standalone Functions

Method-filter macros can be used on standalone functions (not `ServerHook` implementations):

```rust
#[is_get_method]
async fn standalone_handler(stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Combining with prologue_macros

```rust
#[prologue_macros(is_post_method, response_body("created"), send)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```