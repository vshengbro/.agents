# The hyperlane benchmarks harness

> Source baseline: Hyperlane `24.136.0` / `bd38be16d6f784abe60e2bce6087a4cc264bdd1c`.

Source: `benchmarks/` in the hyperlane workspace at the baseline above.

**Name the binary.** The package publishes four binaries, so `cargo run -p
hyperlane-benchmarks` cannot pick one and fails with an ambiguity error. Every
invocation needs `--bin hyperlane-benchmarks`. The CI workflow
(`.github/workflows/perf.yml`) invokes the binary by name.

## What it is, and what it is not

The harness is **one publishable crate**, `hyperlane-benchmarks`, and it is a
**member of the root workspace** — `cargo metadata --no-deps --format-version 1`
lists it among the 149 packages. It is not a separate workspace: there is no
second `Cargo.lock`, and a root `cargo test --workspace` builds and tests it.

The crate produces **four binaries** from one package:

| binary | what it is |
|---|---|
| `hyperlane-benchmarks` | the orchestrator, certificate generator and report renderer |
| `hyperlane-benchmarks-server` | the server under test, written against the public API only |
| `hyperlane-benchmarks-loadgen` | a closed-loop client that speaks every protocol of the matrix |
| `hyperlane-benchmarks-control` | a minimal server with no framework, one read and one write per request |

**The harness is Rust, not shell.** The orchestrator is the
`hyperlane-benchmarks` binary and the report renderer is Rust too; use the
commands below.

The control speaks the same protocol as the row it references. A control that
spoke HTTP/1.1 could not say what the machine allowed for HTTP/3, so the
control would be an incomparable number in every row but one. The control
binary's code does not use Hyperlane APIs, which keeps it an independent
reference even though it shares the `hyperlane-benchmarks` package with the
other binaries.

`hyperlane-benchmarks-server` depends on the framework through the **path**
`hyperlane = { workspace = true }`, so it measures the working tree, not a
published release.

## The five sub-commands

The orchestrator drives Docker, not cargo directly. The usage string in
`benchmarks/src/runner/const.rs` is
`usage: hyperlane-benchmarks <instrument|build|bench|report|certificates> ...`.

```sh
cargo fetch --locked
cargo fetch --manifest-path /path/to/baseline/Cargo.toml
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- instrument .
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- build candidate .
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- build baseline /path/to/baseline
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- bench candidate baseline
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- report
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- certificates benchmarks/certs
```

- `instrument <context>` — builds the load generator and control images and
  copies the harness into the build context.
- `build <variant> <context>` — the context holds the library tree and the
  harness. It builds `<prefix>-server:<variant>`, `<prefix>-loadgen:1.0` and
  `<prefix>-control:1.0` from `benchmarks/docker/Dockerfile.perf`.
- `bench <variant-a> <variant-b>` — runs both variants **at the same time**,
  each with its own load generator, over the same wall-clock window, and writes
  the raw rows to `<results>/raw.jsonl`.
- `report [path]` — renders the table and the verdict. Without an argument it
  reads `<results>/raw.jsonl`.
- `certificates <dir>` — generates the certificate material.

The runner creates the Docker network `hyperlane-perf` when it does not exist
(`ensure_network` inspects first, then creates). Every invocation then calls
`cleanup()`, which force-removes **all** containers matching `name=perf-`,
including containers started by other runs. It does not remove the network.
Ensure no unrelated container uses the `perf-` prefix, and remove the network
yourself when the task ends.

To measure a change against the committed state, build a second context from
the merge-base. The runner copies the harness into that context itself, so the
two images differ only in the library under test:

```sh
mkdir -p /tmp/hyperlane-perf-baseline
git archive "$(git merge-base origin/master HEAD)" | tar -x -C /tmp/hyperlane-perf-baseline
cargo fetch --locked
cargo fetch --manifest-path /tmp/hyperlane-perf-baseline/Cargo.toml
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- build baseline /tmp/hyperlane-perf-baseline
```

The Docker build is `--locked`: the tracked root `Cargo.lock` is authoritative for the candidate. An archived baseline may predate lock tracking, so its context can generate a lock with `cargo fetch --manifest-path ...`. For a comparison context, the runner copies the current lock and runs `cargo update --workspace --offline --manifest-path <context>/Cargo.toml`; this updates workspace package versions without upgrading third-party pins. A build that cannot honour the lock must fail rather than resolve again: a fallback would let the two arms drift apart without anything reporting it.

