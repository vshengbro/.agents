> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.


> [!warning]
>
> **HEAD-aware sending:** prefer `ctx.try_send_response(stream).await` or
> `ctx.build_response()`. They use the original wire method, so middleware
> rewrites do not turn HEAD into a body response. HEAD sends no body, but a
> nonempty, non-SSE, unencoded representation may generate `Content-Length`.
> `Response::build()` / `build_into()` also omit bodies for `1xx`, `204`, `205`,
> and `304`. No-argument `#[send]` / `#[try_send]` call
> `ctx.try_send_response(stream)`; explicit-argument forms send the expression
> verbatim. See [Wire behaviour](wire-behaviour.md).

> [!tip]
>
> `Response` 默认使用 `Http1_1` 和状态码 `200`。`ctx.get_response()` 返回当前响应状态；`ctx.get_mut_response()` 用于修改。`build()` / `build_into()` 或发送方法负责序列化为 wire bytes。

> [!tip]
>
> `Context` exposes `get_response()` / `get_mut_response()` and generated response-field accessors; it does not flatten child methods such as `get_status_code` onto `Context`. Use `ctx.get_response().get_status_code()` and `ctx.get_mut_response().set_status_code(...)`. `build()` / `build_into()` or the send methods serialize the response to wire bytes.

### 获取响应

#### 获取 `response`

```rust
let response: &Response = ctx.get_response();
```

#### 获取响应版本

```rust
let version: &ResponseVersion = ctx.get_response().get_version();
```

#### 获取响应状态码

```rust
let status_code: ResponseStatusCode = ctx.get_response().get_status_code();
```

#### 获取响应原因短语

```rust
let reason_phrase: &ResponseReasonPhrase = ctx.get_response().get_reason_phrase();
```

#### 获取完整响应头

```rust
let headers: &ResponseHeaders = ctx.get_response().get_headers();
```

#### 获取某个响应头

```rust
// 尝试获取响应头
let value: Option<ResponseHeadersValue> = ctx.get_response().try_get_header(CONTENT_TYPE);
// 获取响应头（获取不到则panic）
let value: ResponseHeadersValue = ctx.get_response().get_header(CONTENT_TYPE);
```

#### 获取响应头的第一个值

```rust
// 尝试获取响应头的第一个值
let header_value: Option<ResponseHeadersValueItem> = ctx.get_response().try_get_header_front(CONTENT_TYPE);
// 获取响应头的第一个值（获取不到则panic）
let header_value: ResponseHeadersValueItem = ctx.get_response().get_header_front(CONTENT_TYPE);
```

#### 获取响应头的最后一个值

```rust
// 尝试获取响应头的最后一个值
let header_value: Option<ResponseHeadersValueItem> = ctx.get_response().try_get_header_back(CONTENT_TYPE);
// 获取响应头的最后一个值（获取不到则panic）
let header_value: ResponseHeadersValueItem = ctx.get_response().get_header_back(CONTENT_TYPE);
```

#### 检查是否存在特定响应头

```rust
let has_header: bool = ctx.get_response().has_header(CONTENT_TYPE);
```

#### 检查响应头是否包含特定值

```rust
let has_value: bool = ctx.get_response().has_header_value(CONTENT_TYPE, APPLICATION_JSON);
```

#### 获取响应头数量

```rust
let headers_count: usize = ctx.get_response().get_headers_size();
```

#### 获取响应头值的数量

```rust
// 尝试获取响应头值的数量
let header_count: Option<usize> = ctx.get_response().try_get_header_size(CONTENT_TYPE);
// 获取响应头值的数量（获取不到则panic）
let header_count: usize = ctx.get_response().get_header_size(CONTENT_TYPE);
```

#### 获取所有响应头值的总数量

```rust
let total_values: usize = ctx.get_response().get_headers_values_size();
```

#### 获取响应体

```rust
let body: &ResponseBody = ctx.get_response().get_body();
```

#### 获取 `string` 格式的响应体

```rust
let body: String = ctx.get_response().get_body_string();
```

#### 获取 `json` 格式的响应体

```rust
// 反序列化响应体
let body: Result<T, serde_json::Error> = ctx.get_response().try_get_body_json::<T>();
// 反序列化响应体（反序列化失败则panic）
let body: T = ctx.get_response().get_body_json::<T>();
```

### 设置响应

#### 设置 `response`

```rust
ctx.set_response(Response::default());
```

#### 设置响应版本

```rust
ctx.get_mut_response().set_version(HttpVersion::Http1_1);
```

#### 设置响应状态码

```rust
ctx.get_mut_response().set_status_code(200);
```

#### 设置响应原因短语

```rust
ctx.get_mut_response().set_reason_phrase("OK");
```

#### 设置响应体

```rust
ctx.get_mut_response().set_body("Hello World");
```

#### 设置（添加）响应头

> [!tip]
>
> `hyperlane` 框架对响应头的 `key` 是不做大小写处理的，建议使用框架定义的常量。

```rust
ctx.get_mut_response().add_header(SERVER, "hyperlane");
```

#### 设置（替换）响应头

```rust
ctx.get_mut_response().set_header(CONTENT_TYPE, APPLICATION_JSON);
```

#### 批量设置（替换）响应头

```rust
ctx.get_mut_response()
    .set_headers_batch(&[(CONTENT_TYPE, APPLICATION_JSON), (SERVER, HYPERLANE)]);
```

#### 移除响应头

```rust
ctx.get_mut_response().remove_header(CONTENT_TYPE);
```

#### 移除响应头的特定值

```rust
ctx.get_mut_response().remove_header_value(CONTENT_TYPE, APPLICATION_JSON);
```

#### 清空所有响应头

```rust
ctx.get_mut_response().clear_headers();
```

## 属性宏写法

> [!tip]
>
> `hyperlane` 框架提供了属性宏来简化响应信息的设置，可以在 `handle` 方法上使用属性宏自动设置响应信息。

### 设置响应状态码

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/response_status_code")]
struct ResponseStatusCodeRoute;

impl ServerHook for ResponseStatusCodeRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_status_code(200)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### 设置响应版本

```rust
#[response_version(HttpVersion::Http1_1)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### 设置响应原因短语

```rust
#[response_reason_phrase("OK")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### 设置响应头

> [!tip]
>
> `#[response_header]` 属性宏支持两种语法：
>
> - `KEY => VALUE`：替换（set）操作，替换同名响应头的值。
> - `KEY, VALUE`：添加（add）操作，保留同名响应头的现有值。

#### 替换响应头（set 操作）

```rust
#[response_header(SERVER => HYPERLANE)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

#### 添加响应头（add 操作）

```rust
#[response_header(SET_COOKIE, "session_id=abc123")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### 设置响应体

```rust
#[response_body("Hello World")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### 清空所有响应头

```rust
#[clear_response_headers]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

### 转字符串

#### 通过 `to_string`

> [!tip]
>
> 将获得完整的原始结构体字符串结构。

```rust
ctx.get_response().to_string();
```
