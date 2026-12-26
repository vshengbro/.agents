# 3. 架构设计原则

## 3.1 SOLID 原则

优先遵循 **SOLID** 设计原则:

- **S** - 单一职责(Single Responsibility Principle)
- **O** - 开闭原则(Open/Closed Principle)
- **L** - 里氏替换(Liskov Substitution Principle)
- **I** - 接口隔离(Interface Segregation Principle)
- **D** - 依赖倒置(Dependency Inversion Principle)

## 3.2 领域驱动设计(DDD)

使用 **领域驱动设计(DDD)** 组织模块:

- 分离核心域(domain)、应用服务(application)、基础设施(infrastructure)、接口适配器(adapter)

## 3.3 抽象与解耦

- 高层次抽象通过 `trait` 实现,解耦具体实现。
- **共享基础类型** 模式下,下游 crate 直接 `pub use 上游::*;` 把上游全部 re-export 出去,方便用户单点导入。

## 3.4 blanket impl 位置

trait 的 **blanket impl** 放在 `impl.rs` 顶部(即 `impl<T> SomeTrait for T where T: Bound {}` 这种"为所有满足约束的类型实现 trait"的 impl),优先于具体类型的 impl。

## 3.5 最小唯一 API 与 1.0 前直接破坏性变更

- **最小唯一公开面**：新增公开符号前先检索现有 API；每项能力只提供一套最小、语义清晰且唯一的公开 API，避免为了迎合不同调用习惯而并存等价别名、薄封装函数或重复入口；非必要符号按既有可见性规则收窄为 `pub(crate)` 或私有，模块放置遵守 §1 目录规范。
- **1.0 前项目直接破坏性演进**：处于 `0.x`（pre-1.0）阶段的 crate 或 monorepo，当现有类型、方法签名或模块边界存在设计缺陷时，优先直接执行破坏性变更并在同一次连贯改动中同步更新所有调用方、文档与 `tests/`，不保留多余的兼容包装层或双轨接口。
- **兼容边界隔离**：仅当已进入稳定发布周期或存在明确外部契约要求时才考虑兼容层，且必须将兼容逻辑隔离在清晰边界内，不污染核心领域模型（协作迭代原则见 [19-ai-iteration.md](19-ai-iteration.md) §19.5）。
