> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.


> [!tip]
>
> `hyperlane` 框架需要显式调用 `run` 来完成服务启动。`run().await` 返回启动控制句柄或错误；它不会等待服务退出。

```rust
// 位于返回 Result<(), Box<ServerError>> 的异步函数中。
let control: ServerControlHook = server.run().await?;
```
