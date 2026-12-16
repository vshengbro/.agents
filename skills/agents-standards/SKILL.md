---
name: agents-standards
description: "Use when creating, updating, or auditing AGENTS.md, ~/.agents skills, or human-facing READMEs to enforce fixed templates, global skill refs, and concise architecture-only rules. Excludes runtime coding or source-fact auditing."
license: MIT
---

# `AGENTS.md`, Skill, and `README.md` Standards

## Index

§1 Mandatory Rules · §2 Fixed `AGENTS.md` Format · §3 Fixed `SKILL.md` Format · §4 Fixed `README.md` Format · §5 Verification & Delivery

## 1. Mandatory Rules

1. **Root-Only `AGENTS.md` & Centralized Global Skills**: Maintain a single root `AGENTS.md` per repository (never per-crate `AGENTS.md` files unless explicitly requested). Store all skills centrally under `~/.agents/skills/<name>` — project repositories MUST NOT maintain duplicate repo-local `.agents/skills/` directories.
2. **Concise Architecture & Standards Only (Zero Implementation Details)**: Both `AGENTS.md` (`<= 90` lines) and `SKILL.md` (`<= 120` lines) MUST contain ONLY high-level project architecture, timeless engineering standards, governance boundaries, and verification gates. Strictly forbid internal struct/constant/helper names, pixel/byte tuning numbers, shader or strategy lists, route/component/plugin inventories, and changelogs.
3. **Standardized Directory & Document Path References**: Reference skills exclusively by global directory path (`~/.agents/skills/<name>`). NEVER write repo-local `.agents/skills/`, full `SKILL.md` filenames, or internal `.agents` script paths inside `AGENTS.md` or across skills. Reference repository paths using canonical workspace-relative paths (`Cargo.toml`, `core/`, `README.md`).
4. **Explicit Skill Creation Only**: Never create a new skill unprompted; consolidate project rules into existing `~/.agents/skills/<name>` directories unless the user explicitly asks to add a new skill.
5. **Pure English & Clean Tree**: Author `AGENTS.md`, `SKILL.md`, and project `README.md` files in pure English unless explicitly requested otherwise. Never leave temporary files, caches, or `__pycache__` inside `~/.agents`.
6. **Human-Facing Documentation Boundary**: Keep human-facing documentation (`README.md`, crate `README.md`, guides, and docs sites) strictly free of AI/agent governance (`AGENTS.md`, `.agents/`, skills, prompt instructions, or agent workflows).

## 2. Fixed `AGENTS.md` Format

Every repository `AGENTS.md` MUST follow this exact three-section skeleton:

```markdown
# AGENTS.md — <Project> Architecture & Standards

<One-sentence governance scope statement.>

---

## 1. Project Architecture

<One-paragraph architecture summary and target platforms.>

- **Root-Cause Redesign Over Patchwork**: Fix architectural flaws at their source rather than layering workarounds.

| Crate / Module | Path        | Architectural Responsibility   |
| :------------- | :---------- | :----------------------------- |
| `<name>`       | `<relpath>` | <Single-line boundary summary> |

---

## 2. Core Engineering Standards

### 2.1 <Primary Domain Standards>

- **<Rule Name>**: <Concise, timeless rule without low-level internals.>

### 2.2 <Quality, Rendering & Hygiene Standards>

- **<Rule Name>**: <Concise, timeless rule referencing `~/.agents/skills/<name>` when applicable.>

---

## 3. Governance, Skills & Verification

Keep human-facing `README.md` and user docs strictly free of AI/agent governance, and apply required global skills under `~/.agents/skills/`:

| Skill    | Directory                | Domain                    |
| :------- | :----------------------- | :------------------------ |
| `<name>` | `~/.agents/skills/<name>` | <Concise domain summary> |

### Mandatory Pre-Merge Gate Sequence

1. **README & Benchmark Freshness**: Before every commit, update all root and sub-package `README.md` code examples to the latest syntax, keep content current, and re-run release benchmarks to refresh any published performance figures.
2. **Formatting**: Workspace formatter check commands.
3. **Static Analysis & Tests**: Workspace lint/test commands plus required `~/.agents/skills/<name>` gates.
4. **Version Bump & PR Delivery**: Version bump scope and delivery skill directories.
```

## 3. Fixed `SKILL.md` Format

Every skill under `~/.agents/skills/<kebab-case-name>/` MUST obey these contracts:

