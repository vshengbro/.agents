# Workspace, verification, release, and Tier 1 cascade evidence

## Source baseline

- Repository: `crates-dev/ctares`.
- Audited HEAD: `126b0ad74910479d4e4ba2dd3a8f30784aed115f`.
- Workspace version: `11.7.0`; edition `2024`; resolver `2` (`Cargo.toml:1-6,22-24`).
- The root is virtual: `[workspace.package]` and `[workspace]` exist, but no root `[package]`.
- Root package metadata is version `11.7.0`, edition `2024`, and license `MIT`. Local `[workspace.dependencies]` entries are `system-time`, `color-output`, `lombok-macros`, `stripe-pay-core`, and `recoverable-spawn`, each with a local path and version `11.7.0` (`Cargo.toml:1-6,63-68`).
- `cargo metadata --no-deps --format-version 1 --locked --offline` reports **36 workspace members**, all at version `11.7.0`.
- CI and the pre-commit hook export `CARGO_INCREMENTAL=0`; `dev`, `release`, `coverage`, `test`, and `bench` profiles set `incremental = false` (`Cargo.toml:91-140`).

## Workspace members, order, and package names

Preserve the exact root `[workspace.members]` order (`Cargo.toml:24-61`):

| # | Member path | Package name |
| ---: | --- | --- |
| 1 | `bin-encode-decode` | `bin-encode-decode` |
| 2 | `chinese-identification-card` | `chinese-identification-card` |
| 3 | `clonelicious` | `clonelicious` |
| 4 | `compare-version` | `compare_version` |
| 5 | `future-fn` | `future-fn` |
| 6 | `instrument-level` | `instrument-level` |
| 7 | `lombok-macros` | `lombok-macros` |
| 8 | `jwt-service` | `jwt-service` |
| 9 | `recoverable-spawn` | `recoverable-spawn` |
| 10 | `std-macro-extensions` | `std-macro-extensions` |
| 11 | `tcp-request` | `tcp-request` |
| 12 | `tcplane` | `tcplane` |
| 13 | `udp` | `udp` |
| 14 | `udp-request` | `udp-request` |
| 15 | `chunkify` | `chunkify` |
| 16 | `recoverable-thread-pool` | `recoverable-thread-pool` |
| 17 | `system-time` | `system-time` |
| 18 | `color-output` | `color-output` |
| 19 | `crate-cli` | `crate-cli` |
| 20 | `color-log` | `color-log` |
| 21 | `tokio-broadcast` | `tokio-broadcast` |
| 22 | `stripe-pay-core` | `stripe-pay-core` |
| 23 | `stripe-pay-server` | `stripe-pay-server` |
| 24 | `stripe-pay-client` | `stripe-pay-client` |
| 25 | `atomic-circuit-breaker` | `atomic-circuit-breaker` |
| 26 | `cidr-radix` | `cidr-radix` |
| 27 | `token-bucket` | `token-bucket` |
| 28 | `atomic-snowflake` | `atomic-snowflake` |
| 29 | `wildcard-glob` | `wildcard-glob` |
| 30 | `ketama-hash-ring` | `ketama-hash-ring` |
| 31 | `bloom-bitset` | `bloom-bitset` |
| 32 | `jitter-backoff` | `jitter-backoff` |
| 33 | `utc-cron-expr` | `utc-cron-expr` |
| 34 | `dotenv-typed` | `dotenv-typed` |
| 35 | `hmac-sha256-sign` | `hmac-sha256-sign` |
| 36 | `raw-ptr-cast` | `raw-ptr-cast` |

The path `compare-version` has package name `compare_version`; preserve the path spelling in `[workspace.members]`. Root `README.md:23,126` and `AGENTS.md:9,20` independently account for 36 crates and include `raw-ptr-cast`. A comment in `crate-cli/src/publish/fn.rs:339` still mentions "24 crates"; runtime publishing uses the current member list.

Actual workspace-local dependency edges reported by `cargo metadata`:

```text
jwt-service -> lombok-macros
tcp-request -> lombok-macros
tcplane -> lombok-macros
udp -> lombok-macros
udp-request -> lombok-macros
chunkify -> lombok-macros
recoverable-thread-pool -> lombok-macros
recoverable-thread-pool -> recoverable-spawn
color-output -> lombok-macros
color-output -> system-time
crate-cli -> color-output
crate-cli -> lombok-macros
color-log -> lombok-macros
color-log -> system-time
stripe-pay-core -> lombok-macros
stripe-pay-server -> lombok-macros
stripe-pay-server -> stripe-pay-core
stripe-pay-client -> lombok-macros
stripe-pay-client -> stripe-pay-core
```

