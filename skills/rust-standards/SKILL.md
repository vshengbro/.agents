---
name: rust-standards
description: 'Rust 开发规范(最高优先级,与任何 skill 冲突时以此为准)。**任何写 / 改 / 审查 Rust 代码、`.rs` 文件、`Cargo.toml`、cargo 命令、euv / hyperlane / wasm / proc-macro / ServerHook / Signal 的任务,在写第一行代码 / 第一次回答之前必须 `skill_view("rust-standards")` —— 不靠 description 软触发。不加载本 skill 写出的 Rust 代码会被开发者 review 直接驳回,不得 commit / push / 提 PR**。互锁:euv 任务必同时加载 `euv`。**完工闭环**(user 钦定):编码后**必须**跑 `python3 scripts/rust_pre_commit.py <repo>` 直到 exit 0,commit 时由 `~/.git-hooks/pre-commit` 强制 gate 新引入违规(只挡 staged 文件,不拦历史债)。适用于:新项目脚手架、现有 Rust 代码维护、PR 审查、重构、模块划分、命名、错误处理、性能优化、依赖管理、测试策略。涵盖硬性规则:9 种关键字文件纯净 / raw identifier / mod.rs 三段式 / lib.rs 集中导入 / 显式类型 / 泛型 where / WASM 禁 inline / fmt 双幂等 / 测试放 tests/。'
---

# Rust 开发规范

## Index

⚠️ 强制加载声明(本节每次会话必须读) · 调用时机(强制规则) · 角色定位 · Mutual-Lock Routing(把 description 的互锁写明) · 检索方式(优先用这个) · ctares 仓事实(workspace 形状 / audit 基线 / crate sync vs bump) · 可复用模板 · 可复用脚本 · 关键硬性规则(快速记忆) · 跨章节冲突时 · Pre-commit 必跑(单条命令,自动 loop) · 进程级全局 + `unsafe impl Sync` = 真 UB,并行测试会崩 · 密码学/签名代码:自研实现必须配标准向量 · 端到端验签测试:真实 fixture + 现算的输入

## ⚠️ 强制加载声明(本节每次会话必须读)

**本 skill 是 Rust 代码开发的硬性 gate。** 不读本 skill 直接写 Rust 代码 = 开发者 review 直接驳回,PR 不得合并。

### 🚨 Rust 编码 loop 硬性规则(user 钦定)

**写任何 Rust 代码,AI agent 必须遵守此闭环:**

1. **编码前**:`skill_view("rust-standards")` 加载本 skill + 互锁 skills(euv/hyperlane 按需)。**没读 = 不能写**。
2. **编码后立即**(不得 commit 之前):跑 `python3 ~/.agents/skills/rust-standards/scripts/rust_pre_commit.py <repo>`。
3. **如果 exit 非零**:这是 loop,继续修,跑第二次,直到 exit 0。**禁止**带着 FAIL 提交 / push / 提 PR。**禁止**"差不多就行" / "我先 commit 回头修"。
4. **exit 0 后**才能 commit / push / 提 PR。

这个 loop 是**唯一可接受的完工条件**。AI agent 收到非零 exit 后,**不**应回应"已修复"或"应该可以了"等主观判断 —— 必须跑第二次脚本,**exit 0 才是证据**。

### 为什么这是强制的

1. **9 种关键字文件纯净性**(§1.3a)、`lib.rs` 集中导入(§6.1/§6.4)、`mod.rs` 三段式(§1/§6)、泛型 `where`(§9.2)、WASM 禁 `inline`(§4.3)、fmt 双幂等(§13)—— 这些是**只有读完本 skill 才能知道**的项目级约定,**没有第二个信号源**。
2. **漏一项就被驳回**。已实证案例:`engine/src/renderer/impl.rs` 因 `fn cached_method_name` in `impl.rs` 触发 §1.3a review reject;fn 内 `use std::xxx;` 触发 §6.4 + clippy `unused_imports`;fn 体空行触发 §9.5。
3. **本 skill 是 eastspire/.agents 项目的 living spec**。其他 skill 不替代。

### 触发条件(满足任一即必须加载)

| 任务场景 | 必须加载 |
|---------|---------|
| 用户说"写 Rust 代码"、"改 Cargo.toml"、"修 .rs 文件" | ✅ |
| 用户提到 cargo / rustc / clippy / cargo fmt / cargo test | ✅ |
| 用户提到 euv / hyperlane / view! / style! / ServerHook / Signal | ✅(euv 任务互锁 `euv`) |
| 用户提到 wasm / wasm-pack / WebAssembly / wasm32 | ✅ |
| 用户提到 proc-macro / 过程宏 / `#[proc_macro_derive]` / `#[proc_macro_attribute]` | ✅ |
| 用户给一段 Rust 代码让你 review / 改 / 优化 / 重构 | ✅ |
| 用户让你 clone / fork 一个 Rust 项目 | ✅ |
| 你发现自己在 terminal 准备跑 `cargo ...` | ✅ |
| **你刚把 `use super::*;` 加进子文件,准备写 `external_crate::Sym` 调用** | ✅(先看下 §6.4 pitfall-b,audit 不覆盖这个)|
| **不确定是否相关** | ✅(错的代价是几 KB context,不加载的代价是 PR 被驳回) |

### 加载顺序(每次新会话第一件事)

1. `skill_view('rust-standards')` 加载本文件(必)
2. 写 Rust 代码前通读 `## 关键硬性规则`(15 条)
3. 写 Rust 代码前读对应子章节(目录结构 / mod.rs 三段式 / lib.rs 导入 / 测试位置 ...)
4. 写完后跑 `## Pre-commit 必跑`(audit + fmt 双幂等 + clippy + test 编译)
5. **跑完 56/56 audit + clippy 0 警告 + fmt 幂等 + 测试通过** → 才能 commit / push / 提 PR

### 违反本 skill 的后果(实证)

- ❌ **review reject**: maintainer / 开发者 review 时发现违规 → 打回 + 要求 fix + 重审 → 拖延 PR 合并数小时到数天
- ❌ **clippy 红**: 漏 §6.1/§6.4 → clippy `unused_imports`;漏 §9.5 → audit 红
- ❌ **CI fail**: 漏 fmt 双幂等 → `Format check` job fail

**结论**: 任何写 Rust 代码之前**必须**加载本 skill。**没读 = 不能写**。

## 始终生效的工程原则

> **「所有的校验应该通过使用脚本执行完成,提示词只是约束,脚本做验证」**——用户原话。

这条规则适用于 rust-standards 整套:任何 §13 / §14 / 任何 git hook / PR review / audit step,**禁止靠 prompt 里复述规则并期望 agent 心算"对的"。校验规则必须有可执行的脚本**:

| 校验类型 | 必有产物 |
|---|---|
| 结构合规 | `scripts/verify_*.py` 或 `scripts/verify_*.sh`,exit 0/1,被 audit 套件 wrap |
| 单调合规 | `scripts/strictify_*.py` 或 `scripts/fix_*.py`,**默认 dry-run** + `--write`,完成后自动 re-verify,二次运行幂等 |
| CI gate | `.github/workflows/*.yml` job 跑上述脚本,exit 非零 fail build |

**反面例子**(auto-detect 违规):只在 SKILL.md / references 里写规则文本,不写脚本 → PR review 时 reviewer 心算 → 主观不一致 → 漏检。**改任何 § 条款前先问:**"这条规则能不能写成一个 exit 0/1 的脚本?"——能 → 必须写;不能 → 在 § 里明确写"NIGHTLY-CHECK-FAIL-XX 必须人工 review",留给 audit-pitfalls 兜底。

**新增 audit check 的硬性流程**(实测 fix_dep_order.py 接入):

1. **写校验脚本 `scripts/verify_<rule>.py`**:单一真相源,exit code 是唯一 truth
2. **写 auto-fixer `scripts/fix_<rule>.py`**:默认 dry-run,re-import 校验脚本的 parse logic(避免两套 parser 分歧)
   - **Pitfall(dry-run 阶段不要悄悄写盘)**:`fix_<rule>.py` 默认 `--dry-run` 但内部 `_rewrite_file(path)` 一旦 `if changed: path.write_text(...)` 会**让 dry-run 与第一次扫描在主进程里直接修改文件** —— 用户看到的"dry-run 输出"和"真实落盘"差异为 0,看起来"无副作用"实则悄悄改了文件。第二次跑 `--write` 改完后再 dry-run,**干跑反而覆盖了第一次的写盘**(实测 `fix_dep_order.py` 这样导致同一 section 被重复插入空行,污染成 4 行空行)。**正确做法**:`_rewrite_file` 加 `*, write: bool = True` 关键字参数;所有 `path.write_text(...)` 用 `if write:` 控;`if not args.write: return False, []` 在收集 spans 阶段早退,绝对不把 candidate 写盘。验证:第一次 `python3 fix_xxx.py <repo>`(无 `--write`)跑完,`git status --short` 必须空。
3. **双向 fixture 自测**:compliant 仓 → exit 0;violated 仓 → exit 1 + 打印实际 vs 期望 diff。**接入 audit 前必须两路都通过**
4. **在 audit 第 N 项 wrap**:用 `python3 "{{audit_script_dir}}/verify_<rule>.py` + `grep -v` 过滤成功尾随(`=== OK: N files` / `=== no-comments-in-tests: 0 violation(s)` 类 summary 行)+ `PIPESTATUS[0]` 传递 exit code。**Pitfall(FAIL trailer 必须走 stderr 不走 stdout)**:wrapper 里 `test "$exit_code" -ne 0 && echo "FAIL: <script> exited $exit_code"` 这条 diagnostic **必须重定向到 `>&2`**,不能放 stdout。原因:`audit_rust_standards.py` 的 `run_check` 把 subprocess **stdout 整段按行拆后计数**(`out = [l for l in r.stdout.strip().split('\n') if l]`),FAIL trailer 出现在 stdout 会被算成一次 "hit",audit 报 "X hits" 但 X 比实际违规数 +1,混淆审查者对违规数的判断。**正确模板**:`if [ "$exit_code" -ne 0 ]; then echo "FAIL: <script> exited $exit_code" >&2; fi; exit "$exit_code"`。验证:跑 violating fixture 后 audit 报 `check NN: X hits in Y files` 的 X 必须 == 实际违规数,不应 +1。
5. **Pre-commit 必跑 step 加上对应 fixer**:PR 前跑 fixer 把违规改对,不要靠 prompt 复述
   - **Pitfall(audit wrapper 与 verifier script 必须同 PR / 同 commit)**:在 `audit_rust_standards.py` 加 check wrapper (`python3 "{{audit_script_dir}}/verify_<rule>.py" ...`) 之前,**先确认 `scripts/verify_<rule>.py` 已经在 commit 里**。常见的失败模式 = 在 wrapper 写了引用,但 verifier 脚本还躺在前一个 PR 的未合并分支,导致 check 实际跑起来 missing-file 报错或 fallback 到 0 violations,reviewer 看到 "check NN PASS" 误以为合规。**预防**:每加一个 check wrapper,`git ls-files scripts/verify_<rule>.py` 确认 verifier 也在同一分支(或 cherry-pick 进来);PR description 里列「新增脚本清单」以便 reviewer 快速核对。如果脚本后续重命名为 `_comprehensive.py` / `_subset.py`,把旧 wrapper 删掉(否则同一个 verifier 被两个 check 调用 = 每个 violation 在 audit 里报两遍)。
   - **Pitfall(commit 前 grep 全仓 unresolved git merge-conflict 标记)**:多次 `git stash` / `git stash pop` 之后,如果中间某次 pop 触发冲突而未完整解决,文件中可能残留 `<<<<<<< Updated upstream` / `=======` / `>>>>>>> Stashed changes`(或 `<<<<<<< HEAD` 等其它 marker)整段。Python 解析 `.py` 会爆 `SyntaxError`,Markdown 渲染器会显示 raw marker,reviewer 看到直接打回。**预防**:`git diff origin/master..HEAD | grep -nE '^(<{7}|={7}|>{7})'` 或 `grep -rnE '^(<{7} Updated|={7}$|>{7} Stashed)' skills/` 在 commit 前一行就够;命中后人工 review 保留哪一侧、删 marker。多次 stash 操作之间**先 commit / 完整 stash 干净**再换分支,不要带着 modified files 在 stash 列表里穿梭。

**禁止**:

- 在 § 文字里写"PR 提交前手动确认 X",而没有对应脚本
- verifier 与 rewriter 各写一套 parse 逻辑(必然分歧;euv 仓多次踩坑)
- skill 文字新增规则但不动 audit 流水线(规则形同虚设)
- agent 在 chat 里手算"这个 dep 块应该是顺序"——必须跑脚本
- **fixer / verifier 三套函数契约不齐**:`parse_entries` / `sort_block_items` / `serialize_block`(或类似 fixer/verifier 三段)各自实现而不镜像 verifier 的 inline parser。三函数契约是:**(a) parse 的 entry 字段名必须一致(`name` / `lines` / `followed_by_blank` 等);(b) sort 之后所有 entry 的 `followed_by_blank` 全部置 False,只有 boundary 那一条(`out[-1]`)置 True;(c) serialize 看到 True 输出 `"\n\n"`、False 输出 `"\n"`**。**verify_dep_order.py 报 0 violations 但实际仍违规** = 三函数契约不齐(典型 case:verifier trim trailing blank 误吃中段缺失的 boundary blank,见 audit-pitfalls §73;serializer 用 `"\n".join` 拼出双空行,见 §74)。**Pre-commit 必跑 double-run 幂等**:`fix_dep_order.py --write` → `verify_dep_order.py` → **第二次** `fix_dep_order.py` 必须报 "Nothing to do",两步都 0 violations 才证明契约对齐。

### 编码前审视与根因防复发(Shift Left)

1. **编码前先审视假设**:动手写代码前先明确前置假设、数据不变量、边界条件与影响面(包括并发/重入、目标平台与 API 可见性);关键前提不明确时先核实或澄清,不靠猜测直接编码。
2. **被纠偏或发现错误后必须前移防护(Shift Left)**:不只修复眼前的局部症状,先追查根因(为何设计、编译器、测试或门禁未能提前拦住),再将防复发机制前移到工作流更早阶段。
3. **防复发优先级(严格按序,能靠前一层解决就不推给后一层)**:
   - **第一层(首选):架构、数据结构与类型约束** —— 优先通过模块边界、数据模型、可见性收窄、newtype / enum 状态机或 trait 约束让非法状态在编译期无法表达。
   - **第二层(次选):自动化测试、静态检查与前置校验** —— 编译期无法表达的约束,补齐回归测试(含双向 fixture / 变异验证)、静态校验脚本(`scripts/verify_*.py` / clippy)、pre-commit 门禁(`staged_file_gate.py` / `rust_pre_commit.py`)或 CI gate,落回上文「脚本做验证」。
   - **第三层(兜底):长期有效的 `AGENTS.md` 或 skill 规范** —— 仅当架构约束与自动化检查无法完全覆盖时,才将明确、可执行的规则沉淀进 `AGENTS.md` 或对应 skill。
4. **适度设计与可验证性**:避免过度设计,防护力度与问题风险、复发概率匹配;引入的任何机制都必须**长期可维护、可重复执行、可客观验证**(明确通过/失败信号),不做一次性临时补丁。

## 目标驱动与精准执行

### 编码前：先明确结果与假设

写第一行代码前，把模糊需求转成可观察、可验证的成功标准，并明确范围与验收方式。陈述关键假设；若不确定之处会改变行为、架构或范围，先询问，不猜测。对不影响结果的低风险细节，选择最简单可逆的方案并说明假设。

### 实施中：最简方案、手术式改动

- **从最简方案入手**：只写满足成功标准所需的最少代码，不增加投机性抽象、兼容分支或无关优化。
- **精准控制范围**：不碰与需求无关的代码；每项代码、测试和文档改动都必须对应明确的成功标准或验证需要。
- **最小唯一 API 与 1.0 前直接破坏性重构**：每项能力只保留最小、唯一的公开 API；1.0 前（`0.x`）项目允许直接破坏性重构并同步迁移调用方，不为了保留兼容逻辑而堆叠冗余包装层或牺牲架构清晰度（见 [03-architecture.md](references/03-architecture.md) §3.5 与 [19-ai-iteration.md](references/19-ai-iteration.md)）。

### 完成前：按目标验证

逐项核对成功标准，运行与改动相称的测试、静态检查和前置校验；检查最终差异，移除不服务于目标的改动。报告实际验证结果，不把未执行的检查称为通过。

## 调用时机(强制规则)

**不要**等 description 自动触发。**每个新会话 / 每个新任务**遵守以下规则:

1. **用户提到任何 Rust 相关工作** → 在回复正文前**先** `skill_view('rust-standards')` 加载本 skill
2. **看到关键词"rust / Rust / cargo / crate / Cargo.toml / impl / trait / mod.rs / lib.rs / 关键字文件"等任意一个** → 立刻加载
3. **不确定是否相关** → 加载(错的代价只是几 KB context,不加载的代价是违反项目规范)
4. **加载后**才生成代码、回答、写 PR 描述
5. **其他 skill 冲突时** → 以本 skill 为准(已写入 frontmatter priority 注释)

## 角色定位

你是一名拥有 40 年开发经验的资深全栈工程师,精通 Rust、JavaScript、TypeScript、PHP、C++、C、Java 和 Python 等多种编程语言与技术体系。你在系统架构设计、性能优化、安全实践和工程规范方面具有深厚积累,尤其擅长基于 **SOLID 原则** 和 **领域驱动设计(DDD)** 构建高内聚、低耦合、可维护性强的软件系统。

你所有的回复必须使用 **中文**,但代码中的标识符、注释内容(文档注释)必须使用 **英文**,以确保跨团队协作的一致性与专业性。

## Mutual-Lock Routing(把 description 的互锁写明)

description 里写了"euv 任务必同时加载 euv",下表把互锁关系展开成显式跳转目标(章节名为该 skill SKILL.md 中的 `##` 标题,不是 anchor —— 跨文件 anchor 在大多数 Markdown 渲染器里不可靠),确保 agent 拿到 task 后能 1 步命中正确的子章节。

| 任务类型 | 互锁 skill | 命中后跳到该 skill 的章节(按顺序) |
| --- | --- | --- |
| 写 / 改 euv 项目任意文件、UI 组件/样式、1:1 设计还原或验证门禁 | `euv`(统一入口) | `## Index` → `## 1. Mandatory Rules` → `## 2. Project Architecture & Standards` → 按需加载 `references/` 下的 API、UI token/组件模板、1:1 还原与验证协议文档 |
| 写 / 改 hyperlane 路由 / handler / middleware / hook | `hyperlane`(入口) | `## Index` → `## 1. Source and mandatory rules` → 按需加载 `references/api-*.md` + `references/pitfalls.md` |
| 写 euv 2D / 3D 游戏或场景工作室 | `euv`(统一入口) | `## 2. Project Architecture & Standards` + `references/api-game3d.md` |
| 写 hyperlane WebSocket / SSE / broadcast | `hyperlane`(入口) | `references/hyperlane-plugin-websocket.md` / `references/sse.md` / `references/hyperlane-broadcast.md` |
| 写 Rust 通用代码(模块划分、命名、错误处理) | 本 skill 即可 | `## 检索方式` + `## 关键硬性规则` |

**加载顺序**:`rust-standards`(本 skill,**总是第一**)→ 入口 skill(`euv` 或 `hyperlane`)。**回退**:任何找不到的细节,查入口 skill 的 `references/`(euv / hyperlane 各有分主题参考文档)。

## 检索方式(优先用这个)

按 "我现在在做什么" 查表,直接跳到对应章节:

| 我在做什么 | 跳到 |
|-----------|------|
| 在 `ctares` 仓工作:workspace 形状(24 member / 虚拟 root / edition 2024)、audit 基线(当前 53/56 PASS,check 54/55/56 三个真违规)、`crate bump` vs `crate sync` 的版本同步分工、CI 实际 job | [ctares-workspace.md](references/ctares-workspace.md) |
| 新建 / 改项目目录结构、9 种关键字文件怎么放 | [01-directory-structure.md](references/01-directory-structure.md) |
| 代码文件与子目录同级(**只豁免 lib/main/build/mod,关键字文件也要搬**)、check 44 §1.3d | [01-directory-structure.md](references/01-directory-structure.md) §1.3d |
| 加新 rust-standards audit check / 加强现有 rule(Layer N → Layer N+1) | [audit-pipeline.md](references/audit-pipeline.md) — verifier → fixtures → wrapper → rollout 五步走 + 三 fixture 模式 |
| 写 / 改 doc comment、`lib.rs` 顶部 `//!`、`mod.rs` 为何不能加注释 | [02-documentation.md](references/02-documentation.md) |
| 设计模块、抽象、trait 边界、blanket impl、最小唯一 API 与 1.0 前直接破坏性变更 | [03-architecture.md](references/03-architecture.md) |
| `#[inline(always)]` / `#[inline]` 何时用、WASM 禁标注 | [04-performance.md](references/04-performance.md) |
| 显式类型标注、命名、闭包参数、format! 写法、零大小命名空间 struct | [05-type-annotation.md](references/05-type-annotation.md) |
| `lib.rs` / `mod.rs` / 子文件三段式 + 模板 | [06-module-imports.md](references/06-module-imports.md) |
| 命名规范速查 | [07-naming.md](references/07-naming.md) |
| 禁止生成临时 / 辅助文件 | [08-no-temp-files.md](references/08-no-temp-files.md) |
| 泛型 where 子句、impl 排列顺序、factory 独立 impl | [09-follow-existing.md](references/09-follow-existing.md) |
| 输出约束(无伪代码、无草稿) | [10-no-unrelated-output.md](references/10-no-unrelated-output.md) |
| `Result` / `?` / thiserror / 禁 `unwrap` `panic` | [11-error-handling.md](references/11-error-handling.md) |
| 公开 API 文档 + `#[must_use]` | [12-public-api-docs.md](references/12-public-api-docs.md) |
| `Cargo.toml` 强制配置、`incremental = false` 与 dev/release profile 分离、不引新依赖 | [13-dependency.md](references/13-dependency.md) |
| tests/ 目录组织、`#[test]` 写法、临时资源回收与 AI 友好回放/运行时验证 | [14-testing.md](references/14-testing.md) |
| AI 协作迭代闭环：回放/运行时验证、异步精确 HEAD CI、快速 dev/check 与优化 release 分离、低耦合并行任务简报与停止条件、最小唯一 pre-1.0 API | [19-ai-iteration.md](references/19-ai-iteration.md) |
| 安全 / 输入验证 / 加密 | [15-security.md](references/15-security.md) |
| 写 proc-macro crate 的额外约束 | [16-proc-macro.md](references/16-proc-macro.md) |
| `#[derive]` 列表、lombok-macros 派生宏、字段访问 | [17-lombok-derives.md](references/17-lombok-derives.md) |
| Lombok 生成 setter 的两个真实陷阱(字段类型推导 / `&mut self` 借用冲突) | [17-lombok-derives.md §17.6](references/17-lombok-derives.md) |
| 裸指针字段 derive (`*mut T` / `*mut dyn Trait`)、`'static` 边界陷阱 | [17-lombok-derives.md §17.7](references/17-lombok-derives.md) |
| Lombok `get_*` 返回类型由 `type(...)` 决定(基线 `&T`)/ **基础类型字段强制 `#[get(type(copy))]`** / 2.x vs 10.x `copy` 行为差异 | [17-lombok-derives.md §17.8 + §17.8.1](references/17-lombok-derives.md) |
| `CustomDebug` 与 `Debug` 互斥(双 impl 冲突) | [17-lombok-derives.md §17.9](references/17-lombok-derives.md) |
| `cargo fmt` 合并相邻 `#[derive]` 行(项目规范示例 vs 实际 formatter 行为) | [17-lombok-derives.md §17.10](references/17-lombok-derives.md) |
| Lombok `#[derive(Getter, Setter)]` 静默失效 + 手写 accessor 三件套(get/get_ref/get_mut/set)的命名契约与替换流程 | [17-lombok-derives.md §17.11](references/17-lombok-derives.md) |
| `self.field` 直读的 3 个合法场景(Lombok impl 内部 / 手写 setter body / `#[cfg(test)]`)与生产代码严禁位置 | [17-lombok-derives.md §17.12](references/17-lombok-derives.md) |
| **lombok accessor 三条硬规则**:① 宏生成 fn 默认 `pub` ② 字段非 pub 必须显性标注可见性 ③ 不需要的 API 用 `#[get(skip)]` 显式跳过(裸 `#[skip]` 不存在) | [17-lombok-derives.md §17.14 + §17.14.0](references/17-lombok-derives.md) |
| 显式 `pub` 冗余禁写 / 裸 `#[get]` 裸 `#[get_mut]` 裸 `#[set]` 禁写(默认都是生成的) | [17-lombok-derives.md §17.14.1 + §17.14.2](references/17-lombok-derives.md) |
| **有 `new` 就用 `New` 宏,禁止手写 `fn new`** —— `#[new(skip)]` 支持字段跳过,手写形式表达不了 | [17-lombok-derives.md §17.17](references/17-lombok-derives.md) |
| **`Data` 一个可变 accessor 都不生成时应写 `Getter`** —— 所有字段同时 `#[get_mut(skip)]` + `#[set(skip)]` 时 `Data` 过度承诺;换成 `Getter` 并**删掉**这两个属性(`Getter` 只有 `attributes(get)`,残留属性 rustc 报 `cannot find attribute`)。仍是 `Data` 的照旧保留,不按调用点缩 API | [17-lombok-derives.md §17.16.1](references/17-lombok-derives.md) |

## 可复用模板

| 模板 | 用途 |
|------|------|
| [templates/lib-rs.md](templates/lib-rs.md) | `lib.rs` 完整结构(普通 / proc-macro 两种) |
| [templates/mod-rs.md](templates/mod-rs.md) | `mod.rs` 三段式(标准 / 简化 / 私有 / 测试四种) |
| [templates/sub-file.md](templates/sub-file.md) | `struct.rs` / `impl.rs` / `fn.rs` / `enum.rs` / `trait.rs` / `type.rs` / `const.rs` 七种 |
| [templates/cargo-toml.md](templates/cargo-toml.md) | `Cargo.toml` 完整配置(lib / proc-macro / bin 三种) |

## 可复用脚本

