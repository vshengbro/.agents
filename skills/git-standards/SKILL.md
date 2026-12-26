---
name: git-standards
description: "Use when validating Git commits, author identity, hooks, repository initialization and default branches, direct-push vs PR routing, or creating, checking CI on, and merging GitHub pull requests. Excludes non-PR repo admin and auth setup."
license: MIT
---

# Git and GitHub Pull Request Standards

## Index

§1 Mandatory Rules · §2 Commit, Routing & PR Lifecycle · §3 Verification & Delivery

## 1. Mandatory Rules

1. **Pure-English Commits & PRs**: Write all commit subjects/bodies and PR titles/bodies strictly in English (including quoted text). Use Conventional Commits (`<type>(<scope>): <subject>` with `feat|fix|refactor|perf|docs|test|build|ci|chore|style|revert`, lowercase imperative, no trailing period or WIP label, `<= 72` chars including prefix) and wrap commit bodies manually at 72 columns preserving Markdown list indentation (never `textwrap.wrap`).
2. **Repository Delivery Route Precedence**: `~/.agents` ALWAYS commits and pushes directly to `master` (including scripts; never open a branch, fork, or PR for `~/.agents`). For other repositories, honor an explicit current-turn user instruction first, then repository release topology ([delivery-route-by-repo-topology.md](references/delivery-route-by-repo-topology.md)), then `classify_change.py --staged --json` (`0` = `DIRECT_PUSH`, `1` = `NEEDS_PR`, `2` = stop and diagnose; surface any mismatch explicitly).
3. **Master Default & CLI-Only Git/CI**: For every newly created repository, initialize and configure the default branch as `master` (`git init -b master`; set the hosting default branch through `gh`/API when created remotely). Perform all Git and CI operations through the command line (`git`, `gh`, `gh api`); never use a browser to inspect status, logs, checks, reruns, merges, or repository settings.
4. **Scoped Commits & Global Author Identity**: Stage only reviewed paths or index hunks (`git status --short`, `git diff --cached --check`, `git diff --cached --stat`), preserving unrelated dirty-tree edits via index-only staging ([dirty-tree-scoped-commits.md](references/dirty-tree-scoped-commits.md)). Commit exclusively with the global `user.name` / `user.email` config (never per-commit `-c user.*` or `GIT_AUTHOR_*` overrides; ask if unset).
5. **Mandatory Hooks & Local-First CI Discipline**: Never pass `--no-verify` or bypass installed `core.hooksPath` gates; prove hook changes with compliant and violating unit-test fixtures. When `.github/workflows/**` exists, finish implementation, formatting, lints, audits, and tests locally until green before pushing a single coherent commit rather than burning paid CI minutes on iterative fixups.
6. **Authorized PR Resolution, Async Exact-Head CI Goal Loop & Verified Merge**: Resolve live GitHub identity and repo permissions (`gh api user --jq .login`, `gh repo view --json nameWithOwner,defaultBranchRef,viewerPermission`): push feature branches directly with `WRITE`/`MAINTAIN`/`ADMIN` access (use a verified fork only without write access), check open/merged PRs for the exact head branch before creating a new PR, run an **asynchronous exact-head CI goal loop** bound to the **current `headRefOid`** ([ci-and-stale-prs.md](references/ci-and-stale-prs.md)), and merge ONLY with explicit user authorization (`--squash --match-head-commit <verified-sha> --delete-branch`, never administrative bypasses or unconfirmed `--auto` claims).

## 2. Commit, Routing & PR Lifecycle

### Commit Validation & Scoped Delivery

```bash
python3 ~/.agents/skills/git-standards/scripts/classify_change.py --staged --json
python3 ~/.agents/skills/git-standards/scripts/verify_english_only.py commit "$HOME/.hermes/cache/scratch/msg.txt" --repo .
python3 ~/.agents/skills/git-standards/scripts/verify_english_only.py pr "<title>" --body "$HOME/.hermes/cache/scratch/pr-body.md"
git add -- <reviewed-paths>
git diff --cached --check && git diff --cached --stat
git commit -F "$HOME/.hermes/cache/scratch/msg.txt"
```