`resolve_publish_order` uses literal member declaration order and has only limited `*` handling: it scans the pattern's parent directory for immediate subdirectories containing `Cargo.toml`, sorted by path. It validates top-level local `[dependencies]`/`[build-dependencies]` and versioned `[dev-dependencies]` only, ignoring `target.*` sections and path-only dev-dependencies, and positions a root package when member dependencies require it. The current virtual root has no root package.

## `raw-ptr-cast` public API

- Package/path: `raw-ptr-cast`; version inherits `11.7.0`; no dependencies (`raw-ptr-cast/Cargo.toml:1-12`, `cargo metadata`).
- Role: zero-dependency, zero-cost raw pointer/address conversions, FFI casts, inline pinned storage, stack buffers, and `Vec<u8>` spare-capacity writing.
- `src/lib.rs:6-13` re-exports six public structs from private modules: `RawAddr`, `RawPtr<T>`, `StackBuf<T, N>`, `InlineStorage<WORDS>`, `InlineDropGuard<T>`, and `VecSpareWriter<'a>`. The source contains 24 public free functions in `src/addr/fn.rs` and `src/cast/fn.rs`; generated or trait methods are additional API.
- Fields are crate-private. `RawPtr<T>` is `Copy`, `Clone`, `Debug`, `PartialEq`, `Eq`, and `Hash`; equality and hashing use the numeric address. `RawAddr` implements `From<RawAddr> for usize` and `From<usize> for RawAddr`.

| Type | Public methods / constructors |
| --- | --- |
| `RawAddr` | `new`, `from_ref`, `from_mut`, `from_ptr`, `from_mut_ptr`, `from_arc`, `as_usize`, `is_null`, `is_aligned_for`, `as_const_ptr`, `as_mut_ptr`, `as_ref`, `as_mut`, `try_as_ref`, `try_as_mut`, `clone_value` |
| `RawPtr<T>` | `null`, `from_ptr`, `from_ref`, `from_mut`, `from_addr`, `addr`, `is_null`, `is_aligned`, `as_ptr`, `as_mut_ptr`, `cast`, `as_ref`, `as_mut`, `try_as_ref`, `try_as_mut`, `write`, `read_unaligned`, `write_unaligned`, `drop_in_place` |
| `StackBuf<T, N>` | `new`, `len`, `is_empty`, `capacity`, `try_push`, `try_extend_from_slice`, `as_slice`, `as_mut_slice`, `as_uninit_slice_mut`, `spare_capacity_mut`, `set_len`, `truncate`, `clear`; implements `Default` and `Drop` |
| `InlineStorage<WORDS>` | `uninit`, `capacity_bytes`, `fits`, `as_mut_bytes_ptr`, `fits_in_bytes`, `write_in_place`, `poll_in_place`, `drop_in_place` |
| `InlineDropGuard<T>` | `new`, `as_ptr`, `disarm`; implements `Drop` |
| `VecSpareWriter<'a>` | `with_reserved`, `try_write_byte`, `try_write_bytes`, `write_byte_unchecked`, `write_bytes_unchecked`, `written`, `finish`; implements `Drop` |

Public free functions:

- Address/reference helpers: `addr_from_ref`, `addr_from_mut`, `addr_from_arc`, `ref_from_addr`, `mut_from_addr`, `try_ref_from_addr`, `try_mut_from_addr`, `clone_from_addr`, `extend_lifetime`, `extend_lifetime_mut`, `extend_lifetime_mut_from_ref`.
- Cast/byte helpers: `read_cast`, `as_c_void_ptr`, `as_c_void_mut_ptr`, `cast_const_ptr`, `cast_mut_ptr`, `read_unaligned_at`, `write_unaligned_at`, `read_le_u32_unaligned`, `read_le_u64_unaligned`, `ptr_byte_offset`, `uninit_slice_assume_init`, `uninit_slice_assume_init_mut`, `slice_as_uninit_mut`.

Safety and ownership constraints:

