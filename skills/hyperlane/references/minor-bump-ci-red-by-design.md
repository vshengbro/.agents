# A bump that leaves the old caret range is red by design

> Source baseline: Hyperlane `23.9.0` / `6f66ad8dc963383ec3202a94f6ad29fef459d6ba`.

The internal path dependencies in root `Cargo.toml` use caret requirements such as `version = "23.9.0"`. Cargo semver treats that as `>=23.9.0, <24.0.0`.

| root version bump | before `crate sync` | reason |
|---|---|---|
| `23.9.0` → `23.9.1` | resolves | inside `^23.9.0` |
| `23.9.0` → `23.10.0` | resolves | still inside `^23.9.0` |
| `23.9.0` → `24.0.0` | fails version resolution | outside `^23.9.0` until pins are synchronized |

The table follows Cargo semver for the current root requirement.

## Why a major bump can be red locally

After only the root workspace version changes, member path requirements still name the old range. Cargo then reports a version-selection error before compilation, for example:

```text
failed to select a version for the requirement `http-compress = "^23.9.0"`
```

The table diagnoses a **temporary root-only** bump; it is not the prescribed release preparation. `AGENTS.md` requires the root version and internal pins to move together before merge. Do not "fix" application code or hand-edit every member manifest; update the root dependency pins and run `crate sync`. The `master` publish job runs `crate sync` again as an idempotent safety net.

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

Then confirm every package version with `cargo metadata --locked --no-deps --format-version 1`, require no `Cargo.lock` diff, and confirm the expected tag/release. The Hyperlane workflow has no wasm32 job and no post-publish curl verification step; do not import those claims from other repositories.
