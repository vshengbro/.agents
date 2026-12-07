> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane-macros` 提供了请求过滤和拒绝的属性宏，可根据条件控制请求是否继续处理。

## filter（条件过滤）

当条件为 `true` 时继续执行，条件不满足时返回 `Status::Continue` 跳过当前处理：

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/filter")]
struct FilterRoute;

impl ServerHook for FilterRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[filter(ctx.get_request().get_method().is_get())]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // 只有 GET 请求到达这里
        Status::Continue
    }
}
```

## reject（条件跳过）

当条件为 `true` 时跳过当前函数并返回 `Status::Continue`；条件为 `false` 时继续执行。它不会强制关闭连接：

```rust
#[reject(ctx.get_request().get_method().is_post())]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // POST 请求会跳过当前函数，不会到达这里
    Status::Continue
}
```

## Host 过滤

Host 匹配使用完整 `Request::get_host()` 值并忽略 ASCII 大小写；端口属于该值，`example.com` 不会匹配 `example.com:8080`。`host` / `reject_host` 都支持逗号分隔的多个表达式。

### host — 仅匹配指定 Host

只有请求的 Host 头匹配指定值时才会执行：

```rust
#[route("/host-filter")]
struct HostFilterRoute;

impl ServerHook for HostFilterRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[host("example.com")]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // 只有 Host: example.com 的请求到达这里
        Status::Continue
    }
}
```

### reject_host — 跳过匹配指定 Host 的当前函数

当请求的 Host 头匹配指定值时跳过当前函数并返回 `Status::Continue`：

```rust
#[reject_host("blocked.com")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // Host: blocked.com 的请求会跳过当前函数
    Status::Continue
}
```

## Referer 过滤

匹配读取最后一个 `Referer` 字段值，按完整字符串区分大小写精确比较；它不是 origin、前缀或 URL 解析匹配。缺少 `Referer` 时 `referer` 跳过当前函数，`reject_referer` 继续执行。两者均支持多个表达式。

### referer — 仅匹配指定 Referer

只有请求的 Referer 头匹配指定值时才会执行：

```rust
#[route("/referer-filter")]
struct RefererFilterRoute;

impl ServerHook for RefererFilterRoute {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[referer("https://trusted-site.com")]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        // 只有从 trusted-site.com 来的请求到达这里
        Status::Continue
    }
}
```

### reject_referer — 跳过匹配指定 Referer 的当前函数

当请求的 Referer 头匹配指定值时跳过当前函数并返回 `Status::Continue`：

```rust
#[reject_referer("https://malicious.com")]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // 来自 malicious.com 的请求会跳过当前函数
    Status::Continue
}
```

## 与 prologue_macros 组合

```rust
#[prologue_macros(
    reject_host("spam.example.com"),
    filter(ctx.get_request().get_method().is_get()),
    response_body("filtered response"),
    send
)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```