- Unchecked shared reconstruction requires non-null, aligned, valid memory for the full returned lifetime and no conflicting mutable aliases; mutable reconstruction requires exclusive accessibility for that lifetime. `try_as_ref`/`try_as_mut` and `try_*_from_addr` check only null and alignment; callers still guarantee validity, initialization, aliasing/exclusivity, and lifetime.
- `RawPtr::from_ref` creates a mutable raw pointer from a shared reference but grants no permission to mutate through it. Mutation still requires exclusive provenance.
- `read_cast` requires `size_of::<U>() <= size_of::<T>()` and a valid `U` bit pattern; the size check is only a debug assertion. `ptr_byte_offset` uses wrapping subtraction and does not enforce the documented same-allocation requirement.
- `InlineStorage::write_in_place` is unsafe. Callers must guarantee `Self::fits::<T>()` and that the slot holds no active undropped value; the fit check is only a debug assertion. Inline storage does not drop values automatically.
- `InlineDropGuard::new` is safe and accepts any `RawPtr<T>`, while `Drop` unconditionally calls `drop_in_place`. It does not enforce valid, initialized, exclusively owned, drop-once preconditions. Safe code can construct it from a null, dangling, shared, or already-owned pointer and trigger an invalid or double drop (UB). Do not endorse or use it as a safe drop guard; the source must be corrected before safe use.
- `StackBuf<T, N>` initializes elements on `try_push`, rejects overflow without losing the value, supports `Copy` slice extension, and drops only initialized elements. `set_len` is unsafe and only debug-asserts its bound; callers must initialize the entire new prefix.
- `VecSpareWriter` reserves capacity, provides checked and unchecked writes, and commits exactly the written byte count from `Drop`, including unwind. Checked byte/slice writes do not partially advance on failure.

### Compiled `raw-ptr-cast` usage

The exact example below was compiled and run with `cargo run -p raw-ptr-cast --example skill_usage_probe --offline` in a disposable `git archive` of the pinned HEAD. It is not a source-tree doctest.

```rust
use raw_ptr_cast::{InlineStorage, RawPtr, StackBuf, VecSpareWriter};

fn main() {
    let mut value: u64 = 42;
    let ptr: RawPtr<u64> = RawPtr::from_mut(&mut value);
    unsafe {
        *ptr.as_mut() = 99;
    }
    assert_eq!(value, 99);

    let mut stack: StackBuf<u8, 16> = StackBuf::new();
    assert!(stack.try_extend_from_slice(b"hello"));
    assert_eq!(stack.as_slice(), b"hello");

    let mut out: Vec<u8> = Vec::new();
    let mut writer: VecSpareWriter<'_> = VecSpareWriter::with_reserved(&mut out, 5);
    assert!(writer.try_write_bytes(b"world"));
    assert_eq!(writer.finish(), 5);
    assert_eq!(out, b"world");

    let mut storage: InlineStorage<2> = InlineStorage::uninit();
    let stored: RawPtr<u64> = unsafe { storage.write_in_place(7_u64) };
    assert_eq!(unsafe { *stored.as_ref() }, 7);
    unsafe {
        InlineStorage::<2>::drop_in_place::<u64>(storage.as_mut_bytes_ptr());
    }
}
```

Nine integration tests cover address/lifetime helpers, null and misalignment checks, pointer traits and unaligned access, inline storage/drop guards, stack buffers, cast helpers, and checked/unchecked writers (`raw-ptr-cast/tests/`). Focused verification: `cargo test -p raw-ptr-cast --all-features`.

## Verification gates

`AGENTS.md:54-58` defines the documented mandatory pre-merge sequence:

1. Run `cargo run -p crate-cli -- fmt` twice.
2. Require `cargo run -p crate-cli -- fmt --check` and `cargo fmt --all -- --check` to pass.
3. Pass `cargo clippy --workspace --all-features --all-targets -- -D warnings`, `cargo test --workspace --all-features`, `cargo check --release --workspace --all-features`, `python3 ~/.agents/skills/rust-standards/scripts/rust_pre_commit.py .`, and the mandatory `~/.agents/skills/unit-testing-standards` gates. Add `<crate>/tests/` behavior tests first for new behavior and never weaken expectations to obtain green.
4. Pass `cargo run --release -p crate-cli -- coverage --line-threshold 100 --branch-threshold 100 --inc-line-threshold 100 --inc-branch-threshold 100 --base-ref origin/master --show-missed`.
5. Bump `[workspace.package].version`, run `cargo run -p crate-cli -- sync`, verify docs, and merge via PR before cascading downstream upgrades.

Automated enforcement differs from the documented policy at this baseline:

