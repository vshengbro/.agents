> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.


> [!tip]
>
> `hyperlane` 框架需要显式调用 `run` 来完成服务启动。`run().await` 返回启动控制句柄或错误；它不会等待服务退出。

```rust
// 位于返回 Result<(), Box<ServerError>> 的异步函数中。
let control: ServerControlHook = server.run().await?;
```
