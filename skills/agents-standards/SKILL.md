---
name: agents-standards
description: "Use when creating, updating, or auditing AGENTS.md, .agents skills, or human-facing READMEs to enforce fixed large-project templates, directory-only skill refs, and AI-free docs. Excludes runtime coding or source-fact auditing."
license: MIT
---

# `AGENTS.md` and Skill Standards

## Index

§1 Mandatory Rules · §2 Fixed `AGENTS.md` Format · §3 Fixed `SKILL.md` Format · §4 Fixed `README.md` Format · §5 Verification & Delivery

## 1. Mandatory Rules

1. **Root-Only `AGENTS.md`**: Maintain a single root `AGENTS.md` per repository. Do NOT create per-crate or sub-package `AGENTS.md` files unless explicitly requested by the user.
2. **Architecture & Standards Only (Zero Implementation Details)**: `AGENTS.md` MUST contain only high-level project architecture (one line per crate/module), timeless engineering standards, skill pointers, and release gates. Strictly forbid internal struct/constant/helper names, pixel/byte tuning numbers, shader or strategy lists, route inventories, and changelogs.
3. **Directory-Only Skill References**: Reference workspace and global skills exclusively by directory path (e.g., `.agents/skills/euv`, `~/.agents/skills/rust-standards`). NEVER write full `SKILL.md` filenames or internal `.agents` script paths inside `AGENTS.md` or across skills.
4. **Explicit Creation Only**: Never create a new skill unprompted; only add one when the user explicitly requests it. Prefer tightening existing entries over creating duplicate entry points.
5. **Pure English & Strict Line Budgets**: Author `AGENTS.md` (`<= 90` lines) and `SKILL.md` (`<= 160` lines) in pure English unless the user explicitly specifies another language. Never leave temporary files, caches, or `__pycache__` inside `.agents`.
6. **Human-Facing Documentation Boundary**: Keep human-facing documentation (`README.md`, crate `README.md`, `CONTRIBUTING.md`, guides, and documentation sites) strictly for human users and contributors. NEVER mention, link, or expose AI/agent governance artifacts (`AGENTS.md`, `.agents/`, skills, prompt instructions, or agent workflows) in human-facing docs; isolate all AI governance exclusively inside root `AGENTS.md` and `.agents/skills/`. (Distinguish user-facing product features such as runtime UI automation APIs from coding-agent governance.)

## 2. Fixed `AGENTS.md` Format

Every repository `AGENTS.md` MUST follow this exact three-section skeleton:

```markdown
# AGENTS.md — <Project> Architecture & Standards

<One-sentence governance scope statement.>

---

## 1. Project Architecture

<One-paragraph architecture summary and target platforms.>

- **Root-Cause Redesign Over Patchwork**: Fix architectural flaws at their source rather than layering workarounds.

| Crate / Module | Path       | Architectural Responsibility   |
| :------------- | :--------- | :----------------------------- |
| `<name>`       | `<relpath>` | <Single-line boundary summary> |

---

## 2. Core Engineering Standards

### 2.1 <Primary Domain Standards>

- **<Rule Name>**: <Concise, timeless rule without low-level internals.>

### 2.2 <Quality, Rendering & Hygiene Standards>

- **<Rule Name>**: <Concise, timeless rule referencing global skill directories when applicable.>

---

## 3. Governance, Skills & Verification

Keep workspace skills under `.agents/skills/` synchronized with architectural changes, and apply required global skill directories (e.g., `~/.agents/skills/agents-standards`, `~/.agents/skills/rust-standards`, `~/.agents/skills/git-standards`).

| Skill    | Directory              | Domain                    |
| :------- | :--------------------- | :------------------------ |
| `<name>` | `.agents/skills/<name>` | <Concise domain summary> |

### Mandatory Pre-Merge Gate Sequence

1. **Formatting**: Workspace formatter check commands.
2. **Static Analysis & Tests**: Workspace lint/test commands plus required global skill directory gates.
3. **Version Bump & PR Delivery**: Version bump scope and delivery skill directories.
```

## 3. Fixed `SKILL.md` Format

Every new or updated skill directory `<skills-root>/<kebab-case-name>/` MUST obey these contracts:

