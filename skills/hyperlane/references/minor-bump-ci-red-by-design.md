# A bump that leaves the old caret range is red by design

> Source baseline: Hyperlane `23.4.1` / `c112428af5fa118623a285ec4d723a4e20e322e5`.

The internal path dependencies in root `Cargo.toml` use caret requirements such as `version = "23.4.1"`. Cargo semver treats that as `>=23.4.1, <24.0.0`.

| root version bump | before `crate sync` | reason |
|---|---|---|
| `23.4.1` → `23.4.2` | resolves | inside `^23.4.1` |
| `23.4.1` → `23.5.0` | resolves | still inside `^23.4.1` |
| `23.4.1` → `24.0.0` | fails version resolution | outside `^23.4.1` until pins are synchronized |

The table follows Cargo semver for the current root requirement.

## Why a major bump can be red locally

After only the root workspace version changes, member path requirements still name the old range. Cargo then reports a version-selection error before compilation, for example:

```text
failed to select a version for the requirement `http-compress = "^23.4.1"`
```

The PR diff is one line in root `Cargo.toml`. Do not "fix" application code or hand-edit every member manifest; the `master` publish job runs `crate sync` after merge.

## Designed-in red versus a real failure

| Signal | Designed-in caret failure | Real problem |
|---|---|---|
| Failing jobs | resolution-dependent checks fail together | usually one job or test target |
| Lifetime | seconds, before compilation | compilation or test execution |
| Error | `failed to select a version` | concrete compile/test error |
| Diff | root version line only | code or configuration changes |

A green run only proves the new version stayed inside the old caret range; it does not prove the bump was a patch.

## Merge and verify

Follow the repository's branch-protection policy. After merge, verify that the auto-sync commit appears with:

```text
chore: sync workspace member deps and apply crate fmt and hyperlane fmt
```

Then confirm every package version with `cargo metadata` and confirm the expected tag/release. The Hyperlane workflow has no wasm32 job and no post-publish curl verification step; do not import those claims from other repositories.
