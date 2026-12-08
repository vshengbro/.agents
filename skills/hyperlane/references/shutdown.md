> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.


> [!tip]
>
> `hyperlane` 框架支持优雅停机：通过 `ServerControlHook::shutdown().await` 请求停止。

```rust
// 位于返回 Result<(), Box<ServerError>> 的异步函数中。
let control: ServerControlHook = server.run().await?;
control.shutdown().await;
```
