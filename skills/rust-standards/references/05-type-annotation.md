# 5. 规范强制要求

## 5.1 显式类型标注(强类型语言铁律)

在强类型语言中(尤其是 Rust),**所有变量、参数、返回值和闭包的参数等必须显式标注类型**。具体必须标注位置:

- `let` 绑定(包括 `let mut`)
- 函数签名(参数 + 返回值)
- `impl` 块内的方法签名
- `async fn` 的参数和返回
- 闭包参数
- 元组解构:`let (left, right): (Left, Right) = ...`
- 模式匹配臂内绑定

**禁止依赖自动类型推导**(如 `let items = Vec::new();` ❌ → 必须写为 `let items: Vec<T> = Vec::new();` ✅)。

## 5.2 命名规范

| 类别 | 命名法 | 示例 |
|------|--------|------|
| 变量名 | 蛇形 `snake_case` | `calculate_total_price` |
| 常量名 | 全大写下划线分隔 `UPPER_SNAKE_CASE` | `MAX_BUFFER_SIZE` |
| 函数名 | 蛇形 `snake_case` | `parse_user_input` |
| 结构体名 | 大驼峰 `CamelCase` | `UserProfile` |
| 枚举名 | 大驼峰 `CamelCase` | `ConnectionState` |
| trait 名 | 大驼峰 `CamelCase` | `Renderable` |
| 模块名 | 蛇形 `snake_case` | `user_auth` |
| 宏名 | 蛇形 `snake_case` | `my_macro!` |

**语义化命名禁止缩写** — 严禁使用字母、语义不明确的字符进行命名,必须使用语义化的英文单词。

## 5.3 闭包参数类型

任何 `API` 参数如果是闭包,闭包的参数部分需要显式注明参数的类型:

```rust
|width: W| {}
|(width, text): (W, T)| {}
|width: &W, text: &T| { ... }
```

## 5.4 format! 宏写法

`format!` 这类宏写法统一:

- **变量**使用 `{变量}` 形式(不要嵌在 `""` 之外),例如 `format!("{field}")`
- **函数或方法返回值**不需要写在 `"{}"` 里,写在 `""` 后面的参数位置,例如 `format!("{}", get_field())`

## 5.5 一次性变量不定义

如果变量只使用一次不要定义,直接将具体逻辑在使用的地方写。

## 5.6 函数式编程

尽量使用函数式编程。

## 5.7 禁止对外暴露自由 `pub fn`（强制收拢至结构体 / 枚举静态关联函数）

所有对外公开的函数禁止以顶层自由 `pub fn` 形式直接暴露，必须按功能职责分类收拢到对应领域的结构体或枚举上，作为静态关联函数（`Struct::fn` / `Enum::fn`）定义在 `impl.rs` 中：

- 若函数归属已有领域类型（结构体或枚举），直接挂在该类型的 `impl` 块中（如 `UiAutomator::...`、`DesktopInstaller::...`）。
- 若一组相关无状态工具函数不归属具体实例类型，必须定义 **零大小命名空间结构体**（在 `struct.rs` 中定义 `#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)] pub struct Foo;`，在 `impl.rs` 中实现 `impl Foo { pub fn ... }`）。
- 仅 crate 内部可见的 `pub(crate) fn` / `pub(super) fn` 与私有 `fn` 可按模块需要保留在 `fn.rs`。
- 唯一豁免：Rust 语言或 FFI/WASM 运行时强制要求自由函数形态的入口，即 `#[proc_macro]` / `#[proc_macro_attribute]` / `#[proc_macro_derive]`、`#[wasm_bindgen]`、`#[no_mangle]` / `#[unsafe(no_mangle)]`、`pub extern "..." fn`、`fn main()`，以及 `tests/` 与 `#[cfg(test)]` 块。

调用方式：`Hook::factory()`。校验脚本：`scripts/verify_no_pub_free_fn.py`。
