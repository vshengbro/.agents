> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane` 框架提供了完整的 `Cookie` 处理功能，支持请求和响应中的 `Cookie` 操作。

## 请求 Cookie 操作

### 获取请求所有 Cookie

```rust
// 尝试获取请求所有 Cookie
let cookies: Option<HashMapXxHash3_64<String, String>> = ctx.get_request().try_get_cookies();
// 获取请求所有 Cookie（获取不到则 panic）
let cookies: HashMapXxHash3_64<String, String> = ctx.get_request().get_cookies();
```

### 获取请求特定 Cookie

```rust
// 尝试获取请求特定 Cookie
let cookie_value: Option<String> = ctx.get_request().try_get_cookie("session_id");
// 零分配借用 Cookie 值
let cookie_ref: Option<&str> = ctx.get_request().try_get_cookie_ref("session_id");
// 获取请求特定 Cookie（获取不到则 panic）
let cookie_value: String = ctx.get_request().get_cookie("session_id");
```

> [!tip]
>
> `Cookie` 名称通常是自定义的，所以使用字符串字面量。但对于标准的请求头操作，建议使用框架常量。

直接解析单个 `Cookie` 头并借用值：

```rust
let value: Option<&str> = Cookie::find_value("session_id=abc123; theme=dark", "session_id");
```

一次扫描多个名称，结果顺序与 `target_names` 一致：

```rust
let values: [Option<&str>; 2] =
    Cookie::find_values("session_id=abc123; theme=dark", ["session_id", "theme"]);
```

`find_value` / `find_values` 不分配 map，跳过无效名称和控制字节值，并保留首个有效匹配。`Cookie::parse` 返回去重后的 `HashMapXxHash3_64<String, String>`；需要全部 cookie 或错误可恢复处理时使用它。

验证：scratch consumer probe 已编译并运行 `find_values` 示例及 `CookieBuilder::try_build` 的无效名称/值拒绝路径；未进行浏览器 cookie 策略测试。

## 响应 Cookie 操作

### 设置响应 Cookie

#### 使用字符串直接设置

```rust
ctx.get_mut_response().set_header(SET_COOKIE, "session_id=abc123; Path=/; HttpOnly");
```

#### 使用 CookieBuilder 构建

```rust
let cookie_value: String = CookieBuilder::new("session_id", "abc123")
    .set_path("/")
    .http_only()
    .build();
ctx.get_mut_response().set_header(SET_COOKIE, &cookie_value);
```

### 设置多个 Cookie

```rust
let session_cookie: String = CookieBuilder::new("session_id", "abc123")
    .set_max_age(3600)
    .set_path("/")
    .http_only()
    .secure()
    .build();

let pref_cookie: String = CookieBuilder::new("user_pref", "dark_mode")
    .set_max_age(86400)
    .set_path("/")
    .build();

ctx.get_mut_response()
    .add_header(SET_COOKIE, &session_cookie)
    .add_header(SET_COOKIE, &pref_cookie);
```

## 属性宏写法

> [!tip]
>
> 可以使用 `#[request_cookie]` 或 `#[try_get_request_cookie]` 属性宏提取请求 Cookie。

### 获取特定 Cookie（安全方式）

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/cookie")]
struct CookieRoute;

impl ServerHook for CookieRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body(&format!("Session cookie: {session_cookie1_option:?}, {session_cookie2_option:?}"))]
    #[try_get_request_cookie("test1" => session_cookie1_option, "test2" => session_cookie2_option)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### 获取特定 Cookie（不安全方式，获取失败会 Panic）

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/cookie")]
struct CookieRoute;

impl ServerHook for CookieRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[response_body(&format!("Session cookie: {session_cookie1}, {session_cookie2}"))]
    #[request_cookie("test1" => session_cookie1, "test2" => session_cookie2)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### 获取所有 Cookie

> [!tip]
>
> 可以使用 `#[request_cookies]` 属性宏获取所有 Cookie，返回 `HashMapXxHash3_64<String, String>`。它调用 `Request::get_cookies()`，缺少 `Cookie` 请求头时会 panic；可恢复场景请使用 `Request::try_get_cookies()`。

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/cookies")]
struct CookiesRoute;

impl ServerHook for CookiesRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[request_cookies(cookie_value)]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // cookie_value is available as HashMapXxHash3_64<String, String>
        Status::Continue
    }
}
```

## CookieBuilder 方法

### 基本构建

```rust
let cookie: String = CookieBuilder::new("name", "value").build();
```

`build()` 在名称、值或属性无效时返回空字符串；需要区分具体错误时调用 `try_build() -> Result<String, CookieError>`。无效名称、控制字节、值中的 `;` / `,` / 引号 / 反斜杠，以及属性中的控制字节或 `;` 都会被拒绝。

### 设置属性

```rust
let cookie: String = CookieBuilder::new("session", "token123")
    .set_expires("Wed, 21 Oct 2025 07:28:00 GMT")
    .set_domain("example.com")
    .set_same_site("Strict")
    .set_max_age(3600)
    .set_path("/")
    .secure()
    .http_only()
    .build();
```

### 解析现有 Cookie

```rust
let cookie_builder: CookieBuilder = CookieBuilder::parse("name=value; Path=/; HttpOnly");
let rebuilt_cookie: String = cookie_builder.build();
```

## 基本使用示例

### 会话管理

```rust
// 响应设置Cookie
let session_cookie: String = CookieBuilder::new("session", "token123")
    .set_max_age(3600)
    .http_only()
    .secure()
    .build();
ctx.get_mut_response().set_header(SET_COOKIE, &session_cookie);
// 请求读取Cookie
if let Some(session) = ctx.get_request().try_get_cookie("session") {}
```

### 清除 Cookie

```rust
let clear_cookie: String = CookieBuilder::new("session", "")
    .set_max_age(0)
    .build();
ctx.get_mut_response().set_header(SET_COOKIE, &clear_cookie);
```
