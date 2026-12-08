> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane` supports temporary context attributes stored as `key-value` pairs for the lifetime of a complete request and response.
> Stored `value` types must implement the `Any + Send + Sync + Clone` `trait` bounds.

### Set a Temporary Context Attribute

```rust
ctx.set_attribute("key", "value");
```

### Get a Temporary Context Attribute

```rust
// Clone the value
let value: Option<String> = ctx.try_get_attribute("key");
// Borrow the stored value without cloning
let value_ref: Option<&String> = ctx.try_get_attribute_ref("key");
```

### Remove a Temporary Context Attribute

```rust
ctx.remove_attribute("key");
```

### Clear Temporary Context Attributes

```rust
ctx.clear_attribute();
```

### Attribute Macro Forms

> [!tip]
>
> Use `#[attribute]`, `#[try_get_attribute]`, or `#[attributes]` to extract context attributes.

#### Get Attributes Safely (Returns Option)

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/attribute")]
struct AttributeRoute;

impl ServerHook for AttributeRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[try_get_attribute("key" => value: String)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        if let Some(v) = value {
            // use v
        }
        Status::Continue
    }
}
```

#### Get Attributes with Panic on Failure

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/attribute")]
struct AttributeRoute;

impl ServerHook for AttributeRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[attribute("key" => value: String)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // value is available directly
        Status::Continue
    }
}
```

### Additional Examples

#### Set a Closure

> [!tip]
>
> Closures must implement `Send + Sync` to satisfy the `trait` bounds for cross-thread calls.
> Storing functions in `value` is not recommended; this is only an example

> [!warning]
>
> A stored `value` must implement the `AnySendSyncClone` trait (`Any + Send + Sync + Clone`).
> Primitive types such as `String`, `i32`, and `Vec<u8>` already implement this trait.
> Closure types must implement `Clone` manually; storing functions is not recommended.

**This example gets attributes safely**

```rust
ctx.set_attribute("key", "value");
if let Some(value) = ctx.try_get_attribute::<String>("key") {
    println!("value: {value}");
}
```

**This example gets attributes with panic on failure**

```rust
ctx.set_attribute("key", "value");
let value: String = ctx.get_attribute("key");
```