- `.githooks/pre-commit:124-136` prints "100% full & incremental" but invokes `--line-threshold 98 --branch-threshold 98 --inc-line-threshold 100 --inc-branch-threshold 100`.
- `.github/workflows/rust.yml:129-136` uses the same 98% full and 100% incremental thresholds.
- Use the stricter documented 100% command locally; record the 98/98/100/100 automated gate when diagnosing CI or hook behavior.

The repository hook `.githooks/pre-commit`:

- builds release `crate-cli` (`.githooks/pre-commit:25-28`);
- runs double `crate fmt` and auto-stages newly modified tracked files, not untracked files (`:50-72`);
- invokes staged Rust/TOML gates unless the global pre-commit wrapper is active (`:75-104`);
- runs both formatting checks, Clippy with `-D warnings`, workspace tests, the automated coverage gate, and the release workspace check (`:106-139`).

Never bypass it.

### Commit-message hook

`.githooks/commit-msg` requires a message file and prefers the global `verify_english_only.py` verifier. Its self-contained fallback:

- strips comment lines and trailing blank lines, then rejects an empty message;
- requires a Conventional Commit subject using `feat`, `fix`, `refactor`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, or `revert`, with optional lowercase scope and optional `!`;
- requires `: ` followed by a lowercase letter or digit, a maximum subject length of 72 characters, and no trailing period;
- rejects any non-ASCII character on every non-comment line, not only the subject.

## CI and release workflow

`.github/workflows/rust.yml` has jobs `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release`:

- Formatting: `cargo fmt --all -- --check`, then `cargo run -p crate-cli -- fmt --check` (`rust.yml:72-75`).
- Tests: `cargo test --workspace --all-features -- --nocapture` (`:90-91`).
- Coverage: release `crate-cli`, nightly `llvm-tools-preview`, `cargo-llvm-cov`, 98% full line/branch thresholds, and 100% incremental line/branch thresholds; base ref is the PR base or `HEAD~1`/`HEAD` for pushes (`:93-143`).
- Clippy: `cargo clippy --workspace --all-features --all-targets -- -D warnings` (`:145-160`).
- Release build: `cargo check --release --workspace --all-features` (`:162-176`).
- Publish runs only on `master` pushes after all gates pass. It runs `crate sync`, `crate fmt` twice, commits/pushes any resulting tracked changes, rechecks formatting and a clean tree, then runs `crate publish` (`:178-253`).
- Release waits for publish, creates or updates tag `v<version>`, builds a source archive, and creates or updates the GitHub release (`:255-379`).
- The workflow cache uses SHA-pinned `actions/cache` v4 (`rust.yml:30`).

Supporting global scripts are `~/.agents/skills/rust-standards/scripts/rust_pre_commit.py`, `~/.agents/skills/rust-standards/scripts/staged_file_gate.py`, `~/.agents/skills/rust-standards/scripts/verify_dep_order.py`, and `~/.agents/skills/git-standards/scripts/verify_english_only.py`.

## Release behavior

| Operation | Exact behavior at this baseline |
| --- | --- |
| `bump`: shared-version workspace | Bumps only `[workspace.package].version`; run `sync` afterward. |
| `bump`: heterogeneous virtual workspace | Bumps only members with literal string `[package].version` fields, skipping inherited-version members. Rewrites only existing `version` fields on local path dependencies whose targets were bumped; it does not add missing dependency version fields. |
| `bump`: single crate | Bumps `[package].version`. |
| `sync` | Aligns existing `[workspace.dependencies]` aliases and versions with member package names/versions and does not add missing entries. Version precedence is `workspace.package.version`, then root `package.version`, then each member's literal `package.version`. Member paths must exist literally; no-op runs do not write. |
| `publish` | Runs `sync` first, so it currently requires literal member paths; glob strings normally fail with `MemberManifestMissing`. Order resolution has only limited parent-directory scanning for `*`. Validation covers top-level local dependencies/build-dependencies and versioned dev-dependencies only, ignoring `target.*` sections and path-only dev-dependencies. It skips `publish = false`, retries per package, and returns `Vec<PublishResult>`; already-published versions count as success. |

- Non-rate-limit retry backoff is `2_u64.saturating_pow(attempt)` seconds. Registry rate-limit waits are separate, capped at 24 per package, and included in `PublishResult::retries` (`crate-cli/src/publish/fn.rs:486-528`).
- Package publication uses `cargo publish --allow-dirty --no-verify`, so the preceding gates are the verification barrier.
- A release is not fully delivered until `setup`, `check`, `tests`, `coverage`, `clippy`, `build`, `publish`, and `release` are green and the expected version is live on `crates.io`.