### Where the harness lives at run time

`config_from_env` resolves the harness root before anything else:

- `PERF_ROOT` names the harness source directory explicitly. Without it, the
  runner uses `<cwd>/benchmarks` when that directory exists, and `<cwd>`
  otherwise. When `PERF_ROOT` points at a directory without
  `docker/Dockerfile.perf`, the runner refuses with `not a benchmarks source
  tree; set PERF_ROOT to the checkout's benchmarks directory`.
- `PERF_RESULTS` defaults to `<root>/results`, and `PERF_CERTS` defaults to
  `<root>/certs`.

### The certificate material

The TLS rows need a chain. The material is **generated**, not committed: a
private key in a repository is a private key in every clone of that
repository.

```sh
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- certificates benchmarks/certs
```

The generator makes a certificate authority and one leaf certificate
(`ca.pem`, `leaf.pem`, `leaf.key`; the names are the constants
`CA_FILE_NAME`, `LEAF_CERT_FILE_NAME` and `LEAF_KEY_FILE_NAME`). The clients
verify the chain against the authority explicitly: the authority is the trust
anchor, and the leaf is the end entity. The `build` sub-command generates the
material itself when a required file is missing.

## The matrix

The measurement is a grid, not a single row. The protocol axis is the wire
protocol the server speaks, and the connection axis is whether a connection
carries many requests or exactly one.

| | `keepalive` | `short` |
|---|---|---|
| `h1` | HTTP/1.1 over a plain socket | one connection per request |
| `h1-tls` | HTTP/1.1 over TLS | one connection per request |
| `h2c` | HTTP/2 with prior knowledge | one connection per request |
| `h2-tls` | HTTP/2 over TLS | one connection per request |
| `h3` | HTTP/3 over QUIC | one connection per request |

The connection axis is not a dial on the same code path. A short connection
exercises the accept loop, the per-connection handshake and the disconnect
cleanup once per request, and it spends one ephemeral port per request as
well, so the generator caps its connection rate: without the cap the kernel
runs out of ports and the run fails with `EADDRNOTAVAIL`, which reads as a
server defect and is not one.

Every protocol is driven by its own client library. The harness uses `h2`,
`h3`, and `quinn` directly for cleartext HTTP/2 and HTTP/3; it does not shell
out to `curl`.

## The knobs

Every knob is an environment variable. The variable names live in
`benchmarks/src/config/const.rs` as `ENV_*` constants.

| variable | default | meaning |
|---|---|---|
| `PERF_PROTOCOLS` | `h1 h1-tls h2c h2-tls h3` | the protocol rows to measure |
| `PERF_MODES` | `keepalive short` | the connection rows to measure |
| `PERF_CONNECTIONS` | `64 256` | the concurrency levels of the keep-alive rows |
| `PERF_CONNECTIONS_SHORT` | `16 64` | the concurrency levels of the short rows |
| `PERF_RATE_SHORT` | `200` | the connection rate cap of the short rows, per second |
| `PERF_COOLDOWN_SHORT` | `20` | the pause between two short rows, in seconds |
| `PERF_DURATION` | `12` | the length of a measured window, in seconds |
| `PERF_WARMUP` | `4` | the length of the warm-up window, in seconds |
| `PERF_REPEATS` | `3` | how many times a level is measured |
| `PERF_SERVER_CPUS` | `4` | the CPU quota of each server container |
| `PERF_LOADGEN_CPUS` | `4` | the CPU quota of each load generator container |
| `PERF_MEMORY` | `4g` | the memory limit of each container |
| `PERF_RESULTS` | `<root>/results` | where the raw rows are written |
| `PERF_NETWORK` | `hyperlane-perf` | the Docker network name |
| `PERF_IMAGE_PREFIX` | `hyperlane-perf` | the image name prefix |
| `PERF_CERTS` | `<root>/certs` | where the certificate material lives |
| `PERF_CA_CERT` | `<certs>/ca.pem` | the certificate authority file |
| `PERF_TLS_CERT` | `<certs>/leaf.pem` | the leaf certificate file |
| `PERF_TLS_KEY` | `<certs>/leaf.key` | the leaf private key file |
| `PERF_ROOT` | `<cwd>/benchmarks` | the harness source directory |

The defaults assume a four-vCPU machine, which is what a GitHub hosted runner
has. The CI workflow overrides the quotas to `1` CPU each and sets its own
levels in the job's `env:` block.

