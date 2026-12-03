> Source baseline: Hyperlane `23.3.0` / `abd761daac7e6f06e1055fb632e9673cfcecc825`.


> [!tip]
>
> `hyperlane` 框架支持优雅停机：通过 `ServerControlHook::shutdown().await` 请求停止。

```rust
// 位于返回 Result<(), Box<ServerError>> 的异步函数中。
let control: ServerControlHook = server.run().await?;
control.shutdown().await;
```
