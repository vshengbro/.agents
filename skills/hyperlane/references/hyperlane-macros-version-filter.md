> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane-macros` 提供了 HTTP 版本过滤属性宏，用于限制路由处理函数仅匹配特定 HTTP 协议版本。

## 版本过滤宏

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/http11-only")]
struct Http11Only;

impl ServerHook for Http11Only {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_http1_1_version]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

### 可用宏列表

| 宏名称                            | 匹配的 HTTP 版本     |
| --------------------------------- | -------------------- |
| `#[is_http0_9_version]`           | HTTP/0.9             |
| `#[is_http1_0_version]`           | HTTP/1.0             |
| `#[is_http1_1_version]`           | HTTP/1.1             |
| `#[is_http2_version]`             | HTTP/2               |
| `#[is_http3_version]`             | HTTP/3               |
| `#[is_http1_1_or_higher_version]` | HTTP/1.1 及以上版本  |
| `#[is_http_version]`               | 已知 HTTP 版本；不检查 `Upgrade` 头 |
| `#[is_unknown_version]`           | 无法识别的 HTTP 版本 |

## 标准 HTTP 请求过滤

`#[is_http_version]` 仅检查 `RequestVersion::is_http()`，即版本是否为已知 HTTP 版本。它不检查 `Upgrade` 头，因此 HTTP/1.1 上的 WebSocket、h2c 或 TLS 升级请求仍可能通过：

```rust
use hyperlane::*;
use hyperlane_macros::*;

#[route("/http-only")]
struct HttpOnly;

impl ServerHook for HttpOnly {
    async fn new(_: &mut Stream, _: &mut Context) -> Self {
        Self
    }

    #[is_http_version]
    async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
        Status::Continue
    }
}
```

> [!tip]
>
> `#[is_http_version]` **不接收参数**，只检查已知 HTTP 版本，不排除协议升级请求。需要匹配升级类型时使用 `is_*_upgrade_type` 宏。