- Re-run `verify_english_only.py` AFTER the final manual rewrap. Fetch before pushing and inspect divergence rather than resetting, force-pushing, or silently rebasing others' commits.

### Repository Initialization & CLI-Only Operations

```bash
git init -b master
gh repo create <owner>/<repo> --private --source . --remote origin
gh api -X PATCH repos/<owner>/<repo> -f default_branch=master
gh run list --repo <owner>/<repo> --branch master --limit 10
gh run view <run-id> --repo <owner>/<repo> --log-failed
```

### Pull Request Creation, Update, CI Check & Merge

```bash
git fetch origin
gh pr list --repo <owner>/<repo> --head <branch> --state open --json number,headRefOid,baseRefName,url
git push -u <authorized-remote> <branch>
gh pr create --repo <owner>/<repo> --base <default> --head <branch> \
  --title "<type>(<scope>): <subject>" --body-file "$HOME/.hermes/cache/scratch/pr-body.md"
gh pr view <number> --repo <owner>/<repo> --json state,headRefOid,baseRefName,title,body,url,changedFiles,statusCheckRollup
gh pr merge <number> --repo <owner>/<repo> --squash --match-head-commit <verified-sha> --delete-branch
```

- **PR Body Sections**: Use `--body-file` with English `## Summary`, `## Changes`, `## Verification` (actual commands and outcomes only), and `## Notes` (`Closes #N` when applicable). For forks, pass `--head <user>:<branch>`; never fall back from a rejected `--force-with-lease` to `--force`. Reconcile large diffs via `gh api --paginate --slurp repos/<owner>/<repo>/pulls/<number>/files?per_page=100`, and reply to inline review comments via the review-comment replies endpoint rather than top-level comments.
- **Async Exact-Head CI Goal Loop**: After pushing, record `headRefOid`, inspect CI asynchronously via CLI (`gh pr view` / `gh run list` / `gh run view --log-failed`) without busy-waiting or treating queued/stale runs as green, continue the next independent non-overlapping iteration while checks run, fold failures into the next iteration, fix root causes locally, and re-verify on the new `headRefOid`. Stop explicitly if blocked by missing credentials, external outages, unowned conflicts, or iteration caps ([ci-and-stale-prs.md](references/ci-and-stale-prs.md)).
- **Merge Gate**: Without user merge authorization, report the verified PR URL/state and stop. With authorization, re-read `state`, `headRefOid`, and `statusCheckRollup` immediately before merging; if `headRefOid` changed, invalidate prior verification.

### References & Templates

- Routing & dirty-tree staging: [delivery-route-by-repo-topology.md](references/delivery-route-by-repo-topology.md), [dirty-tree-scoped-commits.md](references/dirty-tree-scoped-commits.md)
- PR CI triage & API/network fallbacks: [ci-and-stale-prs.md](references/ci-and-stale-prs.md), [network-and-api-fallbacks.md](references/network-and-api-fallbacks.md)
- PR body templates: [pr-body-bugfix.md](templates/pr-body-bugfix.md), [pr-body-feature.md](templates/pr-body-feature.md)

## 3. Verification & Delivery

```bash
PYTHONDONTWRITEBYTECODE=1 python3 ~/.agents/skills/git-standards/scripts/classify_change.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 ~/.agents/skills/git-standards/scripts/style_blocks_test.py
```

- After any push or PR merge, read back the remote ref or merged PR (`state`, `mergeCommit`, `headRefOid`, and delivered tree blobs/deletions on the target branch) — command exit `0` alone is never delivery proof.
- Delete only the authorized, verified-merged head branch, keep scratch files outside `~/.agents`, and reclaim all task-owned temporary worktrees, processes, and browser tabs on every exit path.
