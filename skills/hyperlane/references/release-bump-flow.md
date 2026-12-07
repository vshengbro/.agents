# Release bump flow

> Source baseline: Hyperlane `23.5.0` / `7d8939e4dbab079f97e99c7c1957ccedc1180a12`.

## Invariant

The workspace has **49 packages / 49 workspace members**, including **40 plugin crates**, all sharing one `[workspace.package].version`.

```bash
cargo metadata --no-deps --format-version 1 \
  | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d["packages"]), len(d["workspace_members"])); print(sorted({p["version"] for p in d["packages"]}))'
```

Expected at this baseline: `49 49` and `['23.5.0']`.

The root `hyperlane` package is a workspace member too. `hyperlane-performance` is an ordinary publishable member; there is no second workspace or second `Cargo.lock`.

## Manual bump

Change only the root workspace version line; do not hand-edit member manifests or the internal path-dependency pins.

```bash
cd /path/to/hyperlane
NEW_VER="23.6.0"
OLD_VER="23.5.0"

# Edit only [workspace.package].version in root Cargo.toml.
git diff --stat
git diff
# Expected: Cargo.toml | 2 +-, exactly the workspace version line.

git add Cargo.toml
git commit -m "chore: bump version to $NEW_VER"
```

The path dependencies are caret requirements. A `23.x` minor bump remains compatible until CI synchronizes the pins; a `24.0.0` bump does not. See [caret bumps](minor-bump-ci-red-by-design.md).

## What CI does on `master`

The `publish` job's **Sync workspace dependency references** step:

1. Runs `crate sync` to align member versions and internal path-dependency pins.
2. Runs `crate fmt`.
3. Runs `./target/release/hyperlane fmt`.
4. If the tree changed, commits and pushes with:

```text
chore: sync workspace member deps and apply crate fmt and hyperlane fmt
```

5. Runs `crate fmt` and `./target/release/hyperlane fmt` again; if that second pass changes the tree, amends the sync commit.
6. Re-runs `crate fmt --check` and `./target/release/hyperlane fmt --check`, then reads the root version to derive `vX.Y.Z`.
7. Runs `crate publish`.

There is no separate `sync_workspace_version` job. Workflow jobs are `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release`. `publish` requires `coverage` to succeed; the coverage job enforces 100% full and incremental line/branch thresholds through `crate coverage`.

## `PACKAGES` is release-note input

The release job's 49-entry `PACKAGES` array generates the crates.io/docs.rs table in GitHub Release notes. It is **not** the ordering input for `crate publish`; publishing resolves the workspace dependency graph and skips any `publish = false` package. No baseline package sets `publish = false`.

## Recovery if the auto-sync commit is missing

Use the same tools as CI, not a member-file `sed` loop:

```bash
cd /path/to/hyperlane
crate sync
crate fmt
./target/release/hyperlane fmt

cargo metadata --no-deps --format-version 1 \
  | python3 -c 'import json,sys; print(sorted({p["version"] for p in json.load(sys.stdin)["packages"]}))'

git add -u
git commit -m "chore: sync workspace member deps and apply crate fmt and hyperlane fmt"
git push origin master
```

Verify the remote commit and tag after the push. Downstream repository cascades are external policy and are not established by this source tree.