The measurement is only meaningful while the load generator is not the
bottleneck; `docker stats` shows that directly.

## The verdict

The report renderer computes the **median of the per-repeat paired
differences**, not the difference of two medians. Paired measurement keeps
both arms in the same measurement window, while the control probe detects
machine drift that would make the comparison inconclusive.

| verdict | meaning |
|---|---|
| `improvement` | the median paired difference is at least +5 % and larger than the spread |
| `regression` | the median paired difference is at most -10 %, larger than the spread, and the control was stable |
| `within noise` | the difference is smaller than the spread, or smaller than the thresholds |
| `inconclusive` | the control moved more than 10 %, so the machine changed underneath the measurement |

The thresholds are the constants `IMPROVEMENT_THRESHOLD = 5.0`,
`REGRESSION_THRESHOLD = -10.0` and `CONTROL_TOLERANCE = 10.0` in
`benchmarks/src/report/const.rs`. The verdict text is formatted as
`median paired difference {median_delta:+.2}%, spread {spread:.1} points`, so a
candidate at +20 % against a flat baseline with a stable control prints
`=> improvement: median paired difference +20.00%, spread 0.0 points`.

The report footer says it outright: `The verdict is a report. It never blocks
a build.` The renderer exits non-zero only when the measurement itself is
broken — `no measurements were found`, `the two variants were not measured
together` or `no repeat produced a usable pair` — because a harness that
fails quietly would report "no regression" for a server that never answered.

## The load generator's output

Each run prints one JSON object with `connections`, `duration_s`, `requests`,
`errors`, `rps`, `p50_us`, `p90_us`, `p99_us`, `p999_us`, `max_us` and
`mean_us`. The `bench` sub-command wraps it into a row of
`{"variant", "protocol", "mode", "connections", "repeat", "result"}` and
appends it to `raw.jsonl`.

The load generator takes `--addr`, `--connections`, `--duration`, `--warmup`,
`--protocol`, `--mode`, `--ca` and `--rate`.

### The order of the arms

The runner alternates which arm goes first across the repeats: in `run_pair`,
the two arms are swapped whenever the repeat index is even. The first arm
starts its server and its load generator first, so it measures a slightly
different machine state than the second; measuring one arm first in every
repeat puts that bias on the same arm in every pair. A path that no change
touched cannot have regressed, so when the untouched rows come out
consistently negative, the bias is in the harness and not in the code.

## In the pipeline

`.github/workflows/perf.yml` runs the harness on **every push** to any branch
(`on: push: branches: ['**']`). It resolves the baseline as `HEAD^`, builds
the baseline context with `git archive`, then:

```sh
cargo fetch --locked
cargo fetch --manifest-path "${{ runner.temp }}/baseline/Cargo.toml"
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- instrument .
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- build candidate .
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- build baseline "${{ runner.temp }}/baseline"
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- bench candidate baseline
cargo run --locked -q -p hyperlane-benchmarks --bin hyperlane-benchmarks -- report | tee "${{ github.workspace }}/benchmarks/results/report.txt"
```

It uploads `benchmarks/results` as an artifact. The job has a 90 minute
timeout, exports `CARGO_INCREMENTAL=0`, and has a concurrency group that
cancels an in-flight run of the same ref.

**There is no pull-request trigger and no schedule.** `perf.yml` runs on push
to any branch and has no `workflow_dispatch` input.

The main `rust.yml` workflow covers the harness with the ordinary workspace
jobs — a format check, a test run and a clippy run over `--workspace`, which
includes `hyperlane-benchmarks`. Those steps are what keep the harness
compiling; they are not the same as the measurement.

A pull request's numbers are not comparable with a dedicated machine's
numbers. The runner is a shared virtual machine, and the control probe is what
tells the two apart.

## Library calls

- `hyperlane_benchmarks::BenchmarkRunner::run(args: &[String]) -> Result<(), String>` expects arguments without the executable name. It runs orchestrator setup and cleanup. Do not use it just to read a saved measurement.
- `hyperlane_benchmarks::BenchmarkReport::render_report(path: &Path) -> Result<String, String>` renders a saved JSON Lines file directly. Propagate errors on empty or invalid data: `let report = hyperlane_benchmarks::BenchmarkReport::render_report(path)?;`.
- `hyperlane_benchmarks::CertificateGenerator::generate_certificates(target: &Path) -> Result<(), String>` writes the benchmark CA, leaf certificate and leaf key in the target directory. Keep generated keys out of reports and version control.