## Tier 1 downstream cascade

The authoritative downstream sources at this sync baseline are:

| Consumer | Source HEAD | Version | Direct ctares dependencies |
| --- | --- | --- | --- |
| `hyperlane` | `6f66ad8dc963383ec3202a94f6ad29fef459d6ba` | `23.9.0` | `crate-cli`, `color-output`, `lombok-macros`, `tokio-broadcast`, and `raw-ptr-cast` at `11.7.0` |
| `euv` | `f8131536bac6eff5b69c0d9d7957711681d58506` | `0.73.13` | `crate-cli`, `lombok-macros`, and `raw-ptr-cast` at `11.7.0`; `hyperlane` and `hyperlane-plugin-sse` at `23.9.0` |

Evidence:

- `hyperlane/Cargo.toml:14-15` gives version `23.9.0`; `:112`, `:118`, `:120`, `:122`, and `:124` pin the five direct ctares crates to `11.7.0`.
- `raw-ptr-cast` is a direct dependency of Hyperlane members including `core/Cargo.toml:29`, `type/Cargo.toml:24`, `compress/Cargo.toml:19`, and the `audit`, `auth`, and `rpc` plugins.
- `euv/Cargo.toml:14-15` gives version `0.73.13`; `:66`, `:70`, and `:71` pin `crate-cli`, `raw-ptr-cast`, and `lombok-macros` to `11.7.0`.
- `euv/core/Cargo.toml:26` consumes the workspace `raw-ptr-cast` dependency directly.
- `euv/cli/Cargo.toml:22-24` enables `hyperlane` and `hyperlane-plugin-sse` through the default `update-server` feature; `:36-37` marks both dependencies optional. `euv/Cargo.toml:67,74` pins both to `23.9.0`.

Both Tier 1 consumers already align with ctares `11.7.0`, so no catch-up upgrade is pending at this baseline. For the next shared ctares release, preserve this order:

1. Publish and verify the intended ctares shared version.
2. Upgrade and publish `hyperlane` against the new ctares crates.
3. Upgrade and publish `euv` against both the new ctares crates and the upgraded `hyperlane` crates.

The available authoritative sources do not contain manifests for `hyperlane-quick-start`, `commerce-suite`, or `web-frameworks`. Resolve later-tier consumers and ordering from their current manifests before cascading.

## Current source-documentation mismatches

- `crate-cli/README.md:56` says arguments after `--` are forwarded directly to `cargo llvm-cov`; they go to `CoverageOptions::test_args` and then after the separator to test binaries.
- `crate-cli/src/publish/fn.rs:339` mentions "24 crates"; the current workspace has 36 members.
- Coverage help describes `--target-dir` as forwarded; implementation sets `CARGO_TARGET_DIR` and `CARGO_LLVM_COV_TARGET_DIR` instead.
- Help says `sync` aligns to `workspace.package.version`; actual precedence is `workspace.package.version`, then root `package.version`, then each member's literal `package.version`. Heterogeneous bump skips inherited-version members and rewrites only existing `version` fields on local path dependencies.
- `AGENTS.md:37,57` and the pre-commit echo request 100% full coverage, while the actual hook and CI use 98% full line/branch thresholds and 100% incremental thresholds.

## Source evidence index

- Workspace shape and order: `Cargo.toml:1-6,22-61`; `AGENTS.md:9,20,28-38`; `README.md:23,126`.
- New crate: `raw-ptr-cast/Cargo.toml`; `raw-ptr-cast/src/lib.rs`; `raw-ptr-cast/src/{addr,cast,inline,pointer,stack,writer}/`; `raw-ptr-cast/tests/`.
- Public CLI surface: `crate-cli/Cargo.toml:14-16`; `crate-cli/src/lib.rs:7-28`.
- Mandatory local gates: `AGENTS.md:54-58`; `.githooks/pre-commit:25-139`.
- CI gates and publication: `.github/workflows/rust.yml:58-253`.
- GitHub release creation: `.github/workflows/rust.yml:255-379`.
- Publish ordering and retry: `crate-cli/src/publish/fn.rs:15-103,236-330,486-628`.
- Downstream pins: `hyperlane/Cargo.toml:112,118,120,122,124`; `euv/Cargo.toml:66-74`; `euv/core/Cargo.toml:26`; `euv/cli/Cargo.toml:22-24,34-38`.
