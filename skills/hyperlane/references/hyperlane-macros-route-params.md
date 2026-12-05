> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.


> [!tip]
>
> `hyperlane-macros` 提供了路由参数提取属性宏，用于从动态路由 URL 中提取参数值。

## 不安全获取（获取不到 panic）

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
        // id 类型为 String（获取不到则 panic）
        Status::Continue
    }
}
```

支持多参数：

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

## 安全获取（返回 Option）

```rust
#[try_get_route_param("id" => id)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // id 类型为 Option<String>
    if let Some(user_id) = id {
        // 使用 user_id
    }
    Status::Continue
}
```

## 获取所有路由参数

```rust
#[route_params(params)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    // params 类型为 &HashMapXxHash3_64<String, String>
    Status::Continue
}
```

支持多参数：

```rust
#[route_params(p1, p2)]
async fn handle(self, stream: &mut Stream, ctx: &mut Context) -> Status {
    Status::Continue
}
```

## 动态路由注册

路由参数在路径中使用 `{param_name}` 语法：

```rust
#[route("/user/{id}")]
struct UserRoute;

#[route("/post/{post_id}")]
struct PostRoute;

// 正则表达式动态路由：/user/{id:\\d+}
#[route("/user/{id:\\d+}")]
struct UserWithIdRoute;

// 尾部正则匹配：/files/{path:^.*$}
#[route("/files/{path:^.*$}")]
struct FileRoute;
```

> [!tip]
>
> - `{key}` — 朴素动态路由，匹配一个路径段
> - `{key:regex}` — 正则动态路由，在路径末尾时匹配后续所有路径段
