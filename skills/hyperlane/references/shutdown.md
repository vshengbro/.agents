> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.


> [!tip]
>
> `hyperlane` 框架支持优雅停机：通过 `ServerControlHook::shutdown().await` 请求停止。

```rust
// 位于返回 Result<(), Box<ServerError>> 的异步函数中。
let control: ServerControlHook = server.run().await?;
control.shutdown().await;
```
