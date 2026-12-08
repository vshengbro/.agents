> Source baseline: Hyperlane `23.6.0` / `2748202b1b32b42730b1be121cf45ae4b7aa44d3`.


> [!tip]
>
> `hyperlane-macros` provides attribute macros for extracting context attributes, panic data, and request-error data.

## Context Attribute Extraction

### Panicking Extraction

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/attr")]
struct AttrRoute;

impl ServerHook for AttrRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[attribute("key" => value: String)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // value has type String (panics if unavailable)
        Status::Continue
    }
}
```

Global constants are supported as keys:

```rust
const ATTR_KEY: &str = "user_id";

#[attribute(ATTR_KEY => user_id: String)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

Multiple parameters are supported:

```rust
#[attribute("key1" => attr1: String, "key2" => attr2: i32)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### Fallible Extraction (Returns Option)

```rust
#[try_get_attribute("key" => value: String)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // value has type Option<String>
    if let Some(v) = value {
        // Use v
    }
    Status::Continue
}
```

### Get All Attributes

```rust
#[attributes(all_attrs)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // all_attrs has type &ThreadSafeAttributeStore
    Status::Continue
}
```

Multiple parameters are supported:

```rust
#[attributes(attrs1, attrs2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## Panic Data Extraction

### Fallible Extraction (Returns Option)

```rust
#[try_get_task_panic_data(panic_data)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // panic_data has type Option<PanicData>
    if let Some(data) = panic_data {
        // Handle the panic data
    }
    Status::Continue
}
```

### Panicking Extraction

```rust
#[task_panic_data(panic_data)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // panic_data has type PanicData (panics if unavailable)
    Status::Continue
}
```

## Request Error Data Extraction

### Fallible Extraction (Returns Option)

```rust
#[try_get_request_error_data(error_data)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // error_data has type Option<RequestError>
    if let Some(error) = error_data {
        // Handle the error
    }
    Status::Continue
}
```

### Panicking Extraction

```rust
#[request_error_data(error_data)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // error_data has type RequestError (panics if unavailable)
    Status::Continue
}
```

> [!tip]
>
> Panic data and request-error data are typically used in the `#[task_panic]` and `#[request_error]` hooks to retrieve exception information.