- **Frontmatter**: Require ONLY `name` (exact folder match, lowercase kebab-case), `description` (`<= 240` chars, `<= 60` words, starting with `"Use when ..."`, stating `"Excludes ..."`), and `license: MIT`.
- **Concise Scope**: Keep `SKILL.md` `<= 120` lines, limited strictly to architecture, engineering standards, governance boundaries, and verification commands (zero project implementation trivia).
- **Exact Entry Skeleton**:

```markdown
---
name: <kebab-case-name>
description: "Use when <concrete trigger intent>. Excludes <adjacent out-of-scope tasks>."
license: MIT
---

# <Skill Title>

## Index

§1 Mandatory Rules · §2 Project Architecture & Standards · §3 Verification & Delivery

## 1. Mandatory Rules

- **<Invariant>**: <Concise, verifiable standard.>

## 2. Project Architecture & Standards

<High-level architecture boundaries and timeless standards.>

## 3. Verification & Delivery

- <Deterministic formatting, verification, and delivery gates.>
```

## 4. Fixed `README.md` Format

All repository root and sub-package `README.md` files MUST follow this large-project open-source format (preserving any build-consumed YAML frontmatter verbatim above `<div align="center">`; NEVER include a `## Features` section):

### 4.1 Repository Root `README.md` Section Order

1. **Centered Hero (`<div align="center">`)**: Project logo (`height="140"`), `# <Project>`, bold one-line positioning statement, flat-square badges (`Crates.io`, `Docs.rs`, `CI`, `Edition`, `License`), and human-only quick-navigation links, closed with `---`.
2. **`## Overview`**: Crisp 1-paragraph summary plus optional compact Mermaid architecture diagram.
3. **`## Quick Start`**: Installation command plus a minimal runnable example and verification step.
4. **`## Workspace Architecture`**: Table(s) linking every sub-package `README.md` with its canonical path and single-line responsibility.
5. **`## Benchmarks`** *(optional)*: Verified benchmark highlights table linking to the canonical report or CI workflow.
6. **`## Documentation`**: Human-facing guides, API references, and examples (zero AI governance links).
7. **`## Contributing`**: Contains ONLY the repository's pull request submission URL (`https://github.com/<org>/<repo>/pulls`).
8. **`## License`** & **`## Contact`**: Workspace `LICENSE` link and maintainer contact.

### 4.2 Sub-Package / Crate `README.md` Section Order

1. **Centered Hero (`<div align="center">`)**: Project logo (`height="120"`), `# <crate-name>`, bold one-line crate role, flat-square badges (`Crates.io`, `Docs.rs`, `CI`, `Edition`, `License`), and `[Workspace Overview](<rel>/README.md) · [API Docs](...)`, closed with `---`.
2. **`## Overview`**: 1–2 concise sentences stating the crate's scope and workspace role.
3. **`## Installation`**: `cargo add <crate>` (or `cargo install <crate>` for CLI binaries).
4. **`## Usage`**: Minimal, accurate usage snippet or CLI commands.
5. **`## Verification`**: Crate-scoped format, clippy, and test commands from the workspace root.
6. **`## License`** & **`## Contact`**: Workspace `LICENSE` link and maintainer contact.

## 5. Verification & Delivery

- **In `~/.agents`**: Run the structural audit, reconcile `.skill-lock.json` (`--check` passes with zero drift), verify pure-English text, and commit + direct-push ONLY reviewed paths to `master` per `~/.agents/skills/git-standards` (never open a PR for `~/.agents`).
- **In Project Repositories**: Verify zero sub-package `AGENTS.md` files, zero repo-local `.agents/` skill directories, standardized `~/.agents/skills/<name>` directory references in `AGENTS.md`, crates.io `Cargo.toml` `exclude` coverage for `AGENTS.md` and non-code tooling/governance files, strict root/sub-package `README.md` compliance (no `## Features`, PR-URL-only `## Contributing`, zero AI governance mentions), pure-English text, and zero diffs under the repository formatter.
- **Source-Fact, README Syntax & Performance Data Synchronization**: Before every commit, verify version baselines, workspace crate/module paths, CLI flags, and public API names directly against the checked-out repository source; update root and sub-package `README.md` code examples, user docs, rustdoc examples, and `~/.agents/skills/<name>` references so zero stale syntax remains; and whenever a `README.md` or benchmark report publishes performance data, re-run the release benchmark suite and refresh all reported performance figures from the latest verified run.