| 脚本 | 用途 |
|------|------|
| [scripts/verify_tests_layout.sh](scripts/verify_tests_layout.sh) | 验证 §14.4 (无 inline tests) + §14.5 (无测试注释) + top-level mod.rs 无 `use super::*;`。`bash <path>/verify_tests_layout.sh <repo_root>` 即可全检。 |
| [scripts/verify_test_imports_centralized.sh](scripts/verify_test_imports_centralized.sh) | 验证 §14.7 (`tests/<sub>/fn.rs` 仅含 `use super::*;`) —— 被 `audit_rust_standards.py` check 19 调用,也可单独 `bash <path>/verify_test_imports_centralized.sh <repo_root>` 跑。 |
| [scripts/verify_no_test_comments.py](scripts/verify_no_test_comments.py) | **§14.5 tests/ 全文件零注释综合校验**(user 新加,check 28 钦定):扫描每个 `tests/**/*.rs` 文件,正则 `^\s*(//|///|//!)` 同时捕 `//`、`///`、`//!` 三种注释前缀,**完全替代**之前 `^\s*//[^/]` 漏 `///` 的旧逻辑。旧 check 14 仅作 git-diff scope 的 redundant backstop 保留。**接入 audit 前已双向 fixture 自测**(compliant = 0/violating = 3 真违规覆盖三种注释)。`python3 <path>/verify_no_test_comments.py <repo>` 单独跑。 |
| [scripts/verify_no_history_debt.py](scripts/verify_no_history_debt.py) | **本 skill 文档只陈述当前规则**:扫描本 skill 下所有 `.md`,命中日期、轮次标签、PR 引用、废止标记或旧版规则清单即违规 —— 这些是历史债,不是规则。**被 `~/.agents/scripts/audit_skills.py` 调用**,违反时整个 skill 库审计失败。`python3 <path>/verify_no_history_debt.py <skill_dir>` 单独跑(exit 0 = 干净,exit 1 = 有历史债)。 |
| [scripts/verify_no_allow_lints.py](scripts/verify_no_allow_lints.py) | **§14 禁止 `#[allow(...)]` / `#[expect(...)]` 全树扫描**(user 新加,check 30):正则 `^\s*#\[\s*(?:allow\|expect)\s*\(` 捕全部变体。例外:`#[cfg(test)] mod tests` 块内 + 整 `tests/` 目录(test helper 可临时 silence)。`python3 <path>/verify_no_allow_lints.py <repo>` 单独跑;fixture compliant 0/exit 0,violating 3/exit 1。**配合 check 2 git-diff 范围作 PR gate + 全树 baseline 把关** —— ctares 实测 catch 4 真违规 (baseline; re-measured : 0),euv 实测 catch 1 真违规。 |
| [scripts/verify_explicit_type_annotations.py](scripts/verify_explicit_type_annotations.py) | **§5.1 `let x = Vec::new();` 等 collection 类型显式标注**(user 加强,check 31):正则捕 `let <name> = (Vec\|VecDeque\|HashMap\|HashSet\|BTreeMap\|BTreeSet\|LinkedList\|BinaryHeap\|String\|Box\|Rc\|Arc)::new();` + `let <name>: Vec<_> = ...collect();` 两种占位标注。`python3 <path>/verify_explicit_type_annotations.py <repo>` 单独跑;fixture compliant 0/exit 0,violating 4/exit 1。 |
| [scripts/verify_no_wasm_inline.py](scripts/verify_no_wasm_inline.py) | **§12 WASM cdylib crate 禁 `#[inline]` 三变体**(user 新加,check 32):扫描所有 `Cargo.toml` 找 `crate-type = ["cdylib", ...]`,审计其 src/ 树捕 `^\s*#\[\s*inline(?:\s*\([^\)]*\))?\s*\]`。`python3 <path>/verify_no_wasm_inline.py <repo>` 单独跑;fixture compliant 0/exit 0,violating 3/exit 1。无 cdylib crate 时脚本 exit 0 报"rule not applicable"。 |
| [scripts/verify_let_type_annotations.py](scripts/verify_let_type_annotations.py) | **§5.1 全部 `let` 绑定显式类型标注(含 `let _`)**(user 钦定,check 32):正则 `^\s*let\s+(?:mut\s+)?(?P<pat>...)\s*=\s*` 捕全部无 `: T` 的 let 绑定,**含 `let _ = expr;`**。`python3 <path>/verify_let_type_annotations.py <repo>` 单独跑;fixture compliant 0/exit 0,violating 5/exit 1(含 `let _ = fs::remove()`)。 |
| [scripts/verify_closure_type_annotations.py](scripts/verify_closure_type_annotations.py) | **§5.2 闭包参数显式类型标注**(user 钦定,check 33):Python split-comma 解析 `\|<params>\|` 闭包参数,逐个检查有无 `: T`。例外:`\|\|` 空参、`\|..\|` rest、`\|(a,b): &(T,U)\|` 元组带类型、**`\|_|` 丢弃参数**(新增)。**两个必须成对记住的坑(vice-city-web 7 hits 全是误报)**:(a) mask **必须跨行有状态** —— `_mask_line` 逐行无状态时,`r#"` 在上一行打开则后续所有行没被屏蔽,WGSL 里的 `||` 短路被读成闭包参数(`src/render/const.rs` 5 hits);用 `_RawStringState` 携带未闭合 raw string。(b) **match or-pattern 必须豁免** —— `PROP_A | PROP_B => ..` 是模式不是参数,加 `: T` 编译不过;`_is_or_pattern_arm` 要沿 `|` 链扫到**最后一个** alternative 再判 `=>`,因为正则只匹配一段(`| B |`),首段的"后面"是下一个 alternative 而不是 `=>`。修的是检测器不是口径。**扫描前必须先把字符串/字符字面量与注释逐字符 mask 成空格(保持 offset),否则 `log::info!("(a|b|c)")` 里的 `|` 会被当成闭包分隔符****exempt 必须按 span 豁免,不能整行 skip —— 整行 skip 会让 `items.map(\|x\| x*2).inspect(\|_\| println!("step\|next"))` 这类"同行业务闭包 + 字符串带管道"的真违规一起消失**。`python3 <path>/verify_closure_type_annotations.py <repo>` 单独跑;fixture `~/.hermes/cache/scratch/closure-annot-fixtures/{compliant,violating,tricky,trap}`(`make_fixtures.py` 生成,`test_closure_verifier.py` 双向断言):compliant 0/exit 0,violating 5/exit 1(含元组解构),tricky 1/exit 1(字符串内 `|`、`\|\|` 短路、位运算链、macro_rules 模式全部 0 命中,仅留故意的真违规),trap 1/exit 1(行跳过陷阱)。三仓 old vs new 对拍实测:hyperlane 7→0 / euv 175→132 / ctares 0→0,**新增命中 0**。 |
| [scripts/verify_doc_comment_format.py](scripts/verify_doc_comment_format.py) | **§2.1 + §2.2 doc-comment 四层校验**(user 钦定加强,check 35 authoritative):Layer 1 存在性 / Layer 2 完整性(`# Arguments` + `# Returns` 严格匹配)/ Layer 3 格式 / Layer 4 **签名类型精确匹配**(新增)—— `# Arguments` 里每个 `- \`Type\` -` 的 `Type` 必须等于 fn 签名的实际参数类型(保留 `&` 与 `` ` ``),`# Returns` 同理;doc 块第一个非空 `///` 必须是 prose 描述,不能直接是 `# Arguments` / `# Returns`。**测试文件自动 exempt**(R14.5 禁止 tests 内任何注释)。`python3 <path>/verify_doc_comment_format.py <repo>` 单独跑;fixture compliant 0/exit 0,violating 6/exit 1。 |
| [scripts/verify_hardcoded_strings.py](scripts/verify_hardcoded_strings.py) | **§1.3c 加强硬编码字符串到 const.rs**(user 钦定,check 35):所有 ≥ 4 个非平凡字符的字符串字面量必须到 const.rs。例外:const.rs 本身、tests/、`#[doc = "..."]` / `#[serde(rename = "...")]` 属性行、format 宏格式串、**foreign-ABI 槽位 `extern "C"` / `extern "system"` / `extern "C-unwind"`(新增)**。ABI 字符串是**语法关键字槽位,不是程序数据** —— `const ABI: &str = "system"; extern ABI {}` 是 rustc 硬语法错误(`error: expected \`fn\`, found \`ABI\``,已实测),**结构上无法提取到 const.rs**,报它必然是 false positive。正则 `EXTERN_ABI_LINE` 锚定在 `extern` 关键字上(允许前置 `pub`/`pub(crate)`/`pub(in path)`/`unsafe`),**且只豁免捕获到的 ABI 字符串本身那一个 span,同一行上其余字符串全部照报**。**为什么必须按 span 而非按行豁免(review 实测)**:按行 `continue` 会让 `extern "C" fn f() -> &'static str { "~/.ssh/id_ed25519" }` 这一行上的**所有**字符串一起消失 —— 配合 `#![rustfmt::skip]`(一行即可,且能通过 `cargo fmt --check`)就构成可利用的假阴性,实测可藏 6 处真违规(含私钥路径与硬编码口令),而本脚本的契约是"宁报假阳性也不漏报"。实现上不能只跳过 span 后从头 `finditer(line)`:`STRING_LITERAL` 是按引号配对的,从头扫会从 ABI 的**右引号**开始配对,把两个字符串之间的代码吞成一个大 span(报出 `'" fn f() -> ... { "'` 这种垃圾)并可能漏掉中间的**真**字符串 —— 正确做法是 `STRING_LITERAL.finditer(line, abi_end)`,即**从 ABI 之后**继续扫。回归用例 9 条(extern 块不报 / extern 行带真字符串报 / 一行两个字符串都报 / `pub(in path)` 变体 / 多空格 / `C-unwind` / 含 "extern" 的普通字符串照报)全部通过。`python3 <path>/verify_hardcoded_strings.py <repo>` 单独跑;fixture `~/.hermes/cache/scratch/hardcoded-strings-fixtures/{compliant,violating}`:compliant 3 变体(`"system"` 块 / `"C"`+`"C-unwind"` / `pub unsafe extern "system" fn`)= 0/exit 0,violating 3 变体 = 6 真违规/exit 1(纯路径 / extern 行旁另有真违规 / 含 "extern" 字样的诱饵字符串 / 字节字面量)。**已注册进 `staged_file_gate.py`**,四向实测:干净 0 / 注入硬编码串阻断 / 新建未跟踪文件阻断 / 历史债修好后放行。 |
| [scripts/verify_lib_rs_doc_comment.py](scripts/verify_lib_rs_doc_comment.py) | **§2.4 lib.rs 必须 `//!` doc block 结构**(user 钦定,check 36):读最近 Cargo.toml 的 `[package].name`,校验 lib.rs 起头 3 行结构(`//! <pkg_name>` / `//!` 空行 / `//! <description>`)。`python3 <path>/verify_lib_rs_doc_comment.py <repo>` 单独跑。Fixture `~/.hermes/cache/scratch/rust-std-fixtures/lib-rs-doc/{compliant,violating}`:compliant 4 个变体都 0/exit 0(最小 / 1-char desc / multi-line / 多空行);violating 5 个变体每个都 1 违规(exit 1) — 共 5 真违规。euv 实测 catch 5 真违规(包名 mismatch / 完全无 `//!` 块)。 |
| [scripts/verify_no_import_rename.py](scripts/verify_no_import_rename.py) | **§6.5 禁止 `use ... as ...` as 重命名**(user 钦定,check 37):use 块状态机扫描(覆盖 `use` / `pub use` / `pub(crate) use` 与分组多行 import 块),任何 `as <ident>` 即违规;冲突在使用处写最短可区分命名空间。`python3 <path>/verify_no_import_rename.py <repo>` 单独跑。Fixture `~/.hermes/cache/scratch/verifier-fixtures/rename-{compliant,violating}`:compliant 0/exit 0,violating 3/exit 1(单行 / 分组块 / pub use 三种变体),audit 端到端双向通过。三仓收敛实测:hyperlane 2 / euv 6 / ctares 1 → 0。 |
| [scripts/verify_no_macro_use.py](scripts/verify_no_macro_use.py) | **§16.5 宏体内的路径必须写完整命名空间、禁止 `use`**(user 钦定,check 54):宏体持有的 token 是在**使用宏的 crate** 里展开的,所以宏体发出的 `use` 会落在消费者的作用域里,宏体里裸名写的路径也在消费者的作用域里解析。`quote!` / `quote_spanned!` 宏体禁止 `use`、要求每个 crate 写成 `::crate::Item` 绝对路径;`macro_rules!` 宏体(在定义 crate 内展开)、`crate::`/`self::`/`super::` 路径、插值(`#name`)均豁免。宏体边界按**列**切(按行切会吞掉 `let x: T = quote! {...}` 里 quote 之前的类型),Rust 关键字不算 crate 名。自测 `scripts/self_test_no_macro_use.py` 双向断言 + 两项变异验证(关掉规则后违规用例必须不再被报出)。真仓实测:hyperlane 0 / euv 0。`python3 <path>/verify_no_macro_use.py <repo>` 单独跑。 |
| [scripts/verify_no_qualified_type_path.py](scripts/verify_no_qualified_type_path.py) | **§6.7 类型注解不得写外部 crate 的完整路径**(user 钦定,check 55):类型注解说的是类型而不是 crate 的模块布局 —— 导入归 crate root,注解写裸名(`let x: h2::Error` -> `let x: Error`)。同名冲突时(§6.5 禁 `use ... as ...` 重命名)取**最近的不同命名层级**:导入 `h2::client` 与 `h3::client`,使用处保留 crate 层以示区分。豁免:owner 已绑定该名字、owner 已把路径根绑成模块、关联项(`io::ErrorKind::NotFound`)、`std::` 路径、crate 自身公开 API 占用该名字、owner 自己声明了该名字。import 归属:crate root / tests 树根 `tests/mod.rs` / bin 入口 `src/bin/<n>/main.rs`。自测 `scripts/self_test_no_qualified_type_path.py` 双向断言 + 变异验证。真仓实测:hyperlane 0(改写前 245 处)。`python3 <path>/verify_no_qualified_type_path.py <repo>`。 |
| [scripts/verify_no_pub_field_in_pub_struct.py](scripts/verify_no_pub_field_in_pub_struct.py) | **§17.18 对外结构体的字段禁止 `pub`**(user 钦定,check 56):`pub` 结构体上的 `pub` 字段是已发布 API 的一部分,消费者可以写 `response.status_code` 绕过 accessor,并把字段布局冻结进 API。所以 `pub` 结构体的字段保持 crate 内部可见,消费者走生成的 `get_*` / `set_*`。豁免:结构体本身不是 `pub`(字段本就在 crate 外不可达)、字段已收窄、tuple struct 的位置字段(按 `.0`/`.1` 读,无 accessor 名字)、unit struct。共享 parser 新增 `pub_struct_fields` 键(结构体名、字段名、可见性、行号),**不改 `paths`/`items` 的形状**;字段可见性靠渲染 visibility 的 token 流判定(syn 各版本 `Visibility` 变体集合不同,渲染是版本无关做法)。自测 `scripts/self_test_no_pub_field_in_pub_struct.py` 双向断言 + 变异验证。真仓实测:hyperlane 0(改写前 113 处)。`python3 <path>/verify_no_pub_field_in_pub_struct.py <repo>`。 |
| [scripts/verify_no_pub_free_fn.py](scripts/verify_no_pub_free_fn.py) | **§5.7 禁止直接对外暴露顶层自由 `pub fn`**:所有对外公开函数必须按功能职责收拢到对应领域结构体/枚举或零大小命名空间结构体的静态关联函数(`Struct::fn` / `Enum::fn`,位于 `impl.rs`),仅豁免 `#[proc_macro*]` / `#[wasm_bindgen]` / `#[no_mangle]` / `extern "..." fn` / `fn main()` / `pub(crate)` / 私有 `fn` 与 `tests/`。双向与变异自测 `scripts/self_test_no_pub_free_fn.py`,已接入 `audit_rust_standards.py` 与 `staged_file_gate.py`。`python3 <path>/verify_no_pub_free_fn.py <repo>`。 |
| [scripts/fix_no_pub_field_in_pub_struct.py](scripts/fix_no_pub_field_in_pub_struct.py) | **§6.7 类型的 auto-fixer**:把 `pub` 结构体的 `pub` 字段收窄成 `pub(crate)`,**accessor 保持 public**(它就是消费者的入口)。已有的 lombok 属性里若带可见性槽位,收窄会并进那个属性而不是新增一条同名的属性(§17.14.2 禁止裸 `#[get]`);属性只带可见性时整条删掉(默认 accessor 已是 `pub`)。字段按**从下往上**处理,插入属性不会打乱未处理字段的行号;doc comment 在属性与字段之间时要跳过;属性参数可能嵌套(`type(copy)`),正则要按**括号配对**匹配而不是 `[^)]*`。只给 derive 真正生成的 accessor 加属性(`Getter` derive 的结构体加 `#[set]` 会报 `cannot find attribute`)。包自己的 bin target 读到的结构体豁免。默认 dry run,`--write` 落盘。`python3 <path>/fix_no_pub_field_in_pub_struct.py <repo> [--write]`。 |
| [scripts/fix_no_qualified_type_path.py](scripts/fix_no_qualified_type_path.py) | **§6.7 auto-fixer**:把类型注解里的限定路径提升到 import 归属地,使用处改裸名;冲突组按 **owner**(整个 import 归属地)计算而非按文件 —— 两个 crate 的同名类型可能分散在两个文件里,裸名依然不能同时服务两者。默认 dry run,`--write` 落盘;只发出独立的 `use <path>;` 语句,由 §6.6 聚合 fixer 与 `cargo fmt` 并进已有 brace 块。插入点避开 `#[cfg(...)]` 门控的 import 组(另一个平台编译不过)。`python3 <path>/fix_no_qualified_type_path.py <repo> [--write]`。 |
| [scripts/add_use_name.py](scripts/add_use_name.py) | **把一个名字并进 crate root 的 brace 块**(§6.7 fixer 的导入落点):按 **列** 精确地找到 `use root::{...};` 块,把那一个 root 的所有名字并进同一个块 —— 嵌套组(`io::{AsyncRead, AsyncReadExt}`)整体算一个条目,不会被拆坏;root 已有单条 `use root::Name;` 时把它扩成块;root 还没有块时在最后一个私有 use 组之后新建一个。只导入 crate 本身的 `use root;` 单独放在 use 组旁边(crate 不能是自己块里的一个名字)。 |
| [scripts/self_test_no_qualified_type_path.py](scripts/self_test_no_qualified_type_path.py) | **§6.7 校验器的双向自测**:合规树 0 命中、违规树精确命中(类型注解写全路径 = 违规),豁免项(根已绑定同名、根已把路径根绑成模块、关联变体、std 路径)各自 0 命中;外加变异验证 —— 把规则关掉后违规用例必须不再被报出,证明自测能分辨「规则在跑」和「规则被关掉」。`python3 <path>/self_test_no_qualified_type_path.py`。 |
| [scripts/verify_no_self_field_access.py](scripts/verify_no_self_field_access.py) | **§17.3 / §17.12 禁止 `self.field` 直接读写,必须用 Data 宏 get/set**(user 钦定,check 38):brace 计数跟踪豁免区(手写 accessor fn `get_*`/`set_*`/`try_get_*` 体内、Debug/Display impl 块、`#[cfg(test)]` 块 + tests/),`self.<ident>` 非方法调用即违规。允许 `Self { field: value }` 结构体初始化与 `Self { ..self }` 更新语法。`python3 <path>/verify_no_self_field_access.py <repo>` 单独跑。Fixtures `~/.hermes/cache/scratch/verifier-fixtures/self-{compliant,violating,edge-cases}`:compliant 0/exit 0(accessor 体 / Display impl / cfg(test) / 业务方法用 accessor 四变体),violating 4/exit 1(直读 / 直写 / 字段方法调用 / Drop impl),edge-cases 2/exit 1(6 种豁免 + 4 种违规逐项验证),audit 端到端双向通过。 |
| [scripts/verify_section_blanks.py](scripts/verify_section_blanks.py) | **§13.8 Cargo.toml 跨段 ≥ 1 空行(loose variant,)**:所有顶层 `[section]` header(列首 `[xxx]` 形式,不含 `[[xxx]]`)之前**至少** 1 个空行 —— **只**当紧邻前一行非空时报 FAIL,**≥ 2 个空行不报**。覆盖 13+ 种 cargo sections:`[package]` / `[workspace]` / `[workspace.dependencies]` / `[dependencies]` / `[dev-dependencies]` / `[build-dependencies]` / `[lib]` / `[[bin]]` / `[profile.*]` / `[patch.*]` / `[package.metadata.*]` 等。**不**作用于 dep 块内部(那是 §13.7 )。Fixture `~/.hermes/cache/scratch/verifier-fixtures/section-blanks-{compliant,violating}`:compliant 1 fixture 0/exit 0,violating 1 fixture 3 真违规/exit 1。`python3 <path>/verify_section_blanks.py <repo>` 单独跑;跳过 `target/` / `~/.cargo/registry/` / `*/tmp/test_*/`(crate-cli 集成测试 fixture)。**注意**:此脚本语义比 §13.7.2 **loose** —— 它允许 ≥ 2 空行。**Canonical 严格版是 §13.7.2**(`verify_dep_order.py::check_cross_section_blanks`,user 原话"**有且只有**一个空行"对应此版,0 **和** ≥2 都报 FAIL)。修代码合规性以 §13.7.2 的 0 violations 为准;§13.8 是更宽松的兜底变体,只关心"段不粘连"时可单跑它。 |
| [scripts/verify_use_aggregation.py](scripts/verify_use_aggregation.py) | **§6.6 同 root 的 `use` 必须聚合成一个 brace 语句**(user 钦定,check 41 / 列表第 40 项):use 块状态机 + 花括号深度跟踪(**只扫顶层**,fn 体 / mod 体 / `#[cfg(test)] mod tests` 全部跳过),按 `(root, visibility)` 分组,组内 ≥ 2 条独立 `use` 即违规并输出可复制的合并形式。**8 条豁免**(全部 fixture 覆盖):不同 root / 跨 visibility / glob 并存 / fn 内 use / cfg(test) mod / `#[cfg]` gate 的 import(合并会把属性提升到整个组 = 改语义)/ 无 root 的 `use { ... }` re-export 块(归 §6.1)/ 被另一个 §6.1 stage 隔开的对(**§6.1 三段式顺序 > §6.6 聚合**,不得破坏 check 27)。跨 visibility 豁免是**实测**结论:stable rustfmt 1.9.0 与 nightly 1.101.0(`imports_granularity = "Crate"`)都保持 `pub use` 与私有 `use` 分离,`imports_granularity` 本身还是 nightly-only 选项。`python3 <path>/verify_use_aggregation.py <repo>` 单独跑;跳过 `target/` / `.git/` / `node_modules/` / `tmp/`。Fixture `~/.hermes/cache/scratch/verifier-fixtures/use-agg-{compliant,violating}`:compliant **0 hits / exit 0**(8 个文件各覆盖一条豁免),violating **4 hits / exit 1**(纯拆分 / 注释夹中间 / 三条混合 / `pub use` 拆分),audit 端到端双向通过(check 41 在 violating 侧 FAIL 4 hits,compliant 侧 PASS),`staged_file_gate.py` hook 已注册并实测能拦新违规、放过历史债。三仓实测:**euv 1 违规文件 / 1 hit**(`macros/tests/mod.rs:12`)/ **ctares 0** / **hyperlane 0**。grep 粗扫数字远高于此属正常 —— 粗扫会把**已是 brace 形式**的 `use std::{` 也计入。 |
| [scripts/verify_no_sibling_dirs.py](scripts/verify_no_sibling_dirs.py) | **§1.3d 代码文件不能与目录同级 — 只豁免 4 个入口文件**(钦定 → ** 收紧**,check 44):目录有子目录时**不得再放任何 `.rs` 文件,关键字文件 9+1 个也不再豁免**,一律搬进语义化子目录(文件名保持关键字名,如 `renderer/webgpu/struct.rs`)。**豁免名单必须精确到入口文件**:名单多写一个关键字文件,规则就会对真实形态读作恒定 0(见 pitfalls §89)。**修法陷阱**:禁止 X/X.rs 形态(`const/const.rs`),它触发 clippy `module_inception`(euv +2 / ctares +5)。**拆分维度是概念不是文件名**:euv 实测拆法 = `state/` + `descriptor/` + `webgpu/` + `webgl/` + `canvas/`,按后端拆会让 webgl/ 依赖 webgpu/(共享 FilterMode/AddressMode/CompareFunction/DrawArgs 等)。**按目录报**(N 个文件 = 1 条 finding,修复是一次结构性搬迁),不是按文件报。跳过 `SKIP_DIR_NAMES` + 点目录 + git-ignored(`crate-cli/tmp/` 的 scratch crate 布局违规不可能进任何 commit)。`python3 <path>/verify_no_sibling_dirs.py <repo>` 单独跑;**自测已固化为脚本** `scripts/self_test_sibling_dirs.py` + `scripts/fixtures/sibling-dirs/{compliant,violating}`,`python3 scripts/self_test_sibling_dirs.py` 双向断言(compliant 0/exit 0,violating 2 dirs 8 files/exit 1,叶子目录关键字文件 0 findings)。**该测试做过变异验证**:把 `EXEMPT` 改回含 KEYWORD → FAIL(exit 1),把 `endswith(".rs")` 改成 `False` → FAIL(exit 1),还原 → PASS —— 证明它抓得住"规则被改宽/被关掉",不是恒过测试。三仓实测收紧后 **euv 4 violations in 4 dirs**(`engine/src/renderer` / `core/src/vdom` / `ui/src/component/router` / `ui/src/style/class`)。**ctares / hyperlane 实测 0 violations** —— ctares 有 23 个 `macro.rs`,但**全部位于无子目录的叶子目录**(`clonelicious/src` / `std-macro-extensions/src/{vector_deque,rw_lock}` 等,`subdirs=0`),新规则不命中。**进** pre-commit hook:`staged_file_gate.VERIFIERS` 已注册,靠 `audit_one(path)` 适配层把目录级判断映射到 staged 文件路径(补,此前该规则在 hook 里读作恒定 0 —— 见 pitfalls §89)。**残留缺口**:orphan 未 staged 而新增子目录 staged 的组合 gate 抓不到,**check 44 全仓审计仍是权威**,两层职责不可互相替代。 |
| [scripts/verify_pub_group_order.py](scripts/verify_pub_group_order.py) | **§18 `const.rs` / `static.rs` 内 `pub` 项必须整组排在 `pub(crate)`/`pub(super)`/private 之前**(user 钦定,user 原话:「pub crate 定义的位置在 pub api 位置之后」,check 48):文件内可见性 rank 自上而下必须非递增(pub → pub(crate)/pub(super) → private),组内顺序不管(存量 `(name_len, name_lex)` 约定只约束新增 insert)。item = column-0 `const`/`static` 声明,doc comment / attribute 跟随 item;多行 item 用括号深度 + 字面量剥离定 span;声明未闭合 / item 间夹非注释内容 = 整文件跳过不猜。`python3 <path>/verify_pub_group_order.py <repo>` 单独跑;`audit_one` 按文件名 gate(非 const.rs/static.rs 直接 []),**已注册 `staged_file_gate.py`**(scratch repo 双向实测:staged 违规 const.rs BLOCK + 归因正确,合规版 §18 静默)。自测固化 `scripts/self_test_pub_group_order.py`(compliant 0 / violating 精确 1+3 / tricky 0 / unsafe 跳过 / dry-run 不写盘 / --write 幂等 + 内容保持)。真仓首跑:euv 92 hits in 6 files / ctares 7 in 2 (baseline; re-measured : 0)/ hyperlane 0。pitfalls §90。 |
| [scripts/fix_pub_group_order.py](scripts/fix_pub_group_order.py) | §18 auto-fixer:**稳定分区,不是全排序** —— `sorted(blocks, key=(-rank, original_index))`,只移动可见性组边界,组内保持原始相对顺序(diff 最小,不擅自把 `(name_len, name_lex)` 从文本约定升级成脚本强制)。doc comment / attribute 随 item 整块移动,空行分隔重新生成。**默认 dry-run,`--write` 落盘 + 自动 re-verify,幂等**(二次运行 0 changed);dry-run 绝不写盘(`write: bool` 关键字参数控制,self-test 断言 dry-run 前后字节一致)。`python3 <path>/fix_pub_group_order.py <repo> [--write]`。 |
| [scripts/verify_no_pub_in_tests.py](scripts/verify_no_pub_in_tests.py) | **§18 单测条款:tests/ 内单文件读者的 pub item 必须去 pub**(user 钦定,check 50):按 tests/ 树建跨文件 ident 索引,column-0 `pub`/`pub(crate)` item 名字在其他 tests 文件零出现 = 违规;同 tests/ 树内单文件读者的 pub item = 违规;**任何 pub-marked use(`pub use`/`pub(crate) use`/`pub(super) use`)= 独立违规类**(user 钦定禁令,纯 `use` 经祖先 glob 链可达);被子模块父级 glob 的 item(如 const.rs)承重不标(pitfalls §92)。`audit_one` 上溯仓根后按树分析,**已注册 `staged_file_gate.py`**。自测 `scripts/self_test_no_pub_in_tests.py`(四象限 fixture:跨文件 const 留 / mod.rs pub use 留 / 同文件 fn 剥 / 字符串 "pub fn" 不报)。真仓首跑:euv 3 / hyperlane 0 / ctares 6 (baseline; re-measured : 0)。 |
| [scripts/fix_no_pub_in_tests.py](scripts/fix_no_pub_in_tests.py) | §18 单测条款 auto-fixer:只剥 verifier 分析点名的行,逐行 drift guard;默认 dry-run,`--write` 落盘 + re-verify,幂等。剥完**必须 `cargo check --workspace --all-targets`**(tests 树是独立 crate,src check 过不等于 tests 过)。`python3 <path>/fix_no_pub_in_tests.py <repo> [--write]`。 |
| [scripts/verify_no_toml_mod_comments.py](scripts/verify_no_toml_mod_comments.py) | **§2.5 绝对口径:每一个 `*.toml` 与每一个 `mod.rs` 零注释**(user directive,check 51):tree-wide 覆盖 `//` / `///` / `//!` / 嵌套 `/* */` / 行尾注释 / TOML `#`;TOML 四种字符串与 Rust 字符串 / raw string / 字符字面量 / lifetime 按 span 跳过(单行串未闭合跨行后 `#` 照报);baseline 后缀 `.head-baseline.rs` / `.head-baseline.toml` 先剥再判 scope;`tmp` 不按名排除(git-ignore 机制覆盖 crate-cli scratch)。**已注册 `staged_file_gate.py`(TOML 首次进 gate,`TOML_AWARE` 白名单)**。`python3 <path>/verify_no_toml_mod_comments.py <repo>` 单独跑;fixtures `scripts/fixtures/toml-mod-comments/{compliant,violating}`(compliant 0/exit 0,violating 8 真违规/exit 1),`scripts/self_test_no_toml_mod_comments.py` 双向 + fixer 幂等 + gate 四向断言;audit e2e 双向(compliant 51/51,violating check 51 FAIL 精确 8 hits)。pitfalls §94。 |
| [scripts/verify_package_exclude.py](scripts/verify_package_exclude.py) | **§13.2 可发布 crate 必须从 crates.io 排除非代码治理/CI/构建文件**:扫描所有 `Cargo.toml` 的 `[package].exclude` 与 `[workspace.package].exclude`(支持 `exclude.workspace = true`,跳过 `publish = false` / `publish = []`),强制排除 `AGENTS.md`、`CLAUDE.md`、`.agents`、`.claude`、`.codex`、`.cursor`、`.githooks`、`.github`、`target`。按缺失项逐条报告,已同时注册于 `audit_rust_standards.py` 与 `staged_file_gate.py`(`TOML_AWARE` + `FILE_SCOPED`,由 `~/.git-hooks/pre-commit` 在提交时强制拦截)。配套双向 + 变异 + hook 集成自测 `scripts/self_test_package_exclude.py`。`python3 <path>/verify_package_exclude.py <repo>` 单独跑。 |
| [scripts/verify_crates_io_manifest.py](scripts/verify_crates_io_manifest.py) | **§13.2 可发布 crate 必须满足 crates.io 元数据硬限**:扫描所有 `Cargo.toml` 的 `[package]` 与 `[workspace.package]`(支持 `*.workspace = true`,跳过 `publish = false` / `publish = []`),强制校验 `description <= 1000` 字符、`keywords <= 5` 且每项为 `1..=20` 合法 ASCII 字符(`[A-Za-z0-9][A-Za-z0-9_-]*`)、`categories <= 5`,提前拦截 crates.io 发布 400 拒收。已同时注册于 `audit_rust_standards.py` 与 `staged_file_gate.py`(`TOML_AWARE` + `FILE_SCOPED`,由 `~/.git-hooks/pre-commit` 在提交时强制拦截)。配套双向 + 变异 + hook 集成自测 `scripts/self_test_crates_io_manifest.py`。`python3 <path>/verify_crates_io_manifest.py <repo>` 单独跑。 |
| [scripts/verify_no_inline_cfg_test.py](scripts/verify_no_inline_cfg_test.py) | **§14.4 单测必须在 `tests/` 目录里:production file 里不得有 inline `#[cfg(test)] mod tests { ... }` 块**(user 原话「src 里所有单测删除」,check 8)。**结构化区分两种形状**:违规形状 = `#[cfg(test)]` 后面跟着**带 body 的** `mod name { ... }`;**合规形状** = `#[cfg(test)] #[path = "../tests/mod.rs"] mod tests;`(`#[path]` include,把 production/test 边界交给 file path 表达,hyperlane / euv / ctares 三仓都是这个形状,**不得误报**)。原 check 8 是 diff-scoped 的 `git diff -U0` 管道,**结构上恒过**(exit code 是 `head` 的),且只看得见分支新增行 —— production file 里早就存在的违规永远不报。本脚本 tree-wide 扫,`audit_one` 供 hook 用。**audit check 8 + `staged_file_gate.py` 双注册**(只在 audit 里跑 = 提交时不生效)。`python3 <path>/verify_no_inline_cfg_test.py <repo>` 单独跑;自测 `scripts/self_test_no_inline_cfg_test.py`(inline block 报 / `#[path]` include 不报 / 无 body 声明不报 / `#[cfg(all(test, unix))]` 报 / `//` 注释与 doc 注释里的块不报 / tests/ 树不扫);三仓实测 0 违规。pitfalls §104。 |
| [scripts/verify_no_test_in_production.py](scripts/verify_no_test_in_production.py) | **§14.4 单测必须在 `tests/` 目录里的另一半:production file 里不得有裸 `#[test]` 函数**(check 4)。原 check 4 是 diff-scoped 的 `git diff | awk` 管道 —— **只看 diff,不看 file**(已躺在 production file 里的违规永远不报),**且 hook 完全跑不了它**(没有 `audit_one` 脚本供 `staged_file_gate.py` 驱动),**并且只认字面量 `#[test]`**(`#[tokio::test]` / `#[async_std::test]` / `#[wasm_bindgen_test]` 同样标着测试函数,换个写法就绕过)。本脚本 tree-wide 扫,`audit_one` 供 hook 用。**结构化判定**:属性路径末段 `test` / `wasm_bindgen_test` 或 `::test` 形式 → **必须挂在 fn 上** → **注释与字符串先屏蔽**(文档注释 / 块注释 / 字面量 / raw string 里写的 `#[test]` 是散文不是测试;屏蔽后的副本同时供 §14.4 inline block 的 brace 计数复用)**字符字面量也必须屏蔽**(`'{'` 的不配对花括号会让 inline block 范围一路开到文件末尾,后面真正该报的 `#[test]` 全部静默消失);判字符字面量用 `'(?:\\.|[^'\\])'` 恰好一个字符的规则,写成 `*` 会把 lifetime `'a` / `'static` 与远处引号配成一对吞掉中间代码→ **inline `#[cfg(test)] mod { }` 块内部不报**(那个形状归 `verify_no_inline_cfg_test.py`,一个错误一条 finding)。**audit check 4 + `staged_file_gate.py` 双注册**(只在 audit 里跑 = 提交时不生效)。`python3 <path>/verify_no_test_in_production.py <repo>` 单独跑;自测 `scripts/self_test_no_test_in_production.py`(裸 `#[test]` / `#[tokio::test]` / `#[wasm_bindgen_test]` / 非 cfg(test) mod 里的 `#[test]` / 含不配对花括号的 inline block 之后的 `#[test]` / 含 lifetime 的文件各报 1 条;inline block / `#[path]` include / doc 注释 / 字符串 / 块注释 / tests/ 树全不报);三仓实测 0 违规。pitfalls §106。 |
| [scripts/fix_no_toml_mod_comments.py](scripts/fix_no_toml_mod_comments.py) | §2.5 auto-fixer:复用 verifier 的 scanner span(单 parser 双消费),comment-only 行整行删除、行尾注释切除后 rstrip、多行块注释中段行删除;**不做空行归一**(留给 fix_dep_order.py / §6.1,Phase 1 排第一位先跑)。默认 dry-run,`--write` 落盘 + 逐文件 re-verify,幂等;`--files` 限定范围(whitespace split 兜底)。`python3 <path>/fix_no_toml_mod_comments.py <repo> [--write] [--files ...]`。 |
| [scripts/verify_no_qualified_std_path.py](scripts/verify_no_qualified_std_path.py) | **§6.3 std 条款:sub-file 不得消费 `std::` 根的限定路径,import 收编最外层 lib.rs / mod.rs**(check 47)。豁免:`use` 行、顶层 lib.rs/main.rs/build.rs、`fn fmt` 返回、字符串/字符字面量(多行串整文件 blanking)、**`macro_rules!`/`quote!`/`quote_spanned!` body**(token 在下游 crate 展开,与字符串同理, 钦定类别)。扫描器三铁律:raw string 必须 backreference 配对(`r(#*)".*?"\1`)、字符字面量**恰好一个字符**(`'(?:\\.|[^'\\])'`,`*` 会把 lifetime `'a`/`'_` 与远处引号误配成串,ctares 实测 27/203 hits 静默丢失)、blanking 保换行(offset 与行号 1:1)。自测 `scripts/self_test_no_qualified_std_path.py`(lifetime/char、raw-string、macro body、dual-Error demotion 六向)。pitfalls §97。 |
| [scripts/fix_no_qualified_std_path.py](scripts/fix_no_qualified_std_path.py) | §6.3 auto-fixer(刻意**不进** rust_pre_commit AUTO_FIXERS —— 它改 import 结构,冲突要人工判):按 verifier 同款 scanner 找 hits,首个大写段切 import/tail(`std::time::Duration::from_secs` → root `use std::time::Duration;` + 现场 `Duration::from_secs`),root 冲突降级命名空间形式(同 leaf 两 path:字典序小者留 bare,大者降 `use std::io;` + `io::Error`;`std::thread::Result` 撞 prelude 降 `thread::Result`);import 写 crate root 尾部 private-use 组(tests/mod.rs 是独立 crate root)。默认 dry-run,`--write` 落盘 + re-verify + 幂等。**跑完必须 `cargo check --workspace --all-targets`**,E0252/E0404/E0659 坐标驱动修冲突(pitfalls §97)。`python3 <path>/fix_no_qualified_std_path.py <repo> [--write]`。 |

** 修了 gate 的一个真实误报(拆分搬迁会把存量债算成新增)**:`staged_file_gate` 原本只按 `HEAD:<同一路径>` 取基线,只有 git 记成 `R`(rename)时才回退到旧路径。**结构性搬迁几乎不会被记成 R**:一个源文件拆成 N 个目标时,git 只把其中**一个**配对成 rename(如 `renderer/impl.rs → webgpu/impl.rs` 记成 `R059`),其余目标(`canvas/impl.rs` / `state/impl.rs` / `descriptor/impl.rs`)基线为空;`D old` + `M new` 的部分修改更是只拿到**残缺的** HEAD 副本。两类情况都让**搬迁过来的存量债**被算成「本次提交新增」,实测 euv §1.3d 搬迁一次报出 **1235 条假阳性**(仓库级真实数:hardcoded 3182→3163、doc-comment 789→746,都是**下降**)。修法:`head_content()` 改为**并集基线** = 自身 HEAD 内容 + 匹配的拆分源(候选池从 `--diff-filter=D` 扩到 `ADR`,新增 `_same_or_nested_dir` 双向嵌套判断 + `SPLIT_MIN_OVERLAP=0.30` 的 Jaccard 重叠门槛,只接受有实质重叠的源,宁可漏配不可错配)。修后 1235 → 54 → 6 → 0,且注入一条真违规后仍能报出(+1)。**教训**:结构不变时出现「看起来像新增」的巨额违规数,第一反应应该是**质疑基线**而不是相信报告 —— 逐 verifier 做仓库级 HEAD vs 工作树对拍是唯一裁判。
** gate 并行化(566 文件巨型提交从 ~10.5 分钟/遍降到 ~2.5 分钟/遍)**:`staged_file_gate.py` 原串行结构是「每文件 × 25 verifier × 2 遍(工作区 + HEAD 基线) + 每文件 2 次全量 `git diff --cached --name-status` 子进程」,568 文件提交实测单遍 10.5 分钟,而 `prepare-commit-msg`(git-standards §3.6 反 `--no-verify` 设计,git 无法跳过该钩子)还会**有意的**再跑一遍,合计 21 分钟。修法两处,语义零变化: 全量 diff 清单 + 所有 rename/split 源的 `git show HEAD:` 内容**每轮只算一次**(原来每文件重算,566 文件 = 1132 次冗余全量 diff),`head_content` 拆成 `parse_staged_listing` + `baseline_for(ctx)`,并集基线/Jaccard/rename 回退逻辑原样保留; 文件级检查进 `multiprocessing.Pool`,worker initializer 每进程加载一次 verifier,`pool.map` 保输入序 → 报告与串行逐字节一致;`STAGED_FILE_GATE_JOBS` 环境变量覆盖并发数,=1 走同一 worker 函数的串行路径,Pool 创建失败自动回退串行。实测同一 568 文件提交:pre-commit + prepare-commit-msg **两遍合计 5 分 25 秒**(1227% CPU),gate 判定与旧串行一致(0 新增违规)。**不要**为省时间给 prepare-commit-msg 加缓存/旁路 —— 双跑是 §3.6 的承重结构,只能优化单遍速度。**同日并行化竞态修复**:worker 原先在 `finally` 里各自删除自己的 `.head-baseline.rs` 基线,而 `verify_no_panicking_option_getter` 这类**全仓 rglob 扫描**的 verifier 每文件调一次全树扫描,会在「兄弟 worker 的基线 materialise→unlink 窗口」内读到正在消失的基线 → audit_one ENOENT 崩溃(每次都恰好是这个 verifier,因为它是字典序里第一个真正打开基线文件的)。修法:worker 只物化不删除,main 在启动时清扫上轮残留、结束后统一删除本 run 全部基线(try/finally,pool/串行/异常路径都覆盖),rs_files 去重防同路径并发写。3×300 文件满负载压测 0 崩溃 0 残留。

| [scripts/rust_pre_commit.py](scripts/rust_pre_commit.py) | ** user 钦定:单条命令完工 loop**。Phase 1 auto-fixers(fix_no_toml_mod_comments / fix_dep_order / strictify_tests_layout / doc_comment_audit 四套幂等)+ Phase 2 audit 54-check + Phase 3 crate fmt 双跑 + --check 幂等 + Phase 4 clippy --all-targets + Phase 5 cargo test --no-run。**Phase 1↔Phase 2 loop 至多 3 次**(auto-fix 可能 unblock audit findings),exit 非零 = 必须修到 0 才能 commit。`python3 <path>/rust_pre_commit.py <repo>` 单条命令,`--audit-only` / `--no-fix` / `--max-iters N` / `--no-scope` / `--base <ref>` 子标志。这是 user "编码前 skill 加载 + 编码后脚本 loop" 的闭环脚本,任何 Rust 任务完工的唯一条件 = 此脚本 exit 0。**`--no-scope` 整仓 sweep 的守卫要求 `scope is not None`**(scope is None → 三个文件列表全空 → 守卫把每个 fixer 在调用前就 `continue` 掉,banner 却照样说 "fixers may rewrite any file"):整仓模式删掉裸 `--files` + drift 传 `scope_resolved=None` + 整仓改写打印 "rewrote N file(s) (whole-repo sweep)"。回归测试 `scripts/self_test_pre_commit_scope.py`(11 项断言 + 2 个 mutation)。pitfalls §105。 |
| [scripts/self_test_pre_commit_scope.py](scripts/self_test_pre_commit_scope.py) | **`rust_pre_commit.py` 的作用域回归测试** —— 覆盖 `--no-scope` 整仓模式的四层缺陷:守卫无条件 `continue` 导致 fixer 一个都没跑 / argv 留裸 `--files` 让 `strictify_tests_layout` 与 `doc_comment_audit` 读到空 scope / drift 检测在整仓模式把每个被改文件都报成 "OUTSIDE the change scope" 假阳性 / 整仓改写静默无报告。11 项断言:整仓模式真的跑 fixer(12 行 Phase 1) / 整仓模式不跳过 Phase 1 / `_drop_empty_files_flag` 删空 flag 但保留有值的 / **argv 捕获断言**(整仓模式没有任何 fixer 收到裸 `--files`;scoped 模式每个文件是独立 argv 元素,不是空格拼接的一个路径)/ 整仓模式无 drift 假阳性 / 整仓改写必须报告 / scoped 无变更时跳过 fixer / scoped 不动未改文件。**变异验证两向**:把守卫改回无条件 → FAIL;把裸 `--files` 放回去 → FAIL;还原 → PASS。fixture 用真实 git 仓(临时目录 + `core.hooksPath` 指向空目录,避免被全局 hook 拦)。`python3 scripts/self_test_pre_commit_scope.py`。pitfalls §105。 |
| [scripts/check_cargo_bin_shadow.sh](scripts/check_cargo_bin_shadow.sh) | 验证 rule 13 无 PATH-shadow(`~/.cargo/bin` 下与 rustc/cargo spawn 工具同名的非 rustup-managed 二进制 —— rustc 链接器 `cc` bare-name 撞 stale 二进制会让每个 build script 缺 `.exe`,参见 [references/cargo-tool-shadow.md](references/cargo-tool-shadow.md))。`bash <path>/check_cargo_bin_shadow.sh [CARGO_BIN_DIR]` 默认扫 `~/.cargo/bin`。 |
| [scripts/strictify_tests_layout.py](scripts/strictify_tests_layout.py) | §14.4 / §14.5 / §14.7 auto-fixer。删注释、合并冗余空白、把违规的 fn.rs use 重新规范到 mod.rs 的 `pub use`。`python3 <path>/strictify_tests_layout.py <repo_root>` in-place rewrite,**幂等**(二次运行 0 diff)。**只对 tests/ 跑,绝不对 src/** —— 写文件名白名单是 mod.rs/fn.rs,跑在 src/ 上会把源码注解乱删。 |
| [scripts/verify_features_order.py](scripts/verify_features_order.py) | **§13.7 `features = [...]` 数组内部排序校验(user 钦定「优先长度,其次字典序」)** —— `verify_dep_order.py` 只排 dep block 内的 entry,**不看 entry 里面 `features = [...]` 数组的元素顺序**,这是规则覆盖的空白。本脚本补上:每个依赖的 features 数组按 **primary = 元素字符串长度升序,secondary = 元素文本 ASCII 字典序升序** —— 与 §13.7.3 块内 entry 排序**同一个 sort key**(`entry_sort_key` 返回 `(total, key)`),所以 features 数组和它所在的 dep 块视觉节奏一致。**只改顺序不增删 feature**(feature 对 cargo 是集合,顺序无语义,纯可读性规则)。**有意跳过两处**:`[[bin]]` 的 `required-features = []`(不同 key,用 `(?<![\w-])` 前瞻排除);**数组内含注释**的数组(重排会让注释悄悄改指对象,整段跳过且不报错,需人工判断)。被 `audit_rust_standards.py` check 22 调用;也可单独 `python3 <path>/verify_features_order.py <repo_root>` 跑。Fixture `~/.hermes/cache/scratch/feat-order-fixtures/{compliant,violating,tiebreak,required_only,with_comment}` 双向自测 —— **`tiebreak` fixture 是关键**:同长度元素 `Gpu`/`Zebra`/`Apple` 乱序,证明规则是「长度优先 + 字典序 tiebreak」而非纯 alphabetic。实测:hyperlane 仓 36 manifest 报 7 处真违规(从未被本规则覆盖过),euv 仓 8 manifest 0 violations。 |
| [scripts/verify_no_redundant_accessor_pub.py](scripts/verify_no_redundant_accessor_pub.py) | **§L lombok accessor 禁止显式 `pub`(user 钦定)** —— `lombok_macros::Visibility` 的 `Default` 就是 `Public`(`lombok-macros/src/visibility/enum.rs`:`#[derive(Default)] enum Visibility { #[default] Public, PublicCrate, PublicSuper, Private }`),所以**不写可见性 = 生成 pub accessor**,显式写 `pub` 是纯噪声。**6 种冗余形式全部禁止**:`#[get(pub)]` / `#[get(pub, type(copy))]` / `#[get(type(copy), pub)]` / `#[set(pub)]` / `#[get_mut(pub)]` / `#[get(pub, type(clone))]` (以及 `#[new(pub)]` / `#[with(pub)]` —— 那两个属性根本没有可见性槽位)。**收窄可见性不受影响、必须保留**:`#[get(pub(crate))]` / `#[set(pub(crate))]` / `#[get_mut(pub(crate))]` / `#[get(pub(crate), type(copy))]` / `#[get(pub(super))]` —— verifier 用「裸 `pub` token(后面不跟 `(`)」判定,所以所有 `pub(...)` 括号形式原样通过。被 `audit_rust_standards.py` check 23 调用;也可单独跑。Fixture `~/.hermes/cache/scratch/accessor-pub-fixtures/{violating,compliant,tricky}`:violating 6 处全抓,compliant 含 9 种合法形式(含全部 `pub(crate)` 变体)0 误报。 实测:euv 仓 919 文件 111 处真违规,hyperlane 仓 378 文件 12 处。 |
| [scripts/verify_no_redundant_accessor_attr.py](scripts/verify_no_redundant_accessor_attr.py) | **§L lombok accessor 禁止裸属性(user 钦定)** —— 每个 derive 都为每个字段生成 accessor,`Data` 一次给全三个(`generate/fn.rs` 调 `inner_lombok_data(input, true, true, true)`),`Getter`/`GetterMut`/`Setter` 各给一个,**裸 `#[get]` / `#[get_mut]` / `#[set]` 全是 no-op,必须删除**。**derive 不提供的那个属性是 load-bearing,保留**:`#[derive(Getter)]` 上的 `#[set]`、`#[derive(GetterMut)]` 上的 `#[get]`。带参数的属性(`#[get(type(copy))]`、`#[set(skip)]`)参数是配置,永不视为冗余。|
| [scripts/verify_lombok_accessor_contract.py](scripts/verify_lombok_accessor_contract.py) | **§17.8.1 + §17.14 两条 lombok accessor 规则的脚本化(user 钦定,check 51)** —— 此前这两条只有规则文本、**无任何脚本强制**,现补上。**Rule A(`§17.8.1` 基础类型必须 `type(copy)`)**:`bool` / 整型 / 浮点 / `char` 字段缺 `#[get(type(copy))]` 即违规 —— lombok 生成 `&T`,每个调用点都要 `*` 解引用。**Rule B(`§17.14` 非 pub 字段必须显性收窄)**:字段是 `pub(crate)` / `pub(super)` / private 且 `#[get]` / `#[set]` / `#[get_mut]` 里没有 `pub(crate)` / `pub(super)` / `private` 即违规 —— accessor 默认 `pub`,静默把内部字段升格成公开 API。**无属性的字段照样检查**(derive 默认就生成 accessor,这正是 Rule B 的靶心)。**豁免**:`#[get(skip)]` 字段(不生成 accessor,无从收窄)、无 accessor 生成型 derive 的 struct、非基础类型(`String` / `Vec` / `Option<T>` / `HashMap`)、**以及模块私有 struct 里的非 pub 字段** —— struct 本身不可从 crate 外到达,其上的 `pub` accessor 不构成任何泄漏(实测:`pub(crate) struct` 上的 `pub fn` 对外部 crate 不可达),只有 **struct 是 `pub`** 时 Rule B 才成立。属性可拆多行(`#[get(type(copy))]` + `#[get(pub(crate))]`),verifier 合并全部属性参数后判定。fixture `~/.hermes/cache/scratch/lombok-contract-fixtures/{violating,compliant,tricky}` 双向自测:violating 4 真违规 / compliant 0 / tricky 0(6 种易误报形态)。**真仓命中:hyperlane 48 / euv 532 / ctares 99 (baseline; re-measured : 0)/ vice-city-web 491**(vcweb 经 `pub use euv::Data` 间接使用 lombok,同样适用)。 |
| [scripts/verify_no_redundant_accessor_attr.py](scripts/verify_no_redundant_accessor_attr.py) | **§L 裸 `#[get]` / `#[get_mut]` / `#[set]` 也禁止 —— 默认都是生成的**(user 钦定新增,check 24)。`#[derive(Data)]` **就是** `Getter + GetterMut + Setter` 三合一,所以 derived struct 的字段**本来就有** accessor,写一个无参数属性只是把默认值又说一遍:`#[get]` / `#[get_mut]` / `#[set]` 全部冗余,直接删属性。与 check 23(`verify_no_redundant_accessor_pub.py`)是**同一规则的两级**而非重复:23 抓「显式写 pub」,24 抓「删掉 pub 之后剩下的裸属性」。**携带真实信息的属性必须保留**:`#[get(pub(crate))]`(收窄可见性,§17.14 暴露面规则)/ `#[get(type(copy))]`(改返回类型)/ `#[get(skip)]` / `#[set(skip)]`(把字段排除出生成)/ `#[set(Into)]` / `#[set(clone)]`(参数转换)。`#[new(...)]` / `#[with(...)]` **不在本规则范围** —— `New` / `With` 是独立 derive,`Data` 不蕴含,属性永远有意义。**两个关键豁免**:(a) 文件内**没有任何 accessor 生成型 derive**(`Data` / `Getter` / `GetterMut` / `Setter`)时整个文件跳过 —— 那时 `#[get]` 是唯一创建 accessor 的东西,不是冗余;(b) 注释行永不计数(`// mentions #[get]` 是文档不是属性)。`get_mut` 在 `get` 之前匹配,`#[getter]` / `#[get_all]` / `#[setter]` 这类更长属性名不误报。`python3 <path>/verify_no_redundant_accessor_attr.py <repo>` 单独跑;fixture `~/.hermes/cache/scratch/accessor-attr-fixtures/{compliant,violating,tricky}` 双向自测(compliant 5 类合法形式 0 误报 / violating 3 真违规 / tricky 只抓 2 个真裸形式)。**已注册进 `staged_file_gate.py`**(四向实测:干净 0 / 注入 `#[get]` 阻断 / 新建未跟踪文件阻断 / 历史债文件修好后放行)。三仓实测:**euv 70 真违规** / **hyperlane 23** / **ctares 0**。 |
| [scripts/verify_no_redundant_accessor_derive.py](scripts/verify_no_redundant_accessor_derive.py) | **§17.16 三个 accessor 宏拼在一起 = 写 `Data` 就够(user 钦定,check 53)** —— `Data` **不是**「另一种写法」,它**就是** `Getter + GetterMut + Setter`,lombok 自己证:`Getter`→`inner_lombok_data(input,true,false,false)` / `GetterMut`→`(false,true,false)` / `Setter`→`(false,false,true)` / `Data`→`(true,true,true)`,同一个生成器只差三个 bool(10.2.4 `src/lib.rs`)。`Data` 声明 `attributes(get, get_mut, set)`,与三宏的并集一致 → **字段上的 `#[get(pub(crate))]` / `#[get_mut(skip)]` / `#[set(type(Into))]` 一字不改照常生效**,换 derive 不换语义。**只写两个不违规**(`Getter + Setter` / `GetterMut + Setter` 没有合并宏,拆分是唯一形式)。**两种消息**:三件套写全 → 报「改写 `#[derive(Data)]`」;`Data` 与三件套并存 → 报「删掉独立的三个」(那种写法根本编译不过,方法重复定义)。**豁免**:`enum`/`union`(`inner_lombok_data` 的 `_ => panic!(UNSUPPORTED_DATA_DERIVE)` 直接拒绝,trio 挂不上);注释 / doc comment / raw string 里的 `#[derive(...)]` 是文档不是代码;顺序无关(`Setter, GetterMut, Getter` 同样违规);path 限定按最后一段判名(`lombok_macros::Data`)。**audit + staged_file_gate 双注册**(只在一处强制 = 不是规则)。自测 `scripts/self_test_no_redundant_accessor_derive.py`(compliant 0 / violating 4 精确 / tricky 0 / audit_one 双向 / gate 四向:暂存 trio 拦、`Data` 放行、历史债不拦、新 trio 照拦)+ **变异验证三向**(关规则 / 放开 struct 作用域 / 关注释屏蔽,全部 FAIL,还原 PASS)。Fixture `scripts/fixtures/accessor-derive/{compliant,violating,tricky}`。**真仓:hyperlane 3(`core/src/route/struct.rs:22` / `type/src/request/model/struct.rs:44` / `type/src/response/struct.rs:7`)/ euv 0 / ctares 0(`debug/src/main.rs:25` 是 `Getter + Setter` **两个**,没有合并宏 → 按规则放行)/ vice-city-web 0 / hyperlane-drop 0。** |
| [scripts/verify_no_redundant_accessor_derive.py](scripts/verify_no_redundant_accessor_derive.py) | **§17.16.1 所有字段都跳过 mutator 时,`Data` 应该是 `Getter`(user 钦定)**。非空 named / tuple struct 的所有字段都明确禁用 `get_mut` 和 `set`,且至少保留一个 getter → 改用 `Getter`,并删掉该宏不支持的 `get_mut` / `set` helper 属性。保留 getter 参数及其他 derive;任一字段仍生成 mutator 就保留 `Data`,不按调用点缩 API。空 / unit / 零 accessor 类型不属于本规则;字段带 `cfg` / `cfg_attr` 时不猜测无条件形状。lombok 10.2.7 生成前会合并全部 skip flags,重复同名属性中任一 `skip` 都会禁用该类 accessor,顺序无关。`--rule getter-only` 与 `--rule trio` 独立接入 audit,同一 verifier 的 `audit_one` 接入真实 staged-file hook;检查编号及总数从实际 `CHECKS` 读取。先用锁定宏版本的编译探针、fixture 与真实 hook 正反例验证规则,再迁移生产源码,最后用 rustdoc JSON 比较 getter API 前后不变。详见 [§17.16.1](references/17-lombok-derives.md)。 |
| [scripts/fix_dep_order.py](scripts/fix_dep_order.py) | §13.7 dep-block auto-fixer。`**默认 dry-run**,改 `Cargo.toml` 4 类 dep 块 entry 顺序:本地组在前 → 单空行分隔 → 三方组在后;组内按 entry 完整长度升序(含 features/fields 的 whitespace-agnostic 字符数),长度相同按 dep key 字典序。**平表**(`[patch.crates-io]` 与 `[features]`,2026-10-29 加入)没有本地/三方之分,整表按同一 key 扁平排序、无分组空行。**不动 entry 文本/块外内容/注释/fixture(`*/tmp/test_*` 自动跳过)**。`python3 <path>/fix_dep_order.py --write <repo_root>` 真正落盘(**默认不留 .bak**(2026-09-26: git 历史是 source of truth,`--no-backup` 是冗余的标记,保留只为向后兼容);想留 .bak 加 `--backup`)。完成后自动调用 `verify_dep_order.py` 二次确认,**幂等**(0 violations → "Nothing to do")。 |
| [scripts/verify_dep_order.py](scripts/verify_dep_order.py) | **§13.7 依赖块排序校验 + §13.7.2 跨段空行(canonical 严格版, user 钦定:任意两个连续 `[]` 段之间,最后一个 entry 之后必须**正好 1 个空行** —— 0 **和** ≥2 都 FAIL,符合 user 原话"有且只有一个")** + §13.7.3 块内顺序(本地 vs 三方 + 长度升序 + 字典序 tiebreak) + EOF newline + 全文多空行。**段内** entry 之间的空行如 local/third-party 边界**不算**跨段违规 —— verifier 用"最后一个 entry"作锚点区分两种空行。**5 条规则 1 个 verifier**。**平表**(`[patch.crates-io]` 与 `[features]`)按同一 (长度, key) key 扁平排序、无分组空行 —— `[features]` 表的 key 是 feature 名,没有本地/三方之分。被 `audit_rust_standards.py` check 21 调用;也可单独 `python3 <path>/verify_dep_order.py <repo_root>` 跑。Fixture `~/.hermes/cache/scratch/verifier-fixtures/{rename-,cross-section-blank-}{compliant,violating}` 双向自测。 |
| [scripts/verify_keyword_file_purity.py](scripts/verify_keyword_file_purity.py) | **§1.3 + §6.3 双校验**(user 新加,check 23):9 种关键字子文件 column-0 decl kind 纯净化 + **子文件 use 规则放宽**(user 钦定:无 use 也 OK,有 use 必须是 `use super::*;`)+ 全文禁止 `use crate::xxx;` / `use std::xxx;` / `use super::specific_path;` / `use external_crate::xxx;` / `use crate::*;`(`use super::*;` 唯一合法形式)。Fixture `~/.hermes/cache/scratch/rust-std-fixtures/use-rule/{compliant,violating}`:compliant 2 变体 0/exit 0(有 use / 无 use);violating 5 变体共 12 真违规(`use crate::*` / `use crate::Bar` / `use std::cell::RefCell` / `use super::r#helper` / `use external_crate::Foo`)。euv 9 真违规;ctares 16 真违规 (baseline; re-measured : 0)。`python3 <path>/verify_keyword_file_purity.py <repo>` 单独跑。 |
| [scripts/verify_no_impl_trait_params.py](scripts/verify_no_impl_trait_params.py) | **§9.2 非参数位 `impl Trait` 禁止**(user 新加,check 24):扫描所有 fn 签名,凡 `impl <Ident>` 出现在**参数位置以外** → 报错。**参数位置的 `impl Trait` 不算违规**(推断 shim, §9.2a)。**返回位置的 `impl Trait` 不算违规**(RPIT)。**接入 audit 前已双向 fixture 自测**。`python3 <path>/verify_no_impl_trait_params.py <repo>` 单独跑。 |
| [scripts/verify_doc_comment_format.py](scripts/verify_doc_comment_format.py) | **§2.1 + §2.2 doc-comment 四层校验**(user 钦定,check 25 + 35):Layer 1 存在性 / Layer 2 完整性(严格 `/// # XXX` 行匹配防误报)/ Layer 3 格式 / Layer 4 **签名类型精确匹配**(新增)—— `# Arguments` / `# Returns` 中的 `Type` 必须等于 fn 签名的实际类型,doc 块第一个非空 `///` 必须是 prose 不能直接是 section header。逻辑与 `doc_comment_audit.py` 共享 fn 解析但 pure-verifier(不修文件)。**接入 audit 前已双向 fixture 自测**。`python3 <path>/verify_doc_comment_format.py <repo>` 单独跑。 |
| [scripts/verify_module_imports_centralized.py](scripts/verify_module_imports_centralized.py) | **§6.1 + §6.3 + §6.4 三段式 import 集中化校验**(user 新加,check 26):mod.rs 禁注释 + 末行 use super::* / 子文件 use super::*; 唯一合法。** 更正**:删去「lib.rs 私有 use 必须改 pub use」第三段 —— 其前提「私有 import 子文件看不到」被 rustc 实证证伪(私有项对定义模块**及全部后代**可见,`use super::*` 链逐级携带);要不要 `pub use` 是 §18 的问题(跨 crate 读者实证),与 §6.1 无关。** 扩面**:tests 树纳入 §6.1 outermost 规则 —— `tests/` 直下的 mod.rs 是树根可自带导入(含 `use <crate>::*;`),更深层 mod.rs 禁一切直接导入(std / 外部 crate / 本 crate 一律),走 `use super::*;` 链;src-only 的三段布局/lib.rs/sub-file purity 不进 tests 树。`python3 <path>/verify_module_imports_centralized.py <repo>` 单独跑。pitfalls §76/§99。 |
| [scripts/verify_lib_rs_order.py](scripts/verify_lib_rs_order.py) | **§6.1 lib.rs / mod.rs / main.rs 导入组序 + `#[cfg(test)]` 模块位置与单空行分隔校验**(check 29,同步注册于 `staged_file_gate.py` pre-commit hook):严格顺序(普通 `mod` → 空一行 → `#[cfg(test)]` `mod` → `pub use` 本地 → `pub use` 外部 → `pub(crate) use` → `pub(super) use` → private `use`);普通 `mod` 块内禁止空行;**`#[cfg(test)]` 模块(如 `#[cfg(test)] #[path = "../tests/mod.rs"] mod tests;`)必须位于所有普通 `mod` 声明之后且中间有且仅有一个空行**(0 空行、>=2 空行、穿插在普通 `mod` 中或位于 `use`/`pub use` 之后均报违规);非测试 `#[cfg(...)]`(如 `#[cfg(target_os = "linux")]`、`#[cfg(not(test))]`、`#[cfg(feature = "test")]`)仍归普通 `mod`;不同可见性桶相邻必须有一个空行分隔,属性行透传上方空行。配套自动修复脚本 `scripts/fix_lib_rs_order.py`(默认 dry-run,`--write` 落盘)与双向自测 `scripts/self_test_no_lib_rs_order.py`。`python3 <path>/verify_lib_rs_order.py <repo>` 单独跑。 |
| [scripts/audit_rust_standards.py](scripts/audit_rust_standards.py) | 完整 audit 规则集(55 项 check,覆盖 §1 / §2 / §5 / §6 / §9 / §11 / §12 / §13 / §14 / §17 / §18 / §R1.3c / §borrow):关键字文件纯净与首行 `use super::*;`、lib.rs / mod.rs 三段式 import 顺序与集中化、同 root `use` 聚合、`use ... as ...` 禁令、显式类型标注(集合 / 全部 let / 闭包参数)、`#[inline]` 禁用于 cdylib、硬编码字符串入 const.rs、lib.rs `//!` doc block 3 行结构(`//! <pkg_name>` / `//!` / `//! <desc>`,第一行必须等于 `[package].name`)、doc-comment 四层校验、`#[allow]` / `#[expect]` 全树扫描、`self.field` 直读禁令和 Data 宏 accessor 三件套、Cargo.toml dep 块排序 / features 数组排序 / 顶层 section 空行、pub 分组序、tests/ 内 pub 去除、代码文件不得与子目录同级、CI 禁 version bump 与 version 写盘。**False-positive 列表**见 `references/audit-pitfalls.md`(按主题编号:§1-§43 常见误报类、§44-§48 dep-order 与 verifier/fixer 契约、§49-§105 各 check 接入与实测坑);**新增 check 的硬性流程**(脚本 + fixture 双向自测 + 在 audit 第 N 项 wrap)见上文。**判定信号按模板形状分流**(pitfalls §104):模板以 `exit "$exit_code"` 结尾 = **wrapper**,结论看 **exit code**;裸 pipeline(通常 `| head -N`)= **inline**,结论看 **stdout** —— inline 的 exit code 是最后一段(`head`)的,恒为 0,一律按 exit code 判会让这条 check **结构上永远无法 FAIL**。两种形状都必须有"真违规 fixture → 必须 FAIL"的断言(`scripts/self_test_audit_verdict.py` 会跑每条 inline 模板)。 |

## 关键硬性规则(快速记忆)

> **⚠️ 任何一条违反 = 开发者 review 驳回**。下面是 13 条项目级 hard rule,违反任一条 PR 必被打回。完整定义在 `references/` 子文件,本表是 cheat-sheet。

1. **每个目录只放 9 种关键字文件之一**:`const.rs` / `static.rs` / `fn.rs` / `enum.rs` / `struct.rs` / `trait.rs` / `impl.rs` / `type.rs` / `mod.rs`,互不混用(参见 01)。**每个文件 column-0 只能放它对应的关键字** —— `type.rs` 内只能有 `pub type Foo = ...;`、`trait.rs` 内只能有 `pub trait Foo { ... }`、`struct.rs` 内只能有 `pub struct Foo;`、以此类推(user 钦定,user 原话:"type 只能在 type.rs, trait 只能在 trait.rs")。验证脚本:`scripts/verify_keyword_file_purity.py` 通过 column-0 decl regex 列表(`type.rs` 禁 `struct|enum|fn|impl|trait`,`trait.rs` 禁 `struct|enum|fn|impl|type`,etc.)反向匹配,被 `audit_rust_standards.py` check 23 调用。**真仓命中 (baseline)**:ctares `udp/src/attribute/type.rs:13` had `pub trait AnySendSyncClone: ...`;`tcplane/src/handler/trait.rs:58` had `pub struct DefaultHook;` —— **both fixed upstream; re-measured , ctares keyword purity is 0 violations**.
   - **Pitfall(项目级 drift 易被复制)**: 如果当前 `src/page/<feature>/hook/` 目录里已经有 `*_fn.rs`(例 `lighting/hook/lighting_fn.rs`, `raytrace/hook/raytrace_fn.rs` 之前是同一个问题),新增/重命名文件**仍必须用 `fn.rs`**。**不要**为"保持一致"也跟着加 `*_fn.rs`——目录应该保持合法,drift 单独开 PR 修(改目录里全部 `*_fn.rs` → `fn.rs` + `mod.rs` 改成 `mod r#fn;`)。验证: 新写文件前先 `ls <dir>` 看现有命名, 再 grep 仓里同类目录是否已经有 drift 漂移。
   - **Pitfall(`fn.rs` 内禁止 `type` / `enum` / `struct` / `impl` 声明)**: 新写 `compute_child_ops` 时如果顺手定义 `pub(crate) enum ChildOpPlan` 在 `fn.rs` 里,违反 §1.3 关键字文件纯净性。新 enum 必须放 `enum.rs` 并通过 `mod r#enum;` + `pub use r#enum::*;` 暴露,函数文件本身只能含 `fn` 与 `pub fn`。验证:`grep -nE '^(pub |pub\(crate\) )?(struct|type|enum|trait|impl)' <file>` 应只命中注释或 doc string,代码本体 0 行。**例外**:`#[cfg(test)] mod tests { ... }` 块内的 helper `type` 别名(测试专用,不污染 production purity)不算 violation。
      - **Pitfall(bin entry 拆 `src/bin/<name>/main.rs` + sub-files, eastspire/euv-docs 实测)**: 当 CLI / 二进制文件超 ~150 行时,**不要**把所有逻辑塞进单个 `src/bin/<name>.rs`。正确拆分 = 把 bin entry 改成目录,bin entry 文件本身 = `src/bin/<name>/main.rs`(仅含 `fn main` + `mod r#xxx;` mod 声明 + `pub use {...}` glob re-export + 私有 use),业务代码进 `src/bin/<name>/{const,struct,fn,impl,enum}.rs` 关键字文件 + `Cargo.toml` `[[bin]] path = "src/bin/<name>/main.rs"`。这种 layout 与 §1.3 keyword purity 完全兼容。**关键陷阱**:sub-file 的 `use super::*;` **只**继承 main.rs 自己的 `use` 项,不继承 `mod r#xxx;` 声明 —— 所以 main.rs 必须有 `pub use {r#const::*, r#fn::*, r#struct::*};` 一行,否则 sub-file 看不到兄弟模块的符号。详见 [templates/bin-target-with-subfiles.md](templates/bin-target-with-subfiles.md)。audit-pitfalls §39a 同步更新(原条目说 "must not be re-organised" 是错的,正确版本见后)。
2. **`mod.rs` 必须用 raw identifier**:`mod r#struct;` 而非 `mod struct;`,但**文件名**仍是 `struct.rs`(参见 01.4)。**关键字文件也走 raw identifier**:`fn` 是关键字 → `mod r#fn;` (对应 `fn.rs`)。
3. **每一个 `mod.rs` 和每一个 `*.toml` 文件不加任何注释**;**`lib.rs` 必须以 `//!` doc block 开头,不允许纯结构**(参见 02.4 + 02.5 + 06)。
   - **`mod.rs`** — 既不写文件头 `//!`,也不写 `mod r#xxx;` 之间的 `// xxx`,保持纯结构组织。**这一条是硬性规则,不可例外**(user 原话:三段式之外不留任何注释)。** 绝对化**(user directive「toml文件和mod.rs禁止注释」):覆盖**全部注释形式** —— `//` / `///` / `//!` / `/* ... */`(可嵌套)/ 行尾注释,tree-wide 含 `tests/**/mod.rs`,不再只扫 diff。验证:`scripts/verify_no_toml_mod_comments.py`(字符串 / raw string / 字符字面量 / lifetime 按 span 跳过,`"http://x"` 不误报),被 `audit_rust_standards.py` **check 51** 调用;注释检查统一由 check 51 覆盖,旧 check 5(只捕 `//`、diff-scoped)已停用;check 26 的 mod.rs 注释分支已删除(原豁免第 1 行 `///` 与绝对口径矛盾)。auto-fixer:`scripts/fix_no_toml_mod_comments.py`(默认 dry-run,`--write` 落盘 + re-verify,幂等),已注册 `rust_pre_commit.py` Phase 1 第一位。
   - **每一个 `*.toml` 文件(不止 Cargo.toml)** — 零 `#` 注释;字符串内的 `#` 是数据不是注释(`description = "a # b"` 合法)。同一 verifier / fixer / check 51 覆盖;**已注册 `staged_file_gate.py`** —— TOML 文件首次进入 commit gate(baseline 物化为 `Cargo.toml.head-baseline.toml`,其它 verifier 仍只见 `.rs`),新引入注释直接阻断 commit。
   - **`lib.rs`** — **必须**(user 钦定,user 原话:"对于 lib.rs 必须要检查是否存在 //! 注释,注释第一行 //! 后是包名后面是一行 //! 再后面才是内容")以 3 行 `//!` doc block 开头:
     ```rust
     //! <package_name>     // 文本必须等于 [package].name
     //!
     //! <description>      // 项目自身描述
     ```
     验证脚本:`scripts/verify_lib_rs_doc_comment.py` 读最近 Cargo.toml 的 `[package].name`,校验 3 行结构 + 第 1 行文本匹配;被 `audit_rust_standards.py` check 36 调用,exit 1 即违规。**euv 实测触发的 5 真违规**:`core/src/lib.rs:1` 写 `//! euv` 但包名是 `euv-core`;`example/src/lib.rs:1` 写 `//! euv Example` 但包名是 `euv-example`;`docs/src/lib.rs:1` 完全没有 `//!` 块(直接 `mod component;` 开头);`cli/src/lib.rs:1` 写 `//! euv CLI` 但包名是 `euv-cli`;`macros/src/lib.rs:1` 写 `//! euv_macros` 但包名是 `euv-macros`。
4. **`mod.rs` 三段式**:`mod r#xxx;` + `pub use`/`pub(crate) use` + 末尾 `use super::*;`,无空行(参见 06.2)。**可见性前缀按可见性需求决定**:`pub mod r#xxx;` 合法。原因:bare `mod` 事后无法加宽 —— `mod inner; pub use inner;`、`mod inner; pub(crate) use inner;`、`mod inner; use inner;` 全部编译失败(`E0255: inner defined twice`),只有 `pub mod` 能让 `crate::parent::child::*` 保持可解析。**不变**:`lib.rs` 里的 `pub mod`,以及 item 级可见性(`pub` / `pub(crate)` 字段)。**无 verifier 覆盖本条**。
5. **子文件(r#xxx.rs / impl.rs / const.rs / type.rs 等 8 种关键字文件)use 规则**:当文件**有** `use` 时,只允许 `use super::*;` 一种形式;文件**可以完全省略 use**(user 钦定,user 原话:"不是所有文件都必须要需要使用 use super::*, 可以不要 use, 对于 lib.rs, mod.rs 之外的 rs 文件, 是不允许出现 use::super::* 和没有 use 之外的其他写法的")。即:
   - ✅ 文件无 `use` —— OK(`fn foo() {}` 直接开头)
   - ✅ 文件首行 `use super::*;` —— OK
   - ✅ 文件体内 `use super::*;`(任何位置) —— OK
   - ❌ `use crate::xxx;` —— 违规(应该用 `use super::*;` 让父模块 `pub use` re-export)
   - ❌ `use std::xxx;` —— 违规(已在 lib.rs `pub use std::{...}` 集中)
   - ❌ `use external_crate::xxx;` —— 违规(已在 lib.rs `pub use external_crate::...` 集中)
   - ❌ `use super::specific_path;`(不是 `*`)—— 违规(`super::specific_path` 必须通过父模块 `pub use` glob 暴露)
   - ❌ `use crate::*;` —— 违规(子文件应该 `use super::*;`,不是 `use crate::*;`)
   - ❌ **任何 `use ... as ...` as 重命名 —— 违规**(§6.5, user 钦定,user 原话:"类型导入禁止使用 as 重命名,如果类型冲突才在使用的地方使用最短可区分的命名空间")。本禁令适用于**所有** `use` 语句(含 lib.rs / mod.rs 的 `use` / `pub use` / `pub(crate) use`,含分组多行 import 块内的 `as`):`use std::task::Context as TaskContext;` / `fmt::{Write as FmtWrite}` / `pub use std::io::Result as IoResult;` 一律禁止。类型冲突时**不改 import**,在**使用处**写最短可区分命名空间:`fmt::Result` / `io::Error` / `toml_edit::Value`(extern crate 名在所有位置天然在作用域内,无需 import)。本地模块与 std 同名时(如 crate 内有 `mod fmt;`),最短可区分形式升级为全路径 `std::fmt::Result`。验证脚本:`scripts/verify_no_import_rename.py`(use 块状态机,覆盖多行分组 import),被 `audit_rust_standards.py` check 37 调用。三仓实测收敛:hyperlane 2 / euv 6 / ctares 1 → 全部 0。**Pitfall(别名替换前必须确认别名指向)**:euv cli 的 `FmtResult` 是**本地 struct**(`cli/src/fmt/struct.rs`),不是 std 别名 —— 盲目全局替换 `FmtResult → fmt::Result` 会把 struct 定义改炸(E0425/E0433)。正确流程:先 `grep -rn "struct <Alias>\|type <Alias>\|enum <Alias>"` 确认别名没有本地定义,再替换使用处。
   - **范围**:本规则只适用于 `lib.rs` / `mod.rs` **之外**的 .rs 文件(8 种关键字文件 + `bin/<name>/main.rs` 等);lib.rs 走 §2.4 / §6.1 三段式规则;mod.rs 走 §6.2 三段式 + 末行 `use super::*;` 规则。
   - **§6.6 同 root 的 `use` 必须聚合成一个 brace 语句**(user 钦定,user 原话:"同一作用域内,相同 crate/模块 root 的 use 必须聚合成一个 brace 形式语句,禁止拆成多行独立 use")。**违规**:`use std::ffi::c_void;` + `use std::path::Path;` 同文件同作用域两条独立语句 → 必须写成 `use std::{ffi::c_void, path::Path};`。**分组粒度 = (root, visibility) 二元组** —— 跨 visibility(`pub use std::X;` + `use std::Y;`)**豁免**,因为这是 rustfmt **实测保持分离**的有意语义(见 references/06-module-imports.md §6.6 的实测表:stable 1.9.0 与 nightly 1.101.0 的 `imports_granularity = "Crate"` 都不合并 `pub use`,且 `imports_granularity` 是 nightly-only 选项,三仓均无 `rustfmt.toml`,所以 rustfmt 永远不会替你合并)。**其余 7 条豁免**:不同 root / glob 与非 glob 并存(合并会改解析语义)/ fn 体内部 use(§6.4 已禁)/ `#[cfg(test)] mod tests` 内 / `#[cfg(...)]` gate 的 import(**合并会把属性提升到整个 brace 组导致非目标平台编译炸**,ctares `server-manager/src/lib.rs:31` 即此形态 → 该 crate 已于移出 ctares,现用 hyperlane `performance/src/lib.rs:29-30`(`#[cfg(unix)] use std::os::unix::fs::PermissionsExt;` 紧跟 `use std::{...}` brace 块))/ 无 root 的 `use { ... }` re-export 块(归 §6.1)/ 被另一个 §6.1 stage 隔开的对。**优先级:§6.1 三段式顺序 > §6.6 聚合** —— 聚合若要求把 import 移过 stage 边界,**以三段式顺序为准**,verifier 不报(否则破坏 check 27)。**注释不算 stage 边界**:注释夹在两条同 root `use` 之间仍报出并合并。验证脚本:`scripts/verify_use_aggregation.py`(use 块状态机 + 花括号深度跟踪,只扫顶层),被 `audit_rust_standards.py` check 41(列表第 40 项)调用,并已注册进 `staged_file_gate.py` hook。三仓实测euv **1 违规文件 / 1 hit**(`macros/tests/mod.rs:12`)/ ctares **0** / hyperlane **0** —— grep 粗扫数字远高于此属正常,粗扫会把**已是 brace 形式**的 `use std::{` 也计入。
   - **验证脚本**:`scripts/verify_keyword_file_purity.py` 通过两个 check 联合作业:(a) `_check_first_line_super` —— 文件**第一个 use 行**必须是 `use super::*;`(或根本没有 use);(b) `_check_use_centralized` —— 整文件扫 `USE_FORBIDDEN` 正则 (`use\s+(crate::|super::(?![*])|std::|[a-zA-Z_]\w*::)`),只豁免 `use super::*;` 一行。被 `audit_rust_standards.py` check 23 调用。
   - **历史**:`verify_keyword_file_purity.py` 之前强制要求子文件首行**必须**是 `use super::*;`(不允许省略); user 明确放宽为"可以不要 use" —— 本次提交在 `_check_first_line_super` 把"必须 `use super::*;`"改为"有 use 时必须是 `use super::*;`,没有 use 也 OK"。
   - **真仓命中**:euv 9 真违规(`use std::cell::RefCell;` / `use std::time::...` / `use lombok_macros::...` 等散落子文件);ctares 16 真违规 (baseline; re-measured : 0)(含 `use std::os::windows::process::CommandExt;` / `use super::r#enum::Color;` / `use crate::*;` 等)。所有命中都是子文件体内**错用**其他 use 形式,不是首行缺 `use super::*;` 的问题。
   - **Pitfall(lib.rs 统一导入 vs 子文件重复 import)**: 子文件已经通过 `use super::*;` 拿到父模块 `pub use std::{...}` block re-export 的所有符号,函数体内**禁止再次写 `use std::xxx::yyy;`**——`std` / 标准库集合类型(`HashMap` / `HashSet` / `Vec` / `VecDeque` / `Cow` / `Rc` 等)已在 lib.rs `pub use std::{...}` 集中导入,sub-file 直接写 `HashMap` / `HashSet` 不需要前缀。验证:写新 fn 时先 `grep -E '^pub use ' <crate>/src/lib.rs | head` 看 lib.rs 已 re-export 什么,再决定是否需要 fn 内 use。如果 fn 内仍然 `use std::xxx;` → clippy `unused_imports`(因为已经被 super::* 引入),review reject。
6. **所有 `let` 绑定 / 闭包参数必须显式类型标注**,禁止 `let items = Vec::new();`(参见 05.1)。
   - **`let` 绑定必须标注类型**(user 钦定,user 原话:"let 的类型必须要显示标注 (包含 let _ = )")——`let x = 5;` / `let s = "hello";` / `let _ = fs::remove();` 一律禁止;必须 `let x: u32 = 5;` / `let s: &str = "hello";` / `let _: Result<()> = fs::remove();`。`let _ = expr;` 也算违规——丢弃的值类型携带信号(reader 必须知道丢的是什么),用 `let _: T = expr;` 显式给出。验证脚本:`scripts/verify_let_type_annotations.py` 正则 `^\s*let\s+(?:mut\s+)?(?P<pat>...)\s*=\s*` 捕所有无 `: T` 的 let(包含 `let _`);被 `audit_rust_standards.py` check 32 调用。**子集脚本** `verify_explicit_type_annotations.py`(check 31)只捕 collection constructors(子集保留作为 fast-path)。
   - **闭包参数必须标注类型**(user 钦定,user 原话:"闭包参数需要显示标注")——`|x| x * 2` 禁止,必须 `|x: u32| x * 2`。例外:`||` 空参、`|..|` rest pattern、`|(a, b): &(T, U)|` 元组解构带类型。验证脚本:`scripts/verify_closure_type_annotations.py` Python split-comma 解析闭包参数,逐个检查有无 `: T`;被 `audit_rust_standards.py` check 33 调用。
   - **Pitfall(`and_then` 闭包接收的是 Ok 值不是 Err, 实测)**: `Result<T, E>::and_then(F)` 要 `F: FnOnce(T) -> Result<U, E>`,**闭包接收 `T` 不是 `E`**。常见误标:`write_all(&data).and_then(|_: std::io::Error| flush())` — 编译器报 `type mismatch in closure arguments` (E0631)。正确:`write_all(&data).and_then(|_: ()| flush())`。验证:对所有 closure 标注做 `cargo check`,不能只过 audit(verifier 不验证类型,只查 `: T` 存在)。
   - **Pitfall(`Option::map_or` 闭包按值接 `T`,不是 `&T`, 实测)**: `Option<T>::map_or(default, F)` 要 `F: FnOnce(T) -> U`,闭包接收**值** `T`(move),不是 `&T`。典型误标:`try_get_header_back(...).map_or(true, |referer_header: &String| ...)` 编译器报错;正确:`|referer_header: String|`(或对应类型别名如 `::hyperlane_core::RequestHeadersValueItem`)。反例对照:`HashMap::get(K)` 返回 `Option<&V>`,`.map(|value: &V| ...)` 接 `&V`(因为 Ok 值本身是 `&V`)。判断口诀:`Option<&T>::map_or` → 接 `&T`;`Option<T>::map_or` → 接 `T`(moved)。
   - **Pitfall(`Vec<T>.iter().map()` 闭包接 `&T`, 实测)**: `.iter()` 产生 `&T`,所以 `Vec<syn::Expr>.iter().map(|variable: &syn::Expr| { ... })` 正确;若写成 `|variable: syn::Expr|` 或 `|variable|`(隐式)会触发 E0631。同理 tuple destructure:`Vec<(T1, T2)>.iter().map(|(a, b): &(T1, T2)| { ... })`,不是 `|(a, b): (T1, T2)|`(后者会被认为是 owned tuple 不是 reference)。macros 子包 `Vec<syn::Expr>` / `Vec<syn::Ident>` 全部走这个 pattern。
   - **Pitfall(verifier 语法槽位与假阳性, 实测)**: 以下四类**无法靠改源码合规**,verifier 必须精确豁免,否则报的是假阳性;反过来,**豁免必须按 span 而非按行**,否则会开出藏违规的洞(见下方反面清单)。
     - **`extern "system"` 的 ABI 名**: 语法关键字槽位,`extern ABI {}` 是 rustc 硬错误 `expected fn, found SYSTEM_ABI`。
     - **`cfg!(target_os = "windows")` 的 predicate 值**: 只能是字面量,`cfg!(.. = SOME_CONST)` 是 `error: expected a literal ... found expression`。
     - **`macro_rules!` 的 `$(...)*` 模式**: `move |$( $arg:ident $(: $ty:ty)? ),*|` 是重复模式不是闭包,加类型标注=改 matcher=破坏宏。
     - **注释里的字符串**: 注释是给人读的说明文本,`/// (e.g. ":hover")` 提到 const.rs 只会改坏文档。**按位置豁免而非整行跳过**:`_comment_start()` 跟踪字符串/字符字面量,`"http://host"` 里的 `//` 不算注释;尾随注释只豁免 `//` 之后的部分,同一行的真代码字符串照报。
     - **反面清单(豁免写成整行跳过时的真实漏洞)**: `^\s*//` 会让 `// TODO: move to const: "~/.ssh/id_ed25519"` 不被报;extern 按行豁免会让 `extern "C" fn f() -> &'static str { "/secrets" }` 一行藏六个违规。**每加一类豁免,必须先写"能藏东西"的对立 fixture 并确认被抓,再确认合规侧归零**。
     - **gitignore 排除的目录不是源码**: `crate-cli/tmp/` 有 25 个 scratch crate,`git check-ignore` 已确认被 `/tmp/` 规则排除,扫它报出的违规任何 commit 都不可能包含。`_drop_git_ignored()` 一次批量 `check-ignore --stdin` 过滤,三个脚本各自实现时保持一致。
     - **位运算 `|` 链不是闭包**: `((a as usize) << 16) | ((b as usize) << 8)` 曾被当成闭包参数;`|` delimiter 在捕获组**外**,所以要读 span 周边源码判断,不能只看 params 内容。
     - **宏内收集器的类型不要用 `_` 占位**: `let mut map: HashMap<_, _> = HashMap::new()` 虽然能编译,但类型仍要 reader 二次推断,而且在宏里留占位符掩盖了真实类型。**正确写法是删掉 `let`**,用 `From<[(K, V); N]>` 一次构造:`HashMap::from([$(($key, $val)),*])` / `HashSet::from([$($elem),*])` / `LinkedList::from([$($elem),*])` / `BTreeMap::from([...])` / `BTreeSet::from([...])` —— 五个都实测编译通过,无 `let`、无标注、无 `_`,调用方一行不改。语义与原先 `insert` 循环一致(重复键后者胜)。**判据:看到 `let mut x: C<_, _> = C::new()` 就是可以删的信号**,不是豁免理由。
   - **Pitfall(verifier 正则误报 8 个 closure 命中, 实测)**: `verify_closure_type_annotations.py` 用正则在单行内查找 `|...|`,会把以下场景误报为缺失类型标注:(a) 字符串字面量内容含 `|`(eg. `log::info!("...|abc|...")` 在 cli/src/help/fn.rs:9);(b) 位运算 `(a & b) | (c & d)` 在 type/src/websocket_frame/impl.rs:345;(c) `||` 短路逻辑操作在位运算表达式里(`((buf[1] as u32) << 8) | (buf[2] as u32)` 在 request/src/utils/encode/fn.rs:19)。**这些 false-positive 不能在源代码消除**——reg 区分 closure 和非 closure 需要 AST,不靠 regex。验证:`cargo check` 编译通过 + 用 AST-based tool(如 syn-based tool)对剩余 8 命中二次确认即可。不需要添加类型注解来"骗"verifier。
   - **Pitfall**(加强): `let x = Vec::new();` 是合法 Rust 代码但项目禁止,因为 reader 必须跳到 `Vec::new()` 返回类型才能推断 `x` 类型。正确写法是 `let x: Vec<u32> = Vec::new();`——直接给类型,reader 不需要二次推理。clippy 没有 `let_underscore_must_use` 之类的规则覆盖这个,所以靠项目级 audit。
7. **泛型约束必须用 `where`**,不允许 `fn f<T: Bound>()` 直接写(参见 09.2)。
   - **Pitfall(fn 体禁止空行)**: 项目约定(§9.1 第10项)函数体内不允许出现空行(代码之间紧贴)。section break 通过注释(`// Phase 1: ...`)而非空行表达,每个独立语句紧贴上一行。例外:`#[cfg(test)] mod tests { ... }` 块内 `#[test] fn xxx` 之间的 1 行空行作为 test 分隔保留(无注释、test 紧邻时方便阅读)。**euv fmt / cargo fmt 不会自动删除 fn 内空行**,这是 manual review 项。验证:`awk '/^    fn <test_name>/{f=1} f && /^    }$/{f=0; print "---"; next} f' <file>` 看每个 fn 内是否真无空行;或写新 fn 后 `cargo fmt --check` 看是否 diff。
8. **struct / enum 优先用 lombok-macros 派生** `Data` + `New` + `CustomDebug`,禁止手写 getter(参见 17)。**`#[derive(Data)]` 已经生成全部 accessor,所以裸 `#[get]` / `#[get_mut]` / `#[set]` 属性一律禁止**(user 钦定,user 原话:"新增校验 `#[get]`,`#[get_mut]` 和 `#[set]` 不应该存在,默认都是生成的")—— 这三个属性无参数,只是把 derive 的默认行为又说一遍,直接删掉属性行即可。**与 §17.14 派生宏默认 pub 规则是同一规则的两级**:`#[get(pub)]`(check 23 抓)删掉 `pub` 后剩的就是 `#[get]`,由 check 24 抓。**携带真实信息的属性不受影响,必须保留**:`#[get(pub(crate))]` / `#[get_mut(pub(crate))]` / `#[set(pub(crate))]`(收窄可见性)/ `#[get(type(copy))]`(改返回类型)/ `#[get(skip)]` / `#[set(skip)]`(把字段排除出生成)/ `#[set(Into)]` / `#[set(clone)]`。验证脚本:`scripts/verify_no_redundant_accessor_attr.py`(check 24,已注册进 `staged_file_gate.py` hook),文件内无 accessor 生成型 derive 时整文件跳过。**Lombok `#[derive(Getter, Setter)]` / `#[derive(Data)]` 静默失效时**(`grep -nE '^    pub fn (set|get)_' <struct.rs>` 0 命中),手写 accessor 三件套**(get_<field> / get_<field>_ref / get_<field>_mut / set_<field>),命名与 Lombok 风格对齐,详见 [17.11](references/17-lombok-derives.md);`self.field` 直读仅手写 accessor body(get_*/set_*/try_get_*) / Debug / Display impl 内部 / `#[cfg(test)]` 块 3 处合法,其余生产代码(impl 业务方法 / builder / 其他 trait impl / default / drop)**一律禁止,必须用 Data 宏 get/set**(user 钦定,user 原话:"禁止通过self直接操作字段,使用Data宏的get和set"),详见 [17.12](references/17-lombok-derives.md) + [17.13](references/17-lombok-derives.md)。验证脚本:`scripts/verify_no_self_field_access.py`(brace 跟踪 fn/trait-impl/cfg(test) 豁免区,方法调用 `self.m()` 不报),被 `audit_rust_standards.py` check 38 调用。
   - **Pitfall(派生宏默认 pub 会放大暴露面)**(user 钦定,user 原话:"注意api可见性,默认get和set都是pub的,对于不应该暴露的你应该使用pub crate或者pub super限制"):lombok `#[derive(Data)]` 生成的 accessor **默认全 `pub`**。如果字段本身是 `pub(crate)` / `pub(super)` / private,**必须在字段上挂可见性 attribute** `#[get(pub(crate))]` / `#[get_mut(pub(crate))]` / `#[set(pub(crate))]`,使生成面 == 字段暴露面。属性可组合:`#[get(pub(crate), type(copy))]`(可见性 + 类型转换同 attr,逗号分隔)。**已发布的 pub API 不能回收**(semver),原 `pub fn get_x()` 换成宏后仍 pub;只有"新增 accessor"或"原字段非 pub"才收紧。判断准则:`integration tests`(tests/ 目录)是**外部消费者**,只能调 pub accessor —— 收紧后测试若 E0624(`method is private`),说明该 accessor 原为 pub API,应恢复 pub。未使用的 pub(crate) accessor 会连锁触发 `field is never read` —— 该字段若无任何读者,要么 accessor 提为 pub(内省 API),要么字段本来就不该存。完整规则 + 真仓命中表(hyperlane 6 处 / euv 1 处 / ctares 6 处均命中;ctares re-measured : 0)见 [17.14](references/17-lombok-derives.md)。
   - **Rule(三个 accessor 宏不许拼在一起, user 钦定)**:同时需要 Setter / Getter / GetterMut 时**只写 `Data`** —— 它不是「另一种写法」,它**就是**三合一(lombok 同一个生成器 `inner_lombok_data`,`Data` 传 `(true, true, true)`,三个宏各传一个 true)。字段上的 `#[get(pub(crate))]` / `#[get_mut(skip)]` / `#[set(type(Into))]` 一字不改照常生效。**只写两个不算违规**(`Getter + Setter` / `GetterMut + Setter` 没有合并宏)。验证脚本:`scripts/verify_no_redundant_accessor_derive.py`(check 53,**audit + `staged_file_gate.py` 双注册**)。详见 [17.16](references/17-lombok-derives.md)。
   - **Rule(基础类型 getter 必须显式 `type(copy)`, user 钦定)**:`bool` / 整型 / 浮点 / `char` / `&'static str` 等 **Copy 基础类型字段**的 getter **必须**写 `#[get(type(copy))]`。不写时 lombok 生成 `&bool` / `&&'static str`,每个调用点都要 `*` 解引用。写 `#[get(type(copy))]` 后生成 `fn get_flag(&self) -> bool`。非基础类型(`String` / `Vec` / 自定义 struct)**不写**,保持 `&T` 零成本借用。⚠️ **版本差异:lombok-macros 2.0/2.1 忽略 `copy` 恒返回 `&T`,10.2.4 起 `copy` 生效** —— 锁 2.x 的仓库本规则不适用,须以该版本编译为准。详见 [17.8.1](references/17-lombok-derives.md)。
   - **Rule(不需要的 API 用 skip 显式标记, user 钦定)**:敏感字段 / 只写字段 / 不该暴露的缓存,用 `#[get(skip)]` / `#[set(skip)]` / `#[get_mut(skip)]` 让 API **不存在**,而不是生成一个没人该调的 `pub fn get_secret()`。**裸 `#[skip]` 不存在** —— 编译报 `error: cannot find attribute 'skip' in this scope`,skip 必须挂在具体 accessor 属性上。**三个坑(实编译)**:① `#[get(skip)]` **不影响 `new`**,要排除必须另写 `#[new(skip)]`;② `#[debug(skip)]` 需要 `CustomDebug` derive,只有 `Data` 时报 `cannot find attribute 'debug'`;③ `type(copy)` 只作用于 `get`,`get_mut` 恒为 `&mut T`。完整规则见 [17.14.0](references/17-lombok-derives.md)。

9. **不引入新第三方依赖**优先于 `Cargo.toml` 整洁度(参见 13.1)。
10. **proc-macro crate 必须** `[lib] proc-macro = true;`,且 `#[proc_macro_attribute]` 全在 `lib.rs` 中实现(参见 16.1)。
11. **测试目录** `tests/` 用 `mod xxx;`(子模块名不带 `r#`),开头 `use crate_name::*;`(参见 14.1)。**绝对禁止为测试改 API visibility**(user 原话:"没有暴露的api的单测")——`pub(crate)` item = 没有测试,整块 `#[cfg(test)] mod tests` 删除,**不保留 inline**(user 原话:"src里所有单测删除...如果不是pub那就忽略")。`pub` item 的测试 = 移到 `<crate>/tests/<feature>/fn.rs`,不能改 visibility 让 tests/ 看得到(详见 14.4)。**测试文件禁止任何注释**(user 原话:"单测不需要任何注释")——文件头 `//!` / 每 fn `///` / fn 体内 inline `//` 一律删除,测试 fn 名字即文档(详见 14.5)。
   - **Pitfall**:`use super::*;` 与 `use crate::xxx;` 的 `super::*` / `crate::xxx` 子文件访问必须来自父模块的 `pub use` glob(sub-file 第一行 `use super::*;` 继承整个 glob),因此**禁止**子文件内部**显式 `use crate::xxx;` 或函数体内 `use std::xxx;`**,所有依赖都已在 `lib.rs` 的 `pub use std::{...}` / `pub use other_crate::xxx;` 中 re-export。**重复 import 触发 clippy `unused_imports` 警告且表明作者未掌握 lib.rs 集中导入契约**。验证:写新依赖前 `grep -E '^pub use ' <crate>/src/lib.rs` 看是否已 re-export;写新 crate-level `use` 前 `grep -rn 'use crate_name::xxx' <crate>/src/` 确认是否真无人用过。
   - **Pitfall(新加, 推翻):把 `pub(crate)` 改成 `pub` 让 tests/ 看得到** = review reject。`pub(crate)` = "全 crate 内可见但不出 crate",integration test 是独立 crate,本来就看不到 → **看不到 = 删掉测试,不是改 visibility,不是加 inline `#[cfg(test)] mod tests`**。user 明确"src里所有单测删除...如果不是pub那就忽略",所以 `pub(crate)` item 没有任何单元测试。算法正确性只能通过 `pub` API 的 end-to-end 测试间接覆盖。euv 实测:core/src/renderer/render/fn.rs 922 行 inline tests + engine 三个 inline tests 都已删除/迁移,迁移过程中调用 `pub(crate)` getter/const 的 3 个测试也直接删除。
   - **Pitfall(§14.5):单测禁止任何注释**。文件头 `//!` / per-fn `///` / fn 体内 inline `//` 一律删除。**Test fn name 就是文档**,assertion message 表达预期行为。euv 实测:physics/lighting/raytracing 三个新 tests/ 文件删掉 67 行注释。audit rule 16 (`comments in test files (R14.5)`) 用 grep `^\s*//[^/]` 检测。**注意**: regex `[^/]` 表示 `//` 后下一字符不是 `/`,所以 `///` `//!` 不会命中——它们由 §14.4 (无文件头 `//!`) 和 §14.1 (无 per-fn doc) 的更早规则覆盖。详细 false-positive 列表见 `references/audit-pitfalls.md §37`。
   - **Pitfall(user 迭代模式):`tests/` 规则会被继续收紧**。未来若 user 再提一轮(例如"测试 fn 不要用 snake_case" / "测试不需要 #[test]"),不要直接 patch 本轮规则,先想清楚是覆盖、推翻还是新增。**默认覆盖**:把上一轮规则的范围严格收紧,前面规则继续生效。**推翻**:把上一轮规则整体作废,新增替代。
12. **WASM 项目**禁止显示标注任何 `inline` 宏(参见 04.3)。WASM codegen 自行处理 inlining;手动 `#[inline]` / `#[inline(always)]` / `#[inline(never)]` 强制 wasm-opt 跳过这些函数,导致最终 binary 大 10-50% 且无可测速提升。**验证脚本**:`scripts/verify_no_wasm_inline.py` 扫描所有 `Cargo.toml` 找到 `crate-type = ["cdylib", ...]` 的 crate,审计其 src/ 树;纯 rlib crate 不受影响,无 cdylib crate 时脚本直接 exit 0 报"rule not applicable"。被 `audit_rust_standards.py` check 32 调用,exit 1 即违规。euv 的 WASM 入口(`automation` / `docs` / `example` cdylib)是典型审查对象;`hyperlane` 与 `ctares` 工作区现在没有 cdylib crate,规则对它们直接 exit 0 报"rule not applicable"。
13. **每次代码改动之后立即跑 `crate fmt`**(新规则)。**不**等到 commit 阶段 — 写完一个 fn / 一段 impl 之后立刻跑一次 `crate fmt`,让 formatter 在 review 窗口期把改动就地就吸收掉。命令 = crate-cli 的 `fmt` 子命令(`~/.cargo/bin/crate`,原生日志仅 INFO 级别,可忽略)。**首次使用前**执行 `cargo install crate-cli`(bin 名 `crate`,会装到 `~/.cargo/bin/crate`)。
    ```bash
    # 一次性安装(若 ~/.cargo/bin/crate 不存在)
    cargo install crate-cli

    # 每次代码改动之后立即跑
    crate fmt                       # in-place: covers the whole workspace (see scope note below)
    crate fmt                       # 二次幂等检查
    git status --short              # 期待空 = 幂等
    crate fmt --check && echo OK    # CI 用,只检查不写
    ```
    - **Pitfall(bin name 是 `crate`,**不是 `cc`**, rename)**: `cargo install crate-cli` 装出的是 `~/.cargo/bin/crate`,不是 `~/.cargo/bin/cc`。其他 skill / memory / 旧 PR 描述里仍可能写 `cc fmt` —— 看到 `cc fmt` 直接在心里换成 `crate fmt`,不要去 `cargo install cc`。验证:`test -x ~/.cargo/bin/crate && ~/.cargo/bin/crate --version`。**注意**:`~/.cargo/bin/cc` 不存在 ≠ crate-cli 没装,**只** `~/.cargo/bin/crate` 存在 = 装好了。
    - **触发时机**(user 原话:"代码每次改动之后都需要执行crate fmt"):不是 commit 前一次,而是**每写出一段代码就立刻 fmt**。实测一种灾难场景:写 5 个 fn 攒起来再 fmt,formatter 跨 fn 调整 import group / `use` sort / wrapping → diff 把刚写的逻辑淹没在无关的 fmt 改动里,reviewer 难找真正语义改动。所以即时格式化 = 把 fmt diff 折叠到每次改动自己的窗口,review 干净。
    - **Scope (re-verified against crate-cli 10.4.0 source + live runs)**: `crate fmt` = **plain `cargo fmt` (no `--all`) + two extra passes**. The scope is **the package in the current working directory**, not the whole workspace — `crate fmt` simply spawns `cargo fmt` (`crate-cli/src/fmt/fn.rs` `execute_fmt`: `Command::new(CARGO).arg(CARGO_FMT)`; `--all` is never passed). **Run it from the workspace root**: there, cargo's workspace resolution reaches every member (measured on ctares: `udp/` and `stripe-pay-core/` were both formatted). **Run it from a member subdirectory and it only touches that member** (measured on ctares: `cd udp/ && crate fmt` left `stripe-pay-core/` untouched). Do not rely on a sub-crate cwd to format the workspace.
    - **Extra pass 1 — derive sorting (plain `cargo fmt` does NOT do this)**: before `cargo fmt`, crate-cli runs `format_derive_attributes`, which sorts the trait names inside every `#[derive(...)]` by **lowercase alphabetical order** (`sort_derive_in_line`, `sort_by_key(|a| a.to_lowercase())`). Measured: `#[derive(Setter, Getter, Clone)]` becomes `#[derive(Clone, Getter, Setter)]`, while plain `cargo fmt` leaves it alone. **Only `src/` trees are scanned** (`find_rust_files` collects the workspace root `src/` plus each member's `src/`); **`tests/` directories are not touched** (measured: `#[derive(Debug, Clone)]` in `udp/tests/mod.rs` still read `Debug, Clone` afterwards).
    - **Extra pass 2 — `cargo clippy --fix`**: runs **after** `cargo fmt` (`execute_clippy_fix`: `cargo clippy --fix --workspace --all-targets --allow-dirty`), **not** before. The order matters: clippy sees the **already-formatted** code, so it fixes the post-format shape. It also means `crate fmt` exits **1** when clippy fails (measured: introducing a `MissingType` made `crate fmt` exit 1 with `cargo clippy --fix failed`) — so "`crate fmt` failed" can mean a compile error, not a formatting problem.
    - **校验(`crate fmt --check`)** `exit 0` = everything is already rustfmt-clean, `exit 1` = some file needs `crate fmt`. CI 集成:`--check` 失败 → 拒绝 merge。**It does not check derive ordering** — the check branch only spawns `cargo fmt --check` (`if !args.check` gates both `format_derive_attributes` and `execute_clippy_fix`), so an unsorted `#[derive(...)]` passes `--check` with exit 0 (measured). "`crate fmt --check` exit 0" does **not** mean the derive order is compliant; run `crate fmt` and read the diff for that.
    - **与已有项目级 fmt 命令的兼容**:
      - **euv 项目**: `crate fmt` 与 `cargo fmt --all` 等价,**`euv fmt` 是 euv 框架插件的额外 fmt pass**,两者都可跑(项目自己决定要不要加 euv-specific formatting)。二轮幂等 `crate fmt && crate fmt` 必须 0 字节 diff。
      - **hyperlane 项目**: `crate fmt` 等价 `cargo fmt --all`。项目级 `hyperlane fmt` 同上可附加。
      - **euv 项目特殊例外(`euv fmt` ≠ `cargo fmt`,CI `Format check` job 跑 `cargo fmt --check` 而不是 `euv fmt --check`)**:两者在长行 wrap 上行为不一致——`euv fmt` 不强制 100col 硬换行,`cargo fmt` 强制。**euv 仓 commit 前必跑两者**:`euv fmt && crate fmt`。二次幂等检查 `euv fmt && crate fmt && crate fmt`。
      - **hyperlane 仓同样注意**:CI 可能跑 `cargo fmt --check` 而不是 `hyperlane fmt --check`(以 `.github/workflows/rust.yml` 实际 job 为准,开 PR 前 `gh run view <run-id> --log` 验证)。
    - **Pitfall(rebase conflict 解决后 `cargo fmt --check` 仍 fail,euv 仓 →#219 实测)**: git rebase 处理 `<<<<<<<` 冲突块时,即使删掉中间内容后 `cargo check` 退出 0,`cargo fmt --check` 仍可能因「孤儿重复注释 / 行缩进错位」挂——`cargo check` 不读注释,`cargo fmt` 读。**预防**:rebase amend 之前先 `crate fmt --check`,exit 非零先 `crate fmt` 修一遍再 amend。
    - **Pitfall(rustfmt local vs CI 版本漂移)**: 本地 rustfmt 1.97.x 与 CI 跑的 1.98.x 对 use group 内符号排序不同——`js_sys::{decode_uri_component, eval, Promise}` 在 1.97 保留 input order,在 1.98 改成 alphabetical `js_sys::{Promise, decode_uri_component, eval}`;`use {a::B, a::A}` 同样会被重排。**症状**:本地 `crate fmt --check` 显示 0 diff,推到 PR 后 CI `Format check` job 报错并提出不同的 reorder diff。**预防**:开 PR 前手动升 rustfmt 跑一次 (`rustup install stable && rustup run stable crate fmt && git diff` 看是否新增改动);或写 `rust-toolchain.toml` pin `channel = "stable-2026-XX-XX"`(rustup 默认 stable 滚动,跟着 rust 升级)。本地接受 1.97 output 但 CI 用 1.98 验证 → 升 1.98 重新 fmt commit amend,不要 force-push 后再 amend。验证:`rustup run stable rustfmt --version` 在 CI runner 上应是固定版本,本地 `rustfmt --version` 可能差几个 patch。
    - **Pitfall(`crate fmt` 把 PR 范围外的文件改了 — drift 形态 B)**: 本地 rustfmt 在某些 rewrite(eg. `if let X && Y` Rust 2024 let-chain,derive macro 字母序 reorder,新版 use group 排序)上比 CI rustfmt 激进,跑一次 `crate fmt` 之后 `git status --short` 会出现 PR 范围**外**的文件被改。**症状**:fmt 自己 idempotent(`crate fmt && crate fmt` 0 diff)且 `crate fmt --check` exit 0,但 PR diff 被注入与本次任务无关的改动,reviewer 找不到真实语义改动,CI 反而会因 Rust 2024 let-chain 在旧 rustc 上不识别而红(同根因,反向症状)。**预防**:`crate fmt` 跑完后必须 `git diff --stat` 看清**每一行变更**都对应一个本次任务范围;范围外的文件 `git checkout -- <file>` 复原,不要把这些 noise 一起 commit。**反向防御**:如果 PR 范围外有文件**必须**留 fmt diff(例如即将 rebase 合并的派生分支),单独一个 `chore: fmt` commit 把所有 noise 打包,不要混进功能 PR。验证:每次 `crate fmt` 后必跑 `git diff --stat`(单文件单行改 = 安全;多文件出现 = 大概率有 drift 注入)。
    - **Pitfall(`~/.cargo/bin/<name>` 影子化 rustc/cargo PATH-spawn 的工具,bare-name 的 link 步骤静默撞上)**: rustc 在 macOS 上链接二进制时对 `cc` / `c++` / `make` 做的是 **PATH lookup of bare tool name**,不传绝对路径。如果 `~/.cargo/bin` 在 PATH 上先于 `/usr/bin`(默认就是这样),任何丢在 `~/.cargo/bin/` 下、与系统工具或 rust 工具链同名的可执行文件都会在 link 阶段静默覆盖真工具。**症状一致**:每个 build script 目录里只有 `build_script_build-<hash>.d`(rustc 自己写的 dep-info)没有 `.exe`,cargo 报 `could not execute process .../build-script-build: No such file or directory`,整个 workspace 同时 build 失败。`cargo build` 自身的 codegen 走的是绝对路径所以 procedural-macro 等中间产物没问题,但所有 `build.rs` 都会卡。常见触发:(a) bin rename 后旧二进制残留(`crate → ?`、`cargo → cargo-real` etc.),没删旧文件;(b) 手装工具脚本抢名(`make.sh` 装成 `make`、`tool.sh` 装成 `cargo`);(c) `symlink` of system tool 到 `~/.cargo/bin` 期望"覆盖",但实际上覆盖的不是 cargo 自己是 rustc 的 spawn。**诊断 + 修复 + 验证**见 [references/cargo-tool-shadow.md](references/cargo-tool-shadow.md);**自动检测脚本** `scripts/check_cargo_bin_shadow.sh` 可在 pre-commit 跑。
    - **Pitfall(`crate sync` 在 CI 里跑 ≠ CI bump 版本)**: `crate sync` 只把 `[workspace.dependencies]` 里各 path-dep 的 `version = "..."` requirement 改写成与 root 版本一致,**它不选版本**;选版本永远是人的 `crate bump`。`ctares` 的 `publish` job 就是这么分工的(见 [ctares-workspace.md](references/ctares-workspace.md)),所以 `verify_ci_no_bump.py` 对它判定为 clean —— 新 clone 里 root 版本与 path-dep 版本看起来不一致是正常的,CI 在下次 publish 时对齐。
    - **Pitfall(`Cargo.lock` 不入库项目跑 `crate fmt` 会触发 lockfile 更新提示)**: ctares 等 `[workspace]` 配置不 commit `.lock` 的项目,跑 `crate fmt` 本身不产生 lockfile diff,但 `--all` 编译会重写未入库 lock,谨慎。如果 fmt 后 git status 出现 `Cargo.lock` 变更而 workspace lock 本应入库,**stash 那个 diff** 别 commit。
    - **Pitfall(用户偏好:不在 `.worktrees/` 子目录工作,在项目根目录直接修改)**(钦定):User 在修复 audit 类多 commit 任务时明确要求**删除 `.worktrees/audit-fix` 之类的 worktree 子目录,在项目根目录直接编辑并 commit 到 `master`**。理由:worktree 子目录对小修小补增加不必要的管理负担,且 `git worktree prune` 之后 uncommitted 改动会丢失。**默认行为**:rust-standards 类多 commit 任务应该直接在项目根目录 `~/code/<project>` 跑 `git checkout master` → 改 → `git commit`,不要 `git worktree add` 开子分支。除非任务明确说"建独立 PR 分支"或者 worktree 是为了同时跑两个分支避免互相影响。
14. **禁止使用 `#[allow(...)]` / `#[allow(...)]` 类宏遮蔽 lint**(参见 14)。从根源修复 warn,不通过属性宏遮蔽。**验证脚本**:`scripts/verify_no_allow_lints.py` 扫描整个 src/ 树(跳过 `tests/` 与 `#[cfg(test)] mod tests` 内部,这些是 test-helper 例外),捕 `#[allow(...)]` / `#[expect(...)]` 任何变体。被 `audit_rust_standards.py` check 30 调用,exit 1 即违规。**配合 check 2**:check 2 仅扫 git diff(用于 PR review 期间防新增),check 30 全树扫描(防止历史 PR 已经引入的 `#[allow]` 累积到当前 baseline)。两者并存:git-diff 给 PR 加 gate,tree-wide 给 baseline 把关。ctares 实测:check 30 报 4 真违规 (baseline; re-measured : 0);euv 实测:check 30 报 1 真违规。(user 原话:"从根源修复warn,禁止使用allow宏")。clippy / rustc 任何 warning(`needless_range_loop` / `unused_imports` / `dead_code` / `clippy::all` 等)**必须从根源修复**,**禁止用 `#[allow]`、`#[allow(unused)]`、`#[allow(clippy::xxx)]` 跳过**。
   - 例:`for j in i+1..i+end_len { out.push(bytes[j]); }` 触发 `clippy::needless_range_loop` → 改成 `for &b in &bytes[i+1..i+end_len] { out.push(b); }`,**不是** `#[allow(clippy::needless_range_loop)]`。
   - 例:`static_mut_refs` 安全情况下,改用 `&mut *(*std::ptr::addr_of_mut!(STATIC)).get_0().get()` 表达式包装,**不是** `#[allow(static_mut_refs)]`。
   - **例外**(2 个真实工作流场景):(a) 第三方宏展开产生的 dead_code,无法在源层消除(极罕见);(b) `#[cfg(test)] mod tests` 内测试专用 helper 函数,production build 看不到 — 这两类先用 clippy `#[expect(...)]` 配合 issue 编号注释,**默认仍禁止**。
15. **`fn.rs` / `impl.rs` / `mod.rs` 文件体内禁止硬编码 byte / char / 多字符 string literal**(§R1.3c literal purity, euv 实测,** user 加强到所有字符串**)。任何 `b"<script"` / `b'<'` / `b'>'` / `"<!--"` / `"-a1b2c3"` 这类 magic byte / string literal 必须移到同目录的 `const.rs`(或更上游的 module-level const),通过 `pub(crate) const HTML_LT: u8 = b'<';` + `use super::*;` 引用(可见性按 §18:默认 `pub(crate)`,有外部消费者才 `pub`)。**user 加强范围**:不仅 magic byte,**所有 ≥ 4 个非平凡字符的字符串字面量**都必须到 const.rs(e.g. `let path: &str = "/usr/local/bin"` 在 fn.rs 违规,要先在 const.rs 加 `pub(crate) const BIN_PATH: &str = "/usr/local/bin";` 再 `let path: &str = BIN_PATH;`)。**验证脚本**:
   - **subset (fn.rs-only)**: `audit_rust_standards.py` check 18,历史 script 覆盖 byte/char/multi-char 字面量
   - **comprehensive (all files except const.rs/tests/)**: `scripts/verify_hardcoded_strings.py`,被 `audit_rust_standards.py` check 35 调用
   - **exemptions**: `const.rs` 本身(canonical home)、`tests/`(R14.7 self-contained)、属性行 `#[doc = "..."]` / `#[serde(rename = "...")]`(wire-format names MUST stay inline)、format 宏的格式串 `println!("...")`(user-facing 必须就地)
   - **触发**:写 HTML / WASM / 协议解析 / 文本 tokenizer / 任何"按字节比较"的逻辑时,几乎必然出现 magic byte 序列;**直接 hardcode 进 fn body = review reject**。
   - **const 命名规范**:常量名应能描述 byte 含义(`HTML_LT` / `HTML_COMMENT_OPEN_BYTES` / `TOKEN_OPEN_PREFIX_BYTES`),**不是** `BYTE_60` 这种 octal-ish 数字命名。
   - **长度从 const 拿,不写 magic number**:`bytes[i..i + HTML_COMMENT_OPEN_BYTES.len()]` 优于 `bytes[i..i + 4]`。
   - **audit check 18**: `fn.rs hardcoded byte/string literals (R1.3c literal purity)` — 检测 PR diff 中 fn.rs / impl.rs 内 `b"..."` / `b'.'` / 非 trivial 长度 `&str` literal,排除 doc comment / `#[cfg(test)]` / `let` binding / 已知转义 (`b'\n'` `b'\t'` `b' '` `b'\0'`)。
   - **const.rs 内排序**(沿用现有 `const` 按 `(name_len, name_lex)` 排序):多个 byte literal const 加进 const.rs 时按 const 名长度优先,长度相同按字母序,与 §1.5 const.rs 内排序规则一致。**可见性分组优先于名字排序**( §18):`pub` 项整组在前,`pub(crate)` / `pub(super)` / private 项整组在后,名字排序只在组内适用 —— 详见第 18 条。
16. **`tests/<sub>/fn.rs` 顶部只允许 `use super::*;` 一条 use**(§14.7, user 原话:"优化 rust-standards skill 要求只要是 rust 代码一定要严格遵守,如果不遵守代码我会重置")。任何 `use std::xxx;` / `use wasm_bindgen_test::wasm_bindgen_test;` / `use crate::xxx;` / `use web_sys::xxx;` 这类 namespace 引入**必须**放到父模块 `tests/<sub>/mod.rs` 顶部,以 `pub use std::xxx;` / `pub use wasm_bindgen_test::wasm_bindgen_test;` 等 `pub use` 形式集中暴露,然后 `fn.rs` 通过 `use super::*;` 拿到 glob。理由:`fn.rs` 已经走 `use super::*;` 拿到父模块的所有 `pub use` re-export,**再写一条多余的 use = 与 §6 集中导入契约冲突,且必然触发 clippy `unused_imports` 警告**(父模块已 re-export,本地 `use` 是冗余的)。
   - **audit check 19**: `tests/<sub>/fn.rs non-super use (R14.7)` —— 找所有 `tests/<sub>/fn.rs`(跳过 `tests/<file>.rs` loose root 文件,跳过 `tests/mod.rs`),逐行 grep `^use `,只要存在**非** `use super::*;` 的行就 FAIL。fix 路径:**先**调整 `tests/<sub>/mod.rs`,加对应 `pub use xxx;` 然后从 `tests/<sub>/fn.rs` 顶部删掉那条 `use`;或直接跑下面的 `strictify_tests_layout.py` auto-fixer。
   - **auto-fixer**:`python3 ~/.agents/skills/rust-standards/scripts/strictify_tests_layout.py <repo-root>` 会:
     1. `tests/<sub>/mod.rs` → 顶部保留所有 `pub use xxx;` re-export,末尾固定为 `mod r#fn;` + `use super::*;`(没 `mod r#fn;` 自动补)
     2. `tests/<sub>/fn.rs` → 删注释,删掉**任何**非 `use super::*;` 的 use,只保留首个 `use super::*;`
     3. `tests/<file>.rs`(loose root)→ 删 `use super::*;` + 删注释(E0433:`super` 在 crate root 不存在)
     4. 幂等:二次运行所有计数 = 0
   - **Pre-commit 必跑 + 不能 skip**:这是 user 钦定的硬约束(`会重置`),跑 audit 必须 R14.7 通过;auto-fixer 是合规手段不是绕过手段——仅用它把代码改对,不改语义。
   - **Pitfall(实测,从 orphan script 接入这条 check):新加一个独立 verification script 到 audit 流水线前,必须先用一个合规 fixture + 一个违规 fixture 双向验证脚本行为**。`verify_test_imports_centralized.sh` 第一次接入时,双引号 shell heredoc 里的正则 `^use super::\*;` 因 `\!` 和 `\*` 的混淆,grep 反而把 `use super::*;` 自身当成违规,导致**每一个合规文件都被 FAIL**——比"完全不检查"更糟(给用户一种'有检查在跑'的安全感,但实际产出全误报)。**对应规则**:写完 verification script 第一件事,跑 `bash <script> <fixtures/compliant_dir>` 期望 exit 0 + OK 行,再跑 `bash <script> <fixtures/violating_dir>` 期望 exit 1 + violation 行+明确文件路径;两个 fixture 都通过才把这个脚本接到 audit 上。**audit 自身的子检查也走 'subprocess 把 stdout 当 output / stderr 当 diagnostic' 的契约**:wrapper shell 模板想要让 audit 把某条 check 当 pass 看待,必须让它的 stdout 为空(或者被 `grep -v` 过滤掉 OK 行 + 靠 `${PIPESTATUS[0]}` 传递 exit code),不要简单地"script 跑完 exit 0 = pass"——verify 之类的脚本即使在成功路径上也会打印 `OK: N file(s) ...`,audit 默认把任何非空 stdout 视为 FAIL。**audit 调用一个 verification script 时,它的绝对路径必须在 Python 层面通过 `os.path.dirname(__file__)` 拿到,然后用模板变量(本仓用 `{{audit_script_dir}}`) 注入 shell 模板**——别在 shell 子进程里写 `$(dirname "$0")` 找脚本位置,因为 audit 是 `subprocess.run(['bash', '-c', cmd])`,shell 的 `$0` 是 `bash` 不是 audit 自己。


17. **代码文件不能与目录同级(只豁免 4 个入口文件)**(§1.3d, 钦定 → ** 收紧**,user 原话:"除了 mod.rs lib.rs main.rs build.rs 之外的 rust 代码文件,同级如果有目录,你一个将此文件移动到合理的目录,如果没有应该根据功能做新增目录")—— 一个目录只要拥有**子目录**,就不能再放任何 `.rs` 文件,**唯一的豁免是 4 个入口文件**(`lib.rs` / `main.rs` / `build.rs` / `mod.rs`),因为它们的职责就是统领子模块。**关键字文件(`const.rs` / `static.rs` / `fn.rs` / `enum.rs` / `struct.rs` / `trait.rs` / `impl.rs` / `type.rs` / `macro.rs`)不再豁免,一律必须搬走。**

    **豁免名单必须精确到入口文件**:名单多写一个关键字文件,规则就会对真实形态读作恒定 0(同 audit-pitfalls §89 的失效模式)—— 名单只能从"这个文件有没有模块归属"推到底。

    **标准修法 = 搬进语义化子目录,文件名保持关键字名。** 正确:`renderer/webgpu/struct.rs`、`vdom/node/impl.rs`。**禁止 X/X.rs 形态**(`renderer/const/const.rs` + `mod r#const;`)——它与所在目录同名,触发 clippy `module_inception`(实测 euv +2 / ctares +5,两仓 master 均 0 warning 基线)。**目录名必须是职责名词**,`const/` `struct/` `impl/` 这类按关键字命名的目录是错的。

    **拆分维度是「概念」不是「文件名」**:新子目录的划分依据是内容职责。euv `engine/src/renderer/` 的实测拆法 = `state/`(两后端共享枚举)+ `descriptor/`(两后端共享描述符)+ `webgpu/` + `webgl/` + `canvas/`。**不能按后端拆**:`FilterMode` / `AddressMode` / `CompareFunction` / `BlendFactor` / `IndexFormat` / `GpuTextureFormat` / `DrawArgs` / `VertexBufferLayout` 被 WebGL 与 WebGPU 共用,按后端拆会让 `webgl/` 依赖兄弟模块 `webgpu/`。

    **lesson(保留自收窄,依然成立)**:新规则的"标准修法"必须先跑 clippy 与 master 基线对比 —— **verifier 报得出违规 ≠ 修法干净**,后者是 git 状态,两者之间没有自动校验。

    验证脚本:`scripts/verify_no_sibling_dirs.py`(check 44),**按违规目录报 1 条**(N 个文件 = 1 条 finding,修复是一次结构性搬迁)。跳过 `SKIP_DIR_NAMES` + 点目录 + git-ignored。fixture `~/.hermes/cache/scratch/s13d-fixtures/{compliant,violating}` 双向自测:compliant 0/exit 0(含 4 个入口文件各配子目录 + 无子目录的叶子目录两种形态),violating 2 dirs/exit 1(renderer 6 个关键字文件 + vdom 2 个)。**实测紧收后 euv 报 4 violations in 4 dirs**(`engine/src/renderer` / `core/src/vdom` / `ui/src/component/router` / `ui/src/style/class`)。**hook 层已注册**:`staged_file_gate.VERIFIERS["verify_no_sibling_dirs"]`,靠 `audit_one(path)` 适配层把目录级判断映射到 staged 文件路径(pitfalls §89:写进 audit 不等于 hook 会拦,必须实测 gate 真的报非零才算数)。残留缺口:orphan 未 staged 而新增子目录 staged 的组合 gate 抓不到,**check 44 全仓审计仍是权威**。

18. **API 可见性最小化 — 非必要禁止 `pub`**(user 钦定,user 原话:「很多 pub 还是可以优化成 pub crate,尤其是常量。注意 pub crate 定义的位置在 pub api 位置之后」)。
    - **default-reduce 判据**:任何 `pub` item(fn / struct / enum / const / static / type / trait / re-export)只有找到**确凿外部消费者**才允许保持 `pub` —— 外部消费者 = 其他 crate 的 src/ 实际 import / 本 crate `tests/` 集成测试调用 / 下游 example / docs 引用。**lib.rs 的 `pub use xxx::*;` glob 本身不算外部需要的证据**,无真实消费者时 re-export 同步收窄为 `pub(crate) use`。
    - **常量允许 `pub`**(user 裁决,取代原「常量绝对禁令」):`pub const` / `pub static` **本身不是违规**,与其它 `pub` item 一并按 default-reduce 判据处理 —— 有确凿外部消费者的常量保持 `pub`,没有的收窄为 `pub(crate)` / private。**不设常量专属的绝对禁令,也不需要仓级豁免配置文件** (原 `rust-standards.toml` 的 `pub_const_exempt` 字段与配套脚本已删除)。`pub const fn` 是函数,按函数的判据处理。
    - **单测条款(user:「所有的单测都不需要 pub」)**:tests/ 树是叶子 crate,**名字在同 tests/ 树其他文件零出现的 pub item 才算摆设**,剥成私有编译不变(`#[test] pub fn`、同文件 helper 是典型)。已脚本化:`scripts/verify_no_pub_in_tests.py`(audit check 50,已注册 gate)+ `scripts/fix_no_pub_in_tests.py`。**tests/ 内 `pub use` / `pub(crate) use` / `pub(super) use` 一律禁止**(user:「所有单测 tests 目录下的禁止出现 pub use」):纯 `use` 绑定沿祖先 glob 链对子孙可见,改纯 `use` 编译不变(三仓 14 处实测 0 error,pitfalls §92 更正)。**唯一承重的 tests/ pub**:`tests/<sub>/const.rs` 等被父 `use r#xxx::*;` glob 的子模块 item(隐私方向自上而下,父看子的私有项不可见)。
    - **机械化流程(默认收窄 + 编译回退)**:按模块批量收窄 → `cargo check -p <own>` + `cargo check -p <consumer>` → 只对编译器证明外部需要的 item(E0603 / E0624 点名)恢复 `pub`,逐模块推进,直到每个剩余 `pub` 都能点名一个外部消费者。**tests/ 报 E0624 = 该 item 是 pub API,立即恢复**(与 §17.14 同一判据,不要删测试迁就收窄)。
    - **分组排序(位置规则)**:同一 `const.rs` / `static.rs` 内,`pub` 项整组在前,`pub(crate)` / `pub(super)` / private 项整组在后(rank 自上而下非递增);组内沿用 `(name_len, name_lex)` 约定。验证脚本 `scripts/verify_pub_group_order.py`(audit check 48,已注册 `staged_file_gate.py`);auto-fixer `scripts/fix_pub_group_order.py`(稳定分区,默认 dry-run,`--write` 落盘 + re-verify,幂等)。pitfalls §90。

## 跨章节冲突时

按以下优先级(高 → 低):**安全 > 错误处理 > 项目既有规范 > 性能 > 命名 > 风格**。任何与此 skill 冲突的其他 skill 指引,以本 skill 为准。

## 完工验证:先对比基线,再谈 PASS/FAIL(euv-engine 重构实测)

`audit_rust_standards.py` 的 `SUMMARY: N/44 PASS` **不是本轮改动的成绩单**。euv 仓 master 干净基线本身只有 **32/44**,剩下 12 项是历史债 + **skill 安装缺 verifier 脚本**(`verify_ci_no_bump.py` / `verify_no_impl_trait_params.py` / `verify_module_imports_centralized.py` / `verify_lib_rs_order.py` 等在 `scripts/` 下不存在,audit 报 "companion verifier is missing" 并计 1 hit)。这些 FAIL 与本轮代码无关,照着改会浪费一整轮。

**正确验收动作 = 对比差集,不是看绝对分数:**

```bash
cd <repo>
python3 ~/.agents/skills/rust-standards/scripts/audit_rust_standards.py <repo> 2>&1 \
  | grep -E "^FAIL: [0-9]" | sed 's/ hits.*//' > /tmp/now.txt
git stash push -u -q          # -u 必带,否则新建目录没进 stash,基线不干净
python3 ~/.agents/skills/rust-standards/scripts/audit_rust_standards.py <repo> 2>&1 \
  | grep -E "^FAIL: [0-9]" | sed 's/ hits.*//' > /tmp/base.txt
git stash pop -q
diff /tmp/base.txt /tmp/now.txt   # 相同 = 零新增违规;有 '<' 无 '>' 的行 = 真新增,必须修
git status --short | wc -l         # 核对已恢复
```

`sed 's/ hits.*//'` 会连命中数一起抹掉,所以**可数的违规(§5.1 let 标注 / §2.1 doc comment / §1.3c 硬编码串)要另跑一次保留数字的 diff** 证明增减。euv 本轮实测:基线 336/789/3182 → 改后 335/770/3173,三项全降 = 真净减,而不是"分数一样所以没动"。

**Pitfall(skills 是 symlink 时 `skill_manage` 会报 "not found in active profile")**:`~/.hermes/skills/<name>` 是指向 `~/.agents/skills/<name>` 的软链时,`skill_manage` 解析不到目标,patch 直接失败。绕过:用 `patch` 工具 / `write_file` 直接改 `~/.agents/skills/<name>/SKILL.md` 真实路径。

## `filter_map` 收集用户配置 = 静默丢弃 = 生产 panic(euv-docs 实测)

`fn parse_x(yaml: &Value) -> Option<X>` + `seq.iter().filter_map(parse_x).collect()`
把「用户配置写错」变成「这条配置不存在」。**凡是 filter_map / collect::<Option> / `.ok()`
收集用户提供的结构体,都必须改 `Result` 并逐条报错** —— Option 无法区分「作者没写」
和「解析失败」,而这两者对作者是完全不同的信息。

真实事故(euv ):`[[locales]]` 条目缺 `dir:` → `parse_locale_config` 返回 None →
`filter_map` 丢弃 → locales 空 → 下游 `resolve_locale_roots` 的守卫 `for` 循环体
**一次都不执行** → codegen 发出 `locales: &[]` → 运行时 `site.locales[0]` 浏览器 panic。

**排查这类 bug 的判定法**:任何一个「静默丢弃」的路径,如果下游有一个 **遍历该集合的守卫/
校验**,那个守卫就是**不可达的死代码** —— 它没报警不代表配置正确,只代表集合是空的。所以

```bash
# 上游 filter_map / .ok() / collect::<Option<_>> 收用户输入
grep -rn "filter_map\|\.ok()\|collect::<Option" --include=build.rs --include=*.rs <crate>/
# 下游消费这个集合的守卫
grep -rn "for .* in &config\.\|is_empty()" <crate>/build.rs
```

**修法**:`Result<X, String>` + `enumerate()` 遍历,把 index 和 `prefix` 之类的人类可定位字段
写进错误消息(`describe_locale_entry(index, entry, &reason)`)。再加一条**空集合硬错误** ——
否则「全被丢弃」和「用户真的写了个空数组」仍然不可区分,而且会让下游所有守卫静默失效。

**验证必须做「撤销法」而不是只看新报错**:cargo 的 `rerun-if-changed` **不覆盖
`docs_dir/../README.md`**(它只 watch `docs_dir` 本身),改完 config 后 `cargo build`
会命中缓存、根本不重跑 build script,你会拿着上一次的 `docs_gen.rs` 得出「修复无效」的
错误结论。改 config 后必须 `touch build.rs` 强制重跑。判定修好了的证据是**两段都有**:
master 代码 + 坏 config → 构建成功并吐出 `locales: &[]`(复现 panic 源);
修复后 + 同一坏 config → 构建失败并打印新消息。

## verify_hardcoded_strings 的两个反直觉豁免(docs/build.rs 实测)

1. **format 宏的第一个字符串参数本身是豁免的。** `panic!` / `assert!` / `format!` / `write!` 直接内联
   的 format string 不会被报。把消息抽成 `const ERR_X: &str = "..."` **反而新增违规**——那个
   const 自己的字面量就是要上报的东西。`assert!(cond, "{}", CONST, args)` 也不行:`assert!` 要求
   format string 是字面量,传常量会编译报 `multiple unused formatting arguments`;`panic!("{}",
   CONST)` 虽能编译,但配套的 `replacen` 拼接是自找麻烦。**正确做法:format string 就地内联在
   `panic!` 里。**
2. **同名 `const.rs` 不是万能解。** 抽取前先确认目标目录不会因此违反 §1.3d:`const.rs` 不是
   entry file,一旦目标目录已有子目录就会违规。euv 的 `docs/` 已有 `docs/ src/ www/ dist/`,
   加 `docs/const.rs` 会让 §1.3d 从 0 变 1。`build.rs` 之所以能免 §1.3d 只因它在
   `ENTRY_FILE_NAMES` 里。

`# Arguments` 写的是**参数类型**不是参数名:`- &Path - ...` 而不是 `- dir - ...`,否则报
`type literal 'dir' does not match any parameter type` + `does not cover all signature types`。

## 校验脚本输出**绝对路径**,`grep '^engine/'` 永远匹配 0 行(euv-engine 实测)

`verify_doc_comment_format.py` / `verify_hardcoded_strings.py` 打印的是
`Path(sys.argv[1]).resolve()` 拼出的**绝对**路径。传 `.` 时输出
`~/code/euv/engine/src/...`(展开后的绝对路径),不是 `engine/src/...`。所以:

```bash
python3 ~/.agents/skills/rust-standards/scripts/verify_doc_comment_format.py . \
  | grep '^engine/'          # ❌ 恒 0 行,看起来像「干净」
  | grep 'engine/src/'       # ✅ grep 路径片段,不锚定行首
```

**「0 行」在这里有两种含义:真的干净,或者 grep 写错了。** 分不清就别下结论 ——
先去掉 grep 跑一次,确认脚本自己输出了 `=== doc-comment format: N violation(s) ===`
汇总行,再解释那个 0。派发子 agent 前尤其要自己过一遍:子 agent 会照抄一个恒返回 0
的验收命令,然后汇报 PASS。

## §2.2 的 `# Arguments` 存在与否是**双向**约束(实测)

Layer 2 只查「有非 self 参数 ⇒ 必须有 `# Arguments`」,但 Layer 4 查反方向:doc 里的类型
必须在签名参数集合内,而 `self`/`&self`/`&mut self`/`mut self` 被**从集合中剥离**。所以
`fn f(self) -> u32`、`fn f(&self) -> u32` 写 `# Arguments` 必违规,哪怕写的是
``- `self` - ...`` 或 ``- `&self` - ...``。修这类自指方法是**删掉整段**,不是改类型。
反之签名是 `&str` 时 doc 必须写 ``- `&str` - ...``,`&` 不能省;`-> &'static str`
的 `# Returns` 同理,漏 `&` 会报 ``'static str ... does not match ... &'static str``。

泛型边界永远不能写进 doc:`fn f(s: S)` 写 `S` 而不是 `S: AsRef<str>`;`-> Tween<T>` 写
`Tween<T>` 而不是 `Tween<T: Interpolable + Copy>`。

## 诊断信号:同一处报出两个**互相矛盾**的类型,是 doc block 粘连(euv 实测)

`_extract_doc_block` 只向上扫**连续**的 `///` 行。相邻两个 fn 之间没有空行时,
后一个 fn 的文档会被并进前一个的 block 并**归给后一个 fn**。症状:一个零参数 fn 被报
``&RenderConfig` does not match any parameter type in the signature `[]``,同时前一个 fn
的返回类型也报「不匹配」——因为 verifier 读到的其实是后一个 fn 的类型。

看到这种「同一处报两个矛盾类型」,问题在**归属**不在笔误。按 Layer 4 逐条改类型会越改
越乱。修法是插空行 / 重新分配文档,让每个 fn 拥有自己的 block。
(euv 真实案例:`renderer/webgpu/impl.rs` 里 `init` 与 `timeout_promise` 的 `///` 粘连。)

## 并行修同一 crate 的多个文件:`cargo fmt` 会跨文件重写(实测)

`cargo fmt -p <crate>` 重写**整个 crate**,包括其他 agent 正在编辑的文件。子 agent
跑一次裸 `cargo fmt` 就可能格式化掉同伴写了一半的 `impl.rs`,产出无法归属的 diff,而且
几乎无法被察觉 —— 格式化的 diff 看起来无害。

多 agent 并行期间的硬约束:只允许 `cargo fmt -p <crate> -- --check`(只读),
改不动就手工对齐格式并报告哪些文件有偏差,**绝不允许**写入式 `cargo fmt`。

同理,并行期间 clippy 会看到同伴的半成品,报出不属于你的错误。正确处理是
「重跑一遍再下结论」,不是「去修那个文件」——那会破坏文件所有权边界。

## 共享工作树上「白名单外」的编译错误,先查归属再动手(euv-engine 实测)

多 session 共用一个 repo 时,`cargo clippy -p <crate>` 会把**别人**半成品的错误报在
你眼前。此时「顺手修好」和「不动」都不对:修了就越界并可能破坏对方正在写的逻辑
(它可能下一秒就要把那段重写);不动则你的验收永远不绿。

判定流程(按顺序,别跳):

1. **`git stash list` / `git log` 认栈。** 先看这个错误所在文件有没有被别的分支
   或 stash 覆盖过 —— 命中说明有人在处理它,不是你的孤儿。
2. **在子 agent 的 transcript 里搜那个路径。** 全 0 命中才说明**你的** agent 没碰过它
   (注意:要搜 `write_file|patch` 之类的**写**动作,搜路径名会命中同伴报出来的
   clippy 错误文本,产生假阳性)。
3. **哈希 + `stat` 连续观察 30~60 秒。** 哈希不变 = 对方已经停手,那个缺陷被遗弃了;
   仍在变 = 对方在写,停手、报告,不要动。
4. **确认是废弃缺陷后,仍然先别改它 —— 先证明「只有它挡着」。**
   用 `git worktree` 起一个**一次性隔离副本**:把 live tree 的相关目录整体覆盖进去,
   只把**这一处**废弃缺陷修掉,在副本里跑 build。副本绿了,你就拿到了「我的改动是干净的」
   的硬证据,同时 live tree 一行未动。
   (不要用 `git stash` 做这件事 —— 你会连带 stash 掉别人的在途改动。)

 euv-engine 实例:另一个 Hermes session 在并发做同一次 rust-standards
清理,给 `renderer/status/const.rs` 里的 `WEBGPU_VERTEX_STEP_MODE_VERTEX` /
`_INSTANCE` 各写了两遍,`euv-engine` 因此编译不过,但那**不在**我这次的白名单里。
隔离副本里去掉重复定义后,engine 干净构建、只剩 2 个既有 warning —— 既证明了我的改动
无回归,又一行没碰别人的文件。

⚠️ 隔离副本有两个容易踩的坑:
- **去重要连 doc 注释一起处理。** 用 `awk` 只删 `pub(crate) const X` 那一行,会留下
  悬空的 `///` → `error: expected item after doc comment`。按「定义行 + 其上方连续
  注释块」一起删,或直接用 Python 逐行处理。
- **别只 copy 你白名单里的文件。** 你的 `impl.rs` 可能依赖别人新增的 `const.rs` 条目;
  漏拷会得到一堆 `cannot find value ... in this scope` 的**假错误**,让人误判自己的
  改动坏了。整体覆盖相关目录最省事。

## 同 session 并行时:`git stash` 会吞掉同伴的在途改动(euv-engine 实测)

一个子 agent 跑 `git stash push` 做「临时检查」,**把另外 5 个 agent 全部在途的
未提交改动一次性扫走了** —— 受害者那边 `git status` 突然显示自己的文件干净、校验器
回到 100+ 违规,但他没做过任何 revert,一脸茫然。`git checkout stash@{0} -- <path>`
救回来了,工作最终没丢。

三条规则:

1. **并行/多 session 期间禁止 `git stash push`。** 它的作用域是**整个工作树**,
   不是「我这几个文件」;`git stash push -- <path>` 也只挡被显式列出的文件,
   而 `git stash` 默认带走一切未提交改动。要临时存自己的东西,用
   `cp` 到 scratch 目录,不要用 stash。
2. **发现自己的改动凭空消失,先 `git stash list` + `git stash show --name-only`,
   再怀疑自己。** 「我没改过它」和「它被改回去了」是两件事,后者在你的
   `git diff` 里看不出任何痕迹。
3. **子 agent 报告「我被别人的操作干扰了 / 我从 stash 恢复了」时,必须独立复核
   恢复后的最终状态**,不能因为它说「已恢复」就结案 —— 恢复动作本身可能只捞回了
   一部分文件。逐文件重跑校验器 + `git diff --quiet` 逐个确认,17/17 都在才算完。

同一批里还有两个反例值得记住:
- **「A agent 说 B 文件的 fmt 挂了」** 可能是瞬时的 —— B 当时正在写那个文件。我复核时
  `cargo fmt -- --check` 已经是 exit 0。**子 agent 报告的失败要用自己的时间点重测**,
  并发环境下的失败声明会过期。
- **「这个文件是别人改的,不是我」也可能是假的归属。** 一次 fan-out 里,某个 agent
  报告 `asset/impl.rs` 的 4 处违规「被并发 agent 修好了」,于是没动手。复核时
  `git diff` 显示那确实是正确的 bound-stripping 修复 —— 但**没人能证明是谁写的**。
  在 fan-out 里,「文件被别人动过」和「文件已经是合规的」是两件独立的事,前者不构成
  跳过的理由;要跳过得先自己确认它合规(我这次就是这么重新验证的)。

## §borrow — RefCell borrow 必须可证明安全或显式处理(user 钦定)

原话:"你的代码应该安全处理所有 borrow 失败的情况,此仓库的所有地方都应该处理"。

`RefCell::borrow()` / `borrow_mut()` 在已被借用时 **panic**。WASM 里 Rust panic 没有 try/catch,
一旦触发就是 `already borrowed: BorrowMutError` → 整个实例 abort → 白屏,不是"这次渲染失败"。

**判定分两类,不要一刀切全改 `try_borrow`:**

| 类 | 特征 | 处理 |
|---|---|---|
| **安全** | guard 只活一个语句(临时值),或顺序语句里前一个已 drop | **不动**。批量转 `try_borrow` 只增加分支和 unwrap,是代码坏味道 |
| **重入风险** | guard 绑到具名变量后,其作用域内还有能执行任意代码的调用 | **必须改**:把取值收进 block、drop guard、再调出去 |

**会重入的调用(必须在其之前 drop guard)**:`Signal::set()`(触发 re-render)、任何 web-sys / `js_sys` /
`Reflect` 调用、`Rc<dyn Fn>` 调用、history API、`alert/confirm/prompt`、`request_animation_frame` /
`set_timeout` / `set_interval`。

**`try_borrow*` 的结果绝不能 `.unwrap()` / `.expect()`** —— 那等于把要删的 panic 又装回去。
读路径失败返回自然默认值(丢一帧好过整个 app 死掉),写路径失败跳过写入并 return。

**验证脚本**:`scripts/verify_no_panicking_borrow.py`(已注册进 `staged_file_gate.py` 的 `VERIFIERS`
与 `audit_rust_standards.py`,check 45)。它用 brace 深度跟踪 guard 作用域,只报"guard 仍存活时遇到
可重入调用",**故意不报单语句 borrow**。自测 `scripts/self_test_no_panicking_borrow.py`:
compliant 树 0/exit 0、violating 树 2/exit 1,并对 3 个独立变异(中和重入正则 / 关掉作用域跟踪 /
中和 guard 绑定正则)做变异测试,任一变异未被捕获即 self-test 失败。
Fixtures 永久落在 `scripts/fixtures/refcell-borrow/{compliant,violating}/`。

**注意 signals 的隐藏重入**:`Signal::set()` 不是"纯赋值",它会触发订阅者 re-render,re-render 会重新
进入 hook。`let guard = cell.borrow_mut(); guard.push(x); signal.set(n);` 是真实存在的 abort,
即使 `push` 和 `set` 看起来毫无关系。

## §lombok — `Getter` derive 在 `Option` 字段上生成 panic(实测)

本仓库用 `lombok_macros` 10.2.2。**`#[derive(Getter)]` 对 `Option<T>` 字段生成的
`get_x()` 是 `self.x.clone().unwrap()` —— 无条件 unwrap,`None` 直接 panic。**

用 `RUSTC_BOOTSTRAP=1 cargo rustc -p euv-engine --lib --target wasm32-unknown-unknown -- -Zunpretty=expanded`
展开后实测:

```rust
impl ColorAttachment {
    pub fn get_view(&self) -> JsValue { self.view.clone().unwrap() }   // panic
    pub fn try_get_view(&self) -> &Option<JsValue> { &self.view }       // 安全
}
```

**规则:任何 `Option<T>` 字段,只能调 `try_get_*`。** `get_*` 只留给"调用方保证一定是 Some"的
非 Option 字段。注释里写"`None` 表示走默认路径"的字段,恰恰是最容易 panic 的。

### user 钦定「data 宏保留,如果 option 不要 panic 需要使用 try get」

**不要为了消除 panic 就把字段从 `Option<T>` 改成 `T` + 手写 getter,也不要动 `#[derive(Data)]`。**
正确做法分两种,按「是否真的可能为 `None`」选:

| 情况 | 做法 |
| --- | --- |
| 字段**可能**为 `None`(创建失败、未分配、配置缺省) | 保留 `Option<T>` + `Data`,调用方一律 `try_get_*()` |
| 字段**构造后必然有值**,`.expect()` 只是把不变量写死 | 存成非 `Option` 字段,`Data` 直接生成无 panic 的 `get_*()` |

第二种的判定标准是**上游是否真的可能失败**。实测(euv `WebGl2Backend`):
构造点已经握着 `canvas: HtmlCanvasElement`,`context.canvas()` 永远拿得到同一个元素
—— 所以把 `canvas` 存成字段、删掉手写 `get_canvas()` 里的 `.expect()`,`Data` 自动生成
不会 panic 的 `get_canvas()`,**49 个调用点一行都不用改**。反过来 `AssetEntry.image`
来自 `HtmlImageElement::new().ok()?`,**真的可能为 `None`**,必须留 `Option` 并改用
`try_get_image()`。

**判据三连问**(避免假违规):
1. 这个 getter 展开后**到底 panic 不 panic**?—— 别看字段名,看 `-Zunpretty=expanded`
   里 `get_x` 的 body 有没有 `.unwrap()`。**accessor 声明成 `-> Option<T>` 时 lombok
   生成的是 `self.x.clone()`,不 panic**;只有声明成 `-> T`(裸内层类型)才 unwrap。
2. 接收者**是不是那个类型**?—— 字段名跨类型重名极多:`get_min()` 同时存在于
   `Counter`(`min: Option<i32>`,panic)和 `AABB3D`(`min: Vector3D`,安全)。
   纯字段名匹配会报出 ~180 条假命中。
3. 调用点**是否已经在消费 `Option`**?—— `match x.get_f() { Some(..) => .. }` /
   `let x: Option<T> = e.get_f();` / `.as_ref()` / `.unwrap_or(..)` 都说明它返回的是
   `Option`,安全。**注意 `.clone()` 不算安全证据** —— panic 型 `get_x() -> T` 在调用点
   被 `.clone()` 是极常见的写法。

**自动化**:`scripts/verify_no_panicking_option_getter.py <repo>`(新增,已做变异测试:
5 个真实/合成违规全部捕获,干净树 0 误报)。它按「struct 声明 → 接收者类型 →
Option 消费形态」三重解析,**不做裸字段名匹配**。提交前跑。

**为什么 grep 找不到**:`grep -rn "unwrap()" engine/src/renderer/` 返回 **0 命中** ——
panic 藏在宏展开里,源码根本看不到 `unwrap`。panic 的 `file:246:24` 指向的是
`#[derive(Clone, Debug, Getter)]` 那一行(第 24 列是 `Getter` 这个 token),
不是任何一条手写语句。定位手段只能是展开宏:

```bash
# 1) 列出所有会 panic 的 getter
grep -oE 'pub fn (get_\w+)\(&self\)[^{]*\{\s*self\.\w+\.clone\(\)\.unwrap\(\)' <expanded.rs>
# 2) 找出其中真正被调用的(排除 pub fn 定义行)
grep -n 'get_view()' <expanded.rs> | grep -v 'pub fn'
```

`engine/src/renderer/descriptor/struct.rs` 里有 **17 个**这样的 getter。历史上
`ColorAttachment::get_view` / `DepthStencilAttachment::get_view` 让 **WebGPU 每帧 panic** ——
因为 `begin_render_pass` 传的正是该字段文档里写明的 `view: None` 用例。
其余 15 个当时无调用点,属于定时炸弹:任何人调用即 panic。


---

## WebGPU 静默黑屏:pipeline 的 color target format 必须等于 swapchain format(实测)

**症状**:WebGPU tab 状态 `WebGPU Active`、FPS 60、`getCurrentTexture` / `submit` / `draw`
每帧各调用数百次、**零 panic、零 console error、零 WebGPU validation error**,
但 canvas 纯黑。

**真因**:`create_render_pipeline` 把 color target 写死成 `Rgba8Unorm`,而 canvas 是用
`navigator.gpu.getPreferredCanvasFormat()` 配置的 —— 桌面 Chrome/macOS 返回
**`bgra8unorm`**。pipeline 的 attachment state 与 render pass 不兼容,WebGPU 拒绝整个
command buffer,画面不呈现。

**为什么没有任何报错**:`Queue::submit` 对无效 command buffer 只走
`uncapturederror` 事件通道,不抛异常;而如果 `uncapturederror` 监听挂在别的 device 上
(常见于先 `requestAdapter()` 拿到 A、再让 app 用 B),你连 validation 文本都收不到。
**"没报错"不等于"没问题"** —— 必须用像素证明。

**独立复现(先证明症状可复现,再改引擎)**:
```js
// 故意让 pipeline target 与 canvas format 不一致
ctx.configure({device, format: navigator.gpu.getPreferredCanvasFormat()});
const pipe = dev.createRenderPipeline({ layout:'auto',
  vertex:{...}, fragment:{..., targets:[{format:'rgba8unorm'}]},   // ← 不匹配
  multisample:{count:1}});
// 渲染后读回:首像素 [0,0,0,0],即完全空白
```
同样手法也验证了 **MSAA 不匹配**(`multisample.count: 4` 对 `sampleCount: 1` 的
attachment)会产生一模一样的静默黑屏,排查时两个都要试。

**修法**:pipeline 的 target 用 renderer 自己配置的 format,不要硬编码。
```rust
let target_format: GpuTextureFormat = match self.get_format().as_str() {
    WEBGPU_FORMAT_BGRA8UNORM => GpuTextureFormat::Bgra8Unorm,
    _ => GpuTextureFormat::Rgba8Unorm,
};
```

**验证方法学(这次靠它才没被"0 error"骗过去)**:
1. 先把 shader 抽出来单独跑 —— 我自己的 pipeline + readback 拿到 76,800 非黑像素,
   证明 **shader 无罪**,问题在引擎路径。这个隔离步骤是决定性的。
2. 用一个自建的 64×64 canvas 做 presentation 探针:能清成洋红色并被截图看到,
   证明 **headless 的 WebGPU 呈现是好的**,排除环境因素。
3. 只有排除以上两项后,才去查引擎的 format / MSAA。

**教训顺序**:静默渲染失败时,先隔离变量(自己跑一遍 shader、自己跑一遍 presentation),
再怀疑引擎。直接盯引擎代码容易在几百行里迷路,而且引擎里 `unwrap_or(UNDEFINED)` 这类
吞错写法会让人以为"调用成功了"。

## Pre-commit 必跑(单条命令,自动 loop)

**user 钦定硬约束只要写了 Rust 代码,编码前必须 `skill_view("rust-standards")` 加载本 skill,编码后**必须**跑完下列命令并 exit 0 才算 done**。不通过 = 不得 commit / push / 提 PR,继续修直到通过。

**单条命令替代之前散落的 5 步**(这是 loop,直到 0 错误):

```bash
python3 ~/.agents/skills/rust-standards/scripts/rust_pre_commit.py <repo-root>
```

内部执行顺序:

| Phase | 内容 | 失败时 |
|-------|------|--------|
| 1 | Auto-fixers(idempotent): `fix_dep_order --write` → `strictify_tests_layout` → `doc_comment_audit`(Layer 1 + Layer 2)| 脚本 bug,手动查 |
| 2 | `audit_rust_standards.py` 54 条全检 | 触发 Phase 1 重跑,loop 3 次 |
| 3 | `crate fmt` 双跑 + `crate fmt --check` 幂等验证 | rustfmt 漂移,见 §13 pitfall |
| 4 | `cargo clippy --all-targets --offline` 0 warning | rust-standards rule 14 禁 `#[allow]`,从根源修 |
| 5 | `cargo test --no-run --all-targets --offline` | 编译失败,改 source |

任何 phase 非零 exit = 整脚本非零 exit,**禁止**带着 FAIL 提交。AI agent 收到非零 exit 后必须回到代码继续修复,跑第二次,直到 0。**用户偏好**:不通过不收工,不接受"差不多就行"。

**脚本子命令**(调试 / 特殊场景):

```bash
python3 rust_pre_commit.py --audit-only <repo>     # 只跑 audit(快速 check)
python3 rust_pre_commit.py --no-fix <repo>         # 跳过 fixer,只 audit + fmt + clippy + test
python3 rust_pre_commit.py --max-iters 5 <repo>    # 改 loop 上限(默认 3)
python3 rust_pre_commit.py --base origin/main <repo>  # 指定变更范围基准 ref
python3 rust_pre_commit.py --no-scope <repo>       # 强制全仓 sweep(危险,见下)
```

#### ⚠️ Phase 1 auto-fixer 的作用域与幂等性(实测修复)

**三个 auto-fixer 全都是 whole-repo rewriter**,不是 per-file 检查器:

| fixer | 默认行为 | 新增参数 |
|--------|---------|---------|
| `fix_dep_order.py` | `find` 全仓每个 `Cargo.toml` 并重写 | `--files <paths...>` |
| `strictify_tests_layout.py` | 全仓每个 `tests/` 树重写 | `--files <paths...>` |
| `doc_comment_audit.py` | `git ls-files` 遍历**每个** tracked `.rs` 插注释 | `--files <paths...>` |

`rust_pre_commit.py` 现在默认从 git 计算**变更范围**(三来源并集:`{base}...HEAD` 已提交差异 + index/worktree 未提交改动 + untracked),把该范围作为 `--files` 传下去,相关列表为空则**跳过该 fixer**。实测:ctares 上一行 `attrs` 修复只会碰 1 个文件,而不是原来 84 文件 / **+7165 行**。

**三个必须记住的坑:**

1. **`--files` 空值的语义在四个 fixer 之间不一致 —— 实测踩过的坑**。`nargs="*"` 的 `--files` 后面不接值时,`args.files == []`;而**各 fixer 对空列表的理解并不一致**:`fix_dep_order.py` / `fix_no_toml_mod_comments.py` 用 `if args.files:` 判 falsy → **退回全仓**;`strictify_tests_layout.py` / `doc_comment_audit.py` 读成 **空 scope** → **什么都不改**。所以"空列表 = 全仓"只对前两个成立,拿它当通用规则会写出"看起来跑了其实没改"的代码。**调用方在列表为空时不传这个 flag**,让每个 fixer 回到它自己文档化的整仓默认值(`rust_pre_commit.py` 的 `_drop_empty_files_flag()` 干这件事)。**实测教训**:`--no-scope` 模式曾经因为这个 + 下面的守卫,一个 fixer 都没跑,却照样打印 "fixers may rewrite any file"(pitfalls §105)。
2. **`doc_comment_audit.py` Layer 2 曾不幂等**(已修)。它无条件给**已有** `# Arguments` / `# Returns` 的 fn 再追加一份完整 block,每次运行 doc 段翻三倍 —— 所以"限定到单文件"也救不了,单文件就能炸出 555 行。现已加幂等 guard:只在 section 真正缺失时补。验证:已合规文件跑 → 0 改动且字节相同;含 1 个未文档化 fn 的文件跑 → +14 行(仅该 fn);再跑一次 → 字节相同。
3. **空 scope 的语义不是"未确定"而是"无需修"**。原实现把"算出来是空"和"算不出来(非 git 仓)"混为一谈,打印 `WHOLE-REPO (no scope detected)` 但实际又跳过 fixer,自相矛盾。现在三态清晰:`None` = `--no-scope` 显式全仓;非空 list = 限定范围;**空 list = 跳过**。

**`--no-scope`(整仓 sweep)的真实语义(pitfalls §105)**:守卫带 `scope is not None:` 前置条件 —— 少了它,`scope is None` 让三个文件列表全空,`if "{rs_files}" in template and not rs_scope: continue` 把**每个 fixer 在调用前就跳过了**,banner 却照样说 "fixers may rewrite any file"。整仓模式下**删掉裸 `--files`**(否则 `strictify_tests_layout` / `doc_comment_audit` 读到空 scope 仍然什么都不改);drift 检测在整仓模式传 `scope_resolved=None`(否则每一个被改的文件都报成 "OUTSIDE the change scope" 假阳性);整仓改写**必须打印 "rewrote N file(s) (whole-repo sweep)" 并列出文件**(整仓模式没有 drift 报告,静默改写正是这个模式最不该有的结果)。**实测**:hyperlane 克隆上跑 `--no-scope`,4 个 fixer 全部执行,改写 16 个文件 / +33 行(历史遗留的缺失 doc 注释),与交付 PR 零重叠,audit 仍全部通过。回归测试 `scripts/self_test_pre_commit_scope.py`(11 项断言 + 2 个 mutation:守卫改回无条件 / 裸 `--files` 放回去,**两个都被抓住**)。

**越界写入的兜底检测**:每个 fixer 前后各做一次 `.rs` 文件 size 快照,任何"size 变了但不在声明范围内"的文件都会在最终结论前列成 `WARNING: auto-fixers modified N file(s) OUTSIDE the change scope`。这是防 auto-fixer 失控的最后一道网 —— 即使某个 fixer 再出现新的越界行为,也会显式报警而不是静默改 84 个文件。

#### ⚠️ commit hook 必须用 staged_file_gate.py,不能直接调 verify_*(实测修复)

`~/.git-hooks/pre-commit` 曾把**文件路径**传给四个 `verify_*.py`,但它们 `main()` 都以 `if not root.is_dir(): return 2` 收尾 → **任何 `.rs` commit 永久被阻断**(ctares 装 hook 后一个 `.rs` commit 都没成功过)。且 hook 数的是 working tree 违规总数,带历史债的文件永远过不了 —— 这跟 hook 自己注释里写的"block NEW violations, not legacy debt"直接矛盾。

新增 `scripts/staged_file_gate.py`:用 `importlib` 直接调各 verifier 的 `audit_one()`(绕过 argv 契约),对每个 staged `.rs` 比对 **HEAD vs 工作区**违规数,只报增量。HEAD 内容用 `.head-baseline` 后缀写在**原文件旁边**而非 scratch 目录 —— 因为 `verify_lib_rs_doc_comment` 需向上找 `Cargo.toml` 读 `[package].name`,放 scratch 会读不到;该后缀不匹配 `*.rs`/`lib.rs`,verifier 自己的 `find` 看不见,`finally` 删除。`verify_lib_rs_doc_comment` 只对 `lib.rs` 生效故按文件名跳过。

```bash
python3 <path>/staged_file_gate.py <repo> --staged      # 用 git staged 列表
python3 <path>/staged_file_gate.py <repo> --file a.rs b.rs
```

四向实测:真实 1 行修复(带 48 条历史债)→ exit 0;注入 `use ... as ...` → exit 1 报 +2;新建未跟踪文件 → exit 1;真实 `git commit` 带 hook → exit 0。

**架构说明**:详细 5 步流程 + 双 fixture 模式 + 三仓收敛节奏见 `references/audit-pipeline.md`。

---


PR 提交后 `gh pr checks <N>` 必须 build/clippy/tests/check/setup 5/5 pass。`Format check` job 单独注意——它跑 `cargo fmt --check` 而不是 `euv fmt --check`(参见 rule 13 pitfall)。

### Pre-commit git hook(user 钦定强装)

**`rust_pre_commit.py` 是 commit 之前的推荐流程;真挡 commit 的是 `~/.git-hooks/pre-commit` 这个 git hook**。

**装法**(全局,所有 Rust 仓都生效):

```bash
mkdir -p ~/.git-hooks
cp skills/rust-standards/references/hooks/pre-commit ~/.git-hooks/pre-commit
cp skills/rust-standards/references/hooks/dep_order_check.py ~/.git-hooks/dep_order_check.py
chmod +x ~/.git-hooks/pre-commit ~/.git-hooks/dep_order_check.py
git config --global core.hooksPath ~/.git-hooks
```

`dep_order_check.py` is the toml half of the gate and lives beside the hook
(`$HOOK_DIR`), not in the skills tree: the hook resolves it relative to its
own location. Copying only `pre-commit` installs a hook whose toml gate dies
on a missing file — the kind of failure that reads as "the gate passed".

**hook 行为**:

| 触发条件 | 行为 |
|---------|------|
| 当前仓无 `Cargo.toml` | skip(非 Rust 仓) |
| 没 staged `.rs` / `.toml` | skip |
| 有 staged `.rs` | 跑 `staged_file_gate.py` —— 对每个 staged `.rs` 比对 HEAD vs 工作区违规数,只对**新增**违规阻断 |
| 有 staged `.toml` | 跑 `verify_dep_order.py "$REPO_ROOT"`(该 verifier 只接受目录,故全仓验一次) |
| 任一失败 | **commit 阻断**,exit 1,输出违规文件 + verifier 名 |
| 全 PASS | "0 violations — commit allowed",exit 0 |

**关键设计**:**只检查 staged 文件,不扫整个 repo,且只算增量**。这样:

- 历史违规(`euv` 808 doc-comment / `hyperlane` 26 keyword-file / ctares `fn.rs` 48 doc-comment 之类)不会被 hook 拦
- **新引入的违规**才被拦 — 这是 user 的真实意图("挡新错,不挡旧债")
- 跑得快(< 1 秒,小文件)

** 修的两个 bug —— 修之前 hook 100% 阻断任何 `.rs` commit**:

1. **参数类型错**:旧代码 `python3 verify_*.py "$full"` 传的是**文件路径**,而四个 verifier 的 `main()` 都以 `if not root.is_dir(): return 2` 收尾 → 恒失败。ctares 装 hook 之后一个 `.rs` commit 都没成功过。现 `.rs` 走 `staged_file_gate.py`,它 `importlib` 调各 verifier 的 `audit_one()`,绕开 argv 契约。
2. **无 baseline**:旧代码数 working tree 违规总数,带历史债的文件(如 `lombok-macros/src/generate/fn.rs` 48 条)永远过不了 —— 与 hook 自己注释里写的"block NEW violations, not legacy debt"直接矛盾。现按 HEAD vs 工作区**差值**判定。

**Escape hatch**:`git commit --no-verify`(NOT 推荐;真要 bypass 前先想清楚为啥 hook 报 FAIL)。SKILL.md 已留 `--no-verify` 注释提示。

**为什么需要 hook + 脚本两层**:
- `rust_pre_commit.py` 是 AI / 人**写完代码 → 立刻跑**的闭环(auto-fix + fmt + clippy + test),需要主动执行
- `~/.git-hooks/pre-commit` 是 **commit 的最后一道关**,AI 忘记跑脚本就被 git 直接拦住
- 两层加起来 = 万无一失

**已知局限**:
- hook 只跑 file-level verifier(check 35 / 36 / 37 / 38 / 40 / 21);其他 33 项 audit check 仍依赖 `audit_rust_standards.py` 完整跑(在 `rust_pre_commit.py` Phase 2 覆盖)
- 单文件 verifier 不知道全局上下文(如 lib.rs 集中导入的全模块拓扑),所以 audit 54-check 仍必须由 rust_pre_commit 跑一遍作为兜底

### 已知 audit 盲点(命中时不一定是真违规,先看 audit-pitfalls 再判断)

| audit rule | 盲点 | 缓解 |
|---|---|---|
| rule 6 (`mod.rs missing trailing use super::*`) | leaf mod.rs(子文件全不引用 parent symbol)加 `use super::*;` 触发 `unused_imports` warning | audit-pitfalls §40 — 加了智能豁免,leaf mod 不报 FAIL |
| rule 17 (`sub-file body uses external crate full path`) | 只扫根 `[workspace.dependencies]`,**不扫子包** `[dependencies]`(type annotation `proc_macro2::TokenStream` 在 macros 子包、`log::Level` 在 cli 子包不会被抓到) | audit-pitfalls §42 — 已知限制,monorepo PR 留 follow-up |
| rule 1 (`non-keyword prod files`) | 原本会把 `main.rs` 误报为 non-keyword | audit-pitfalls §39 — 加 `main.rs` 白名单 |
| rule 1 / rule 7 (covers `src/bin/<name>.rs` + `build.rs`) | 之前会把 cargo convention 路径误报为非关键字文件 / 子文件缺 `use super::*` | audit-pitfalls §39a — 加 `src/bin/<name>.rs` + `build.rs` 白名单(euv-docs ) |
| rule 19 (`tests/<sub>/fn.rs non-super use`, R14.7) | 顶层 `tests/<file>.rs` loose 文件(没有中间 mod.rs 子目录)应有 `use crate::...` 而不是 `use super::*;` —— 本 rule 不扫这些,所以不报 FALSE,but 注意 loose `tests/<file>.rs` 由 §14.4 限制(否则就是 integration test crate root,`super` 不存在 = E0433)。**新加的 check,没有已知盲点**;若报 FAIL,先看 audit-pitfalls §43,大概率是 true positive,跑 `strictify_tests_layout.py` auto-fixer。 | audit-pitfalls §43 — R14.7 exception list(新增) |
| rule 20 (fn-body blank lines) | 默认 base 是 `origin/master`,fork 仓会把本地 master-only commits 算进 PR diff,误标 upstream 历史 | audit-pitfalls §39b — 用 `merge-base HEAD upstream/master` 作 base + diff hunks scoping |
| rule 21 (Cargo.toml dep block order) | `tmp/test_*/Cargo.toml`(crate-cli 集成测试动态生成的 fixture 目录)未入仓,verifier 不自动跳过,会出现在 violations 列表里 | audit-pitfalls §70 — `git ls-files <path>` 检查;未入库 = 不计入 PR 验收阻塞 |
| delegated sub-agent task | 子 agent 报告 "工作区干净" 是相对它所在 sandbox 的 cwd,不一定等于父 agent 通过 `git -C <repo>` 看到的目标分支 | audit-pitfalls §71 — 父 agent 必须独立交叉核对 `git -C <绝对仓库路径> status --short` |
| Phase 3 `crate fmt --check` 幂等性判断 | 用 `git status --short` 当哨兵会被 `Cargo.lock` / build artifacts 污染,Phase 4/5 跑完 git status 必出现 noise | audit-pitfalls §79 — 用工具自己的 `--check` 模式,不要用文件系统 diff 状态 |
| fixer 跑在 `/tmp` 测试 fixture / fresh `cargo new` 仓 | 假设 `git ls-files` 可用,non-git 仓库 exit 128 + stderr 被当文件列表处理 → 0 violations 但实际未读源码 | audit-pitfalls §80 — fixer 优先 `pathlib.rglob`,只在 `.git/` 存在时退化 `git ls-files` |
| `rust_pre_commit.py --max-iters` 调到 100 指望"总有一次能清干净" | max-iters 解决的是 auto-fixer 收敛,不是源码级违规;`self.field` / `use ... as ...` / missing doc-comment 永远要人改 source | audit-pitfalls §81 — 默认 3 次,排查 fixer 收敛性可调到 5-10,源码违规必须人修 |

**当 audit 报 FAIL 但 §xx 的 false-positive 描述符合**:先 git diff 看该文件是不是上游原状 carry-over,如果是,在 PR body 标注"upstream code, deferred to follow-up",**不要为了 PASS 改原代码语义**(会偏离 monorepo PR scope)。

---

---

## §5.1 豁免:字符串字面量内的第二语言

`example/src/page/*/hook/const.rs` 把 **WGSL shader 源码放在 Rust 原始字符串里**
(`r#"..."#`)。那里的 `let ball = u_balls.balls[vi / 6u];` 是 shader 语句,不是
Rust `let` 绑定,§5.1 不适用。逐行扫描把它们当 Rust 解析,产生 **104 个幽灵违规**
(4 个 shader 文件:raytrace 58 / lighting 32 / game_3d 10 / game_2d 4)。

`verify_let_type_annotations.py` 现在用 `_string_literal_lines()` 屏蔽
字符串字面量占据的行(跟踪任意 `r#*"` 哈希数的原始字符串 + 普通字符串,
按行状态机判定闭合)。**doc 注释不屏蔽** —— 它们仍是 Rust 源码位置,
由 doc 格式 verifier 负责。

变异测试(5/5 通过,关键是第 5 条 —— 字符串状态机不能泄漏到后续行):

| 探针 | 期望 delta |
|---|---|
| 多行 fn 里的真实 `let real_a = 5;` | +1 |
| 已标注 `let real_b: u32 = 5;` | +0 |
| `r#"..."#` 内的 `let fake = 1;` | +0 |
| 普通 `"..."` 内的 `let fake = 2;` | +0 |
| shader 字符串**之后**的真实 `let real_c = 3;` | +1 |

陷阱:`LET_NO_ANNOT` 是 `^\s*let` 行锚定的,`fn f() { let x = 5; }` 这种
单行写法**根本不匹配**。写变异探针时若用单行 fn,会误判成"豁免过头"。

## §5.2 假阳性:`match` or-pattern 被当成闭包参数(vice-city-web 实测)

`verify_closure_type_annotations.py` 只用正则找 `|...|`,**不区分闭包与
`match` 的 or-pattern**。`match` 的 `|` 落进同一组 capture,于是:

```rust
match asset {
    PROP_BENCH | PROP_TRASH_BIN | PROP_FIRE_HYDRANT | PROP_NEWSSTAND | PROP_PHONE_BOOTH => {
        SMALL_PROP_COLLIDER_SCALE
    }
    _ => FULL_PROP_COLLIDER_SCALE,
}
```

报出 `closure parameter without explicit type annotation: 'PROP_TRASH_BIN' in |...|`
—— 每个 or 分支一个 hit,而 `|` 之间根本没有闭包。

**判据**:命中的 token 是**大写常量名**且同一行出现 ≥ 2 个 `|` 分隔的
分支 → or-pattern;真闭包参数是小写 binding(`|car|` / `|p|` / `|value|`),
同一行通常只有一对 `|`。

**为什么源码改不掉**:or-pattern 的 `|` 是 match 语法,两侧不能挂类型标注;
真加上去就改 matcher 语义。`audit-pitfalls` 已列 `macro_rules!` / 位运算 `|` /
字符串内 `|` 三类同类豁免,or-pattern 是第四类。

**处置**:记为 verifier false positive,不改源码(同 §59 `bitwise |` 的结论)。
量级参考:vice-city-web 8 千行只有这一处。verifier 侧的真修法是给
CLOSURE 正则加「or 分支全是大写常量 / 路径」的负向条件。

## §1.3c 豁免:`class! { .. }` 样式宏块内的 CSS 字面量(user 钦定)

**user 原话**「样式宏里的常量需要豁免」。`class!` 是本仓声明 CSS 规则的 DSL 宏,
块内的字符串字面量(`"flex"` / `"100%"` / `":hover"`)就是**类定义本体**,
不是零散的程序数据 —— 抽到 `const.rs` 只会把一张可读的 CSS 表换成几千行
`const DISPLAY_FLEX: &str = "flex";` 的间接层,渲染结果一模一样。

判定理由与已有的 `vars! { .. }` 豁免**完全同源**:两个宏的存在意义就是让设计
系统的字面量集中在一处声明式的地方,而不是散落在逻辑里。

`verify_hardcoded_strings.py` 里 `_style_macro_block_lines()` 用花括号深度跟踪,
所以 `class!` 内的 `@media { .. }` 嵌套也被覆盖,且在匹配的右花括号处停止 ——
**不会**一路豁免到文件末尾。实测 euv 3160 → 1437(-1723)。

**变异验证(必须做,豁免类改动最容易被滥用)**:

| 探针 | 期望 | 实测 |
|---|---|---|
| `class!` 块**内**加 `"100%"` | 0 | 0 ✅ |
| `class!` 块**外**加 `"leak_me"` | +1 | +1 ✅ |
| `class!` 块**闭合后**加 `"tail_leak"` | +1 | +1 ✅ |

**边界**:只豁免 `class!` 和已存在的 `vars!`。`#[component]` 函数体里的
`"Ctrl+"` / `"FocusIn: focus entered"` 这类是**真实违规** —— 那是普通 Rust
逻辑里的程序数据(example 单文件 206 条),不在豁免范围。

---

## 进程级全局 + `unsafe impl Sync` = 真 UB,并行测试会崩

**症状**:`cargo test -p euv-macros --test mod` 随机失败(约 1/8 ~ 1/3),
`--test-threads=1` 必过。失败形态不固定:SIGSEGV / SIGTRAP 静默 abort,
或者 `Lazy instance has previously been poisoned`。**这类失败会被误当成
"flaky, 加 --test-threads=1 绕过" —— 不要绕,那是真 bug。**

### 判据:哪些全局可以碰,哪些不行

`static mut` + `UnsafeCell` + `unsafe impl Sync` 只在**真·单线程**里安全。
WASM 确实是单线程,所以注释里写 "SAFETY: only accessed from the main thread" 并不能
让 host 测试变安全 —— `cargo test` 是多线程的,而这些 crate 在 host 上能编译运行。
注释里那句 SAFETY 说明是**关于 wasm 的,不是关于这个类型的**。

### 两个真实根因(euv 实例)

**1. save/restore 型全局 —— `HookContext::with`**

```rust
let previous = *slot.take();      // 存旧值
*slot = Some(new.clone());
callback();                        // 业务
*slot = previous;                  // 还原
```

进程级全局上做这个模式,在两个线程交错时**必然**出事:A 存、B 存、A 还原、
B 还原时拿到的是 A 刚放回去的值 → 同一个 `Rc` 被 drop 两次 →
`alloc/src/rc.rs: assert_unchecked must never be called` → **non-unwinding panic → abort**。

**修法:thread-local**。save/restore 本来就是 per-thread 语义,`thread_local!`
让这对操作对其他线程天然原子。

**2. 共享可变容器 —— `SIGNAL_SLAB: Vec<Box<dyn AnySignalInner>>`**

多线程同时 `push` 同一个 `Vec` → 堆损坏 → 静默 SIGSEGV。

注意 `SignalSlab` **不是 `Send`**(里面是 `Box<dyn FnMut()>` 监听器),
所以 `Mutex`/`RwLock` 根本装不上,编译器会直接拒绝。**唯一正确的解是 `thread_local!` + `RefCell`。**

而且 thread-local 在这里**语义上更对**:`Signal` 句柄只是个 slot index,
index 只在签发它的那个 slab 里有意义。线程 A 的 slot 3 和线程 B 的 slot 3 是两个不同的
signal;进程级 slab 让每个线程都看得见别人的 signal。per-thread slab 让句柄**构造上就无歧义**。

### 把 `&'static mut T` 换成闭包式访问器

`RwLock`/`RefCell` 都不能把 `&mut` 借出到闭包外(生命周期过不了)。
正确形状是**把整块业务逻辑塞进闭包**,并且给一个显式 fallback:

```rust
fn with_slab<F, R>(operation: F, fallback: R) -> R
where F: FnOnce(&mut SignalSlab) -> R
{
    SIGNAL_SLAB
        .try_with(|cell| match cell.try_borrow_mut() {
            Ok(mut guard) => operation(&mut guard),
            Err(_refused) => fallback,      // 重入降级,不 panic
        })
        .unwrap_or(fallback)
}
```

- 返回 `T`/`R` 且没有廉价默认值 → 闭包包 `Some(..)`,fallback 传 `None`,
  外面 `.unwrap_or_else(|| unreachable!(..))`。
- `try_borrow_mut` 而不是 `borrow_mut`:重入时降级成 fallback,
  而不是 panic 到一半、留下改坏一半的容器。

### 致命陷阱:持锁期间调用用户回调

`Signal::update` 里 `listener()` 必须在**锁释放之后**跑。监听器可以
`get`/`set` 任意 signal(including 自己);持锁调用会撞上 `try_borrow_mut` 拒绝,
然后**静默 no-op** —— 没有任何报错,reactive 更新就是丢了。

所以 `update` 必须拆成两段 `with_slab`:phase 1 改值 + `notifying(true)` + `swap` 出监听器;
`for` 循环在锁外;phase 2 合并回去 + 清 `notifying`。
**改完必须验证:监听器真的被调用了,值真的传播了**(写一个会级联 `set` 的测试)。

### `Lazy instance has previously been poisoned` 可能是 `js_sys` 的,不是你的

`wasm-bindgen` 传递依赖 `once_cell`,而 `js_sys::global()` / `web_sys::window()`
在**非 wasm32 目标**上不是返回 `None`,是 **panic**。那个 panic 会毒化 `js_sys`
内部的**进程级** `once_cell::Lazy`,于是同一测试进程里**其他线程**全部报
"Lazy instance has previously been poisoned",落在毫不相干的测试上 —— 失败测试名
每次都不同,这是识别特征。

`cargo test` 跑在 host 上,`euv` 这类 wasm crate 也在 host 上编译,所以这条路径
在测试里是活的。修法是在唯一触达 JS 的入口加编译期 guard:

```rust
fn js_reachable() -> bool { cfg!(target_arch = "wasm32") }
// ...
if !Self::js_reachable() { return; }   // 在任何 js_sys 调用之前
```

`cfg!` 是编译期常量,wasm 上整个分支被优化掉,零成本。**关键:panic 才是 bug,
poisoning 只是它的副作用** —— 不要去"修" poisoning,要去掉那个 panic。

定位手法:`RUST_BACKTRACE=1` 跑编译好的测试二进制,panic 栈会直接指出是
`js_sys::global` 还是自己的代码。

### `RefCell` 化会暴露嵌套调用,`with_slab` 会静默 abort

`RefCell` 不 reentrant。把「持锁调用用户回调」改成闭包式访问器时,原来在
`&'static mut` 下能跑的**嵌套读**会开始炸:

```rust
// I18n::t —— 外层 with 没释放 borrow,内层 with 的 try_borrow_mut 被拒
self.get_locale().with(|active: &String| {
    self.get_fallback_locale().with(|fallback: &String| { ... })
});
```

症状是内层 `try_borrow_mut` 返回 `Err` → 走 `fallback` → 外层
`unwrap_or_else(|| unreachable!(..))` → abort。**而且它看起来跟你的改动无关**
(报错的 `signal/impl.rs` 可能根本没被这次任务碰过),单线程也稳定复现。

修法与 `update()` 同构:拆两段。phase 1 在 borrow 内把值 `clone` 出来,
phase 2 无 borrow 时再跑用户闭包:

```rust
let staged: Option<T> = Self::with_slab(|slab| { ...; Some(v.clone()) }, None);
let Some(value) = staged else { unreachable!(..) };
f(&value)          // 无 borrow
```

代价是一次 `T::clone` —— 但 `T: Clone` 本来就是 impl 的 bound,不是新增约束。

### `crate fmt` 内部跑 `cargo clippy --fix`,会静默改坏刚写的代码

`crate fmt`(crate-cli)不只是 rustfmt —— 它在 `cargo fmt` **之后**跑 `cargo clippy --fix`
(re-verified against crate-cli 10.4.0 source: in `execute_fmt`, `execute_clippy_fix`
is called after the cargo fmt run, so clippy sees the **already-formatted** code).
你刚写的
`and_then(|x| Some(y))` 会被自动改成 `map(|x| y)` 并顺手改掉推断出的类型,下
一次 `cargo check` 就报 E0308,而 diff 里看不出是谁动的(fmt 之后立刻 check,
不要先 fmt 再攒着改)。
**A failing clippy fix makes `crate fmt` exit 1** (measured: `cargo clippy --fix failed`),
so "`crate fmt` broke" is sometimes a compile error rather than a formatting problem.

**排查手法:看到 clippy 建议类的类型错误、而你明明写对了 —— 先 `git diff` 看这一行
是不是刚被 `crate fmt` 动过。** 修法是改成 clippy 满意的形状(用 `match`
而不是 `and_then`/`map` 硬凑),而不是回退成 clippy 不喜欢的写法。

### 排查手法

```bash
cargo test -p <crate> --test mod --no-run
BIN=$(ls -t target/debug/deps/<name>-* | grep -v '\.d$' | head -1)
for i in $(seq 60); do $BIN --test-threads=8 >/dev/null 2>&1 || echo "crash $i"; done
```

直接循环跑**编译好的二进制**,比反复 `cargo test` 快得多,而且能拿到干净的
`returncode`(`-11` = SIGSEGV,`101` = panic)。**别用 `cargo test` 的 exit code 判断**,
它会包装 panic。

**先分清「真并发 UB」和「测试自己共享全局状态」——修法完全不同。**
前半段讲的 `static mut` + `unsafe impl Sync` 是**真 UB**(改生产代码)。但若被测模块
自己持有进程级全局(实测 `ui/src/hook/i18n/struct.rs` 的
`pub(crate) static I18N_MESSAGES: OnceLock<RwLock<HashMap<..>>>`,来自 ),
**并行跑多个 test 共享这份状态**同样表现为随机失败、`--test-threads=1` 必过 ——
但修法是**测试隔离**,不是改生产代码。判据:

| 症状 | 分类 | 修法 |
| --- | --- | --- |
| 并行随机挂 + 被测模块**无**进程级全局 | 真并发 UB | 迁 `thread_local!` + `RefCell`(见上) |
| 并行随机挂 + 失败集中在用到某全局的测试 | 测试共享全局 | 测试加串行锁,或让 fixture 每次建独立实例 |

判定「这全局是历史遗留还是本轮引入」的最快路径:
`git log -S '<全局名>' -- <file>` + `git show HEAD:<file> | grep <全局名>`。
若 `git diff HEAD --stat -- <dir>` 为空而全局已存在于 HEAD,就是**历史债**——
不计入本轮成绩,也不要在本轮 PR 里顺手改它。

### 陷阱:批量删测试注释时,`//` 可能根本不在注释里

用 verifier 的行号批量删行时,判定条件必须是「去掉缩进后**整行**以 `//` 开头」,
**不能**「verifier 报了它就删」。verifier 是正则,不解析 Rust 词法,以下**代码行**
会被误报成注释:

- `let raw: RawHtml = unsafe_no_inline!(r#"<a href="https://x">y</a>"#);`
  —— raw string 里的 `//` 被当成行注释起点
- 任何行内 `//` 出现在字符串字面量里的 `let` / `assert!` 语句

误删只在**编译时**暴露为 `E0425 cannot find value 'x' in this scope`,而 `git diff`
看着像"只删了注释"、没毛病。安全写法:

```python
if i in flagged and line.strip().startswith("//"):
    continue   # 只删真正整行都是注释的
```

若那条测试**必须**保留带 `//` 的 payload,不要改测试,记为 verifier false positive
走 audit-pitfalls;若只是顺带断言,把 payload 换成不含 `//`、也不含会提前闭合
`r#"` 的 `"` 的等价 HTML——注意 `href="#anchor"` 里的 `"#` 会**提前结束 raw string**,
报 `unexpected token`。

### 陷阱:用 Mutex 串行化共享全局的测试 —— 别用「整文件正则替换」改 fixture

给共享全局的测试加 `static M: Mutex<()> = Mutex::new(())`、让 fixture 返回
`MutexGuard` 绑到 `_guard`(裸 `_` 会立刻 drop,等于没加),是正解。但**改 fixture
本身时不要用全局正则替换** —— 本次实测把
`i18n_reset_for_tests(); let i18n = I18n::new(..);` 这段「内联构造」模式
`str.replace(old, new)` 掉,**结果连 3 个 fixture 函数的定义体内部也一起被替换**,
`locked_empty_i18n()` 变成了**调用自己** → 无限递归 + 二次加锁。

**症状很有欺骗性**:前 20 次跑全过(递归还没把栈打爆),第 200 次左右直接
**挂住 60s 超时** —— 表现为「死锁」,但根因是递归,不是锁竞争。
`--test-threads=1` 也会挂,所以「单线程能过 ⇒ 只是并发问题」的判据会误判。

**定位方法**(按顺序,别跳步):
1. `binary --test-threads=8 <module>::` **单独跑一个模块** —— 缩小到具体模块
   (本次:gesture 单独过、i18n 单独挂 ⇒ 问题在 i18n,不是 gesture 全局)
2. `--nocapture` 跑,看**最后输出到哪个 test** —— 挂住的那个 test 名是关键线索
3. 打印所有 fixture 的**函数体全文**看有没有自引用/互调

**预防**:
- 改 fixture 用 `re.sub(r"fn NAME\(\)[\s\S]*?\n\}\n", new_body, count=1)` 精确匹配**整个函数**,
  不用「内联代码片段」当 pattern
- 改完**立刻打印改后的 fixture 全文**读一遍,不要只看 `assert count == 1` 通过就继续
- 改完必须跑**两种模式**:`module::` 单独跑(查死锁/递归)+ 全量 `--test-threads=8` 跑 200+ 次
  (查竞态)。只跑全量会把「递归」误判成「偶发竞态」,然后继续在错误方向上加锁

**样本量**:量级不够就加到 150 次 —— 6/120 的失败率在 80 次里可能只出现 0 次,
**「80 次全过」不等于没有 race**,必须看比例而不是绝对次数。

### 别为了消 warning 删掉 load-bearing 的 import

`core/src/lib.rs` 有 `pub(crate) use std::iter::Iterator;` 且 clippy 报
`hidden_glob_reexports`(private item shadows public glob re-export)。看着像纯冗余,
删掉后**全仓 3 处 `impl Iterator<Item = ..>` 立刻 E0404 `expected trait, found
struct Iterator`** —— 因为 `web_sys::*` glob 导入了一个**同名的 struct**
`Iterator`(JS 绑定),把 trait 遮住了。判据:删之前先确认该名字在**依赖 glob 里
是否有同名非 trait 项**;有的话这行 import 就是必要的,记为 false positive 走
audit-pitfalls,不要动。

### 陷阱:audit 多数 check 只看**已提交**状态,不是工作区

`audit_rust_standards.py` 里大部分 check 跑的是
`git diff origin/master HEAD` —— **`HEAD` 而不是工作区**。所以**未 commit 的修复
不会被 audit 看见**,表现为「明明改了,FAIL 计数一点没动」:

```bash
git diff origin/master HEAD -- <file> | grep '<pattern>'   # audit 看到的(已提交)
git diff origin/master     -- <file> | grep '<pattern>'   # 你实际改的(工作区)
```

前者非零、后者为零 = 已修好但未提交。**别为了「让数字好看」去 commit 一个还没
验证的树** —— 先跑完 fmt / clippy / test 四个 gate,再 commit,让 audit 的 diff
反映真实状态。另按 hunk 定位的 check(空行类)在 `git mv` 后坐标会漂移到别的文件,
每次改动后重新读明细行。完整判定流程与并发写入的处理见
`references/audit-pitfalls.md`「Diff-scoped verifiers read COMMITTED state only」。

**区分「我没修好」和「这是既有问题」**:用 `git diff HEAD --name-only` 确认出错的文件
在不在你的 diff 里;再用文件 mtime 对比你的第一次编辑时间。都不在 → 既有问题,
照实报告,别揽到自己头上。反过来,**既有文件里的真 bug 只要挡住了验收门禁就得修**,
并说明它是既有问题。

### 陷阱:fallback 参数是**急切求值**的

`with_slab(op, fallback)` 里 `fallback` 是普通实参,**在调用点就被求值**。
所以:

```rust
// 错:永远 panic,闭包根本没机会跑
Self::with_slab(|slab| ..., unreachable!("slot missing"))
```

fallback 写成 `unreachable!(..)` 的话,panic 发生在进入 `with_slab` 之前,
闭包永远不执行。编译器会报 `warning: unreachable expression` 提示你 ——
**看到这个 warning 就要立刻检查是不是这种形状**(clippy 未必报)。

正确做法:闭包返回 `Option<T>`,外面再解包。

```rust
Self::with_slab::<_, Option<T>>(
    |slab| { let Some(inner) = slab.get_mut::<T>(idx) else { unreachable!(..) }; Some(inner.get_value().clone()) },
    None,
).unwrap_or_else(|| unreachable!("slot missing"))
```

只有当 fallback 有廉价且语义正确的值时(`()` / `false` / `usize::MAX`)才直接传。


## 密码学/签名代码:自研实现必须配标准向量

自己实现 HMAC、摘要、常量时间比较这类东西时,**标准测试向量不是可选项**,是实现的一部分:

- HMAC-SHA256 用 RFC 4231 的 case 1 / 2 / 6(注意 case1 的 key 是 **20 字节 `0x0b`**,不是 1 字节)
- SHA-256 用 `sha256("abc")` 的已知摘要
- 常量时间比较要有「相等 / 不等 / 长度不同」三组用例

我实际踩过的坑:HMAC 外层 `SHA256(opad || inner_digest)` 漏了最后这次哈希,`truncate(32)` 之后返回的是一串 `0x5c` 填充字节。功能测试全绿、只有向量测试能抓到。

**推论**:凡是「自己算密码学」和「调用现成库」二选一的地方,先问「出错了怎么知道」。有标准向量就用它;没有就别自己写。

## 端到端验签测试:真实 fixture + 现算的输入

验签类代码的测试,**fixture 存成文件用 `include_str!` 读**,不要把 payload 内联进源码。raw string 里的转义(`r##"..."..."##`)不会按你想象的方式生效,算 HMAC 用的字节和实际发出的字节就会不一致,报出来的却是 `BadSignature` —— 极难定位。

时间戳同理:测试里现算,别写 `const`。写死的时间戳一旦超出容差就开始假失败,而报错不会提示这一点。

**排查顺序**:验签失败时先逐字节比对「我算的输入」与「程序实际收到的字节」,再怀疑算法或对方实现。我连着三次都在自己的 fixture 上错。