- **Frontmatter**: Require `name` (exact folder match, globally unique lowercase kebab-case), `description` (`<= 240` chars, `<= 60` words, starting with `"Use when ..."`, stating scope exclusions, never a keyword dump), and `license: MIT`.
- **Supporting Folders**: Keep deep reference specs in `references/` and deterministic validators in `scripts/` inside the owning skill only; keep `SKILL.md` `<= 160` lines with balanced code fences and valid links.
- **Exact Entry Skeleton**:

```markdown
---
name: <kebab-case-name>
description: "Use when <concrete trigger intent>. Excludes <adjacent out-of-scope tasks>."
license: MIT
---

# <Skill Title>

## Index

§1 <Section One> · §2 <Section Two> · §3 <Section Three>

## 1. Mandatory Rules

- **<Invariant>**: <Concise, verifiable requirement.>

## 2. Fixed Format / Workflow

<Exact templates, step sequence, or decision rules.>

## 3. Verification & Delivery

- <Deterministic structural, formatting, and delivery checks.>
```

## 4. Fixed `README.md` Format

All repository root and sub-package `README.md` files MUST follow this large-project open-source format (preserving any build-consumed YAML frontmatter verbatim above `<div align="center">`):

### 4.1 Repository Root `README.md` Section Order

1. **Centered Hero (`<div align="center">`)**: Project logo, `# <Project>`, bold one-line positioning statement, flat-square badges (`Crates.io`, `Docs.rs`, `CI`, `Edition`, `License`), and human-only quick-navigation links, closed with `---`.
2. **`## Overview`**: Crisp 1-paragraph summary plus optional compact Mermaid architecture diagram.
3. **`## Features`**: Scannable table or concise bullets of user-facing capabilities (no dense internal symbol walls).
4. **`## Quick Start`**: Installation command plus a minimal runnable example and verification step.
5. **`## Workspace Architecture`**: Table(s) linking every sub-package `README.md` with its path and single-line responsibility.
6. **`## Benchmarks`** *(optional)*: Verified benchmark highlights table linking to the canonical report or CI workflow.
7. **`## Documentation`**: Human-facing guides, API references, and examples (zero AI governance links).
8. **`## Contributing`**: Short human-facing PR expectations and format/lint/test commands.
9. **`## License`** & **`## Contact`**: Workspace `LICENSE` link and maintainer contact.

### 4.2 Sub-Package / Crate `README.md` Section Order

1. **Centered Hero (`<div align="center">`)**: Project logo (`height="120"`), `# <crate-name>`, bold one-line crate role, flat-square badges (`Crates.io`, `Docs.rs`, `CI`, `Edition`, `License`), and `[Workspace Overview](<rel>/README.md) · [API Docs](...)`, closed with `---`.
2. **`## Overview`**: 1–2 concise sentences stating the crate's scope and workspace role (never copy-paste unrelated plugin boilerplate).
3. **`## Features`**: 3–6 scannable bullets covering user-facing capabilities and key public modules.
4. **`## Installation`**: `cargo add <crate>` (or `cargo install <crate>` for CLI binaries).
5. **`## Usage`**: Minimal, accurate usage snippet or CLI commands.
6. **`## Verification`**: Crate-scoped format, clippy, and test commands from the workspace root.
7. **`## License`** & **`## Contact`**: Workspace `LICENSE` link and maintainer contact.

## 5. Verification & Delivery

- **In `~/.agents`**: Run the structural audit, reconcile the skill lock file cleanly (`--check` passes with zero drift), verify pure-English text, and commit + direct-push ONLY reviewed paths to `master` per `~/.agents/skills/git-standards` (never open a PR for `~/.agents`).
- **In Project Repositories**: Verify zero sub-package `AGENTS.md` files (unless requested), zero `SKILL.md` filenames or external `.agents` script paths in `AGENTS.md` or across skills, strict root/sub-package `README.md` section compliance with zero AI/agent/skill governance mentions, pure-English compliance, and zero diffs under the repository formatter before committing.
- **Source-Fact Synchronization**: When auditing factual claims against source repositories, combine this standard with `~/.agents/skills/agent-skills-source-sync`.
