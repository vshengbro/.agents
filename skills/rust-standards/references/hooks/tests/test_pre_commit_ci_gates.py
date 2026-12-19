#!/usr/bin/env python3
"""Unit tests for the global Rust pre-commit hook pre-publish CI gates."""
from __future__ import annotations

import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest

HOOKS_DIR = Path(__file__).resolve().parents[1]
PRE_COMMIT_HOOK = HOOKS_DIR / "pre-commit"
WORKSPACE_TOML = (
    '[workspace]\n'
    'members = ["app"]\n'
    'resolver = "2"\n'
)
APP_TOML = (
    '[package]\n'
    'name = "app"\n'
    'version = "0.1.0"\n'
    'edition = "2024"\n'
    'exclude = ["AGENTS.md", "CLAUDE.md", ".agents", ".claude", ".codex", ".cursor", ".githooks", ".github", "target"]\n'
)
CLEAN_RS = (
    '/// Computes the fixture sum.\n'
    '///\n'
    '/// # Arguments\n'
    '///\n'
    '/// - `u32` - First value.\n'
    '/// - `u32` - Second value.\n'
    '///\n'
    '/// # Returns\n'
    '///\n'
    '/// - `u32` - Sum of inputs.\n'
    'pub(crate) fn add_values(left: u32, right: u32) -> u32 {\n'
    '    left + right\n'
    '}\n'
)
BAD_RS = (
    '#[allow(dead_code)]\n'
    'pub fn forbidden_allow() {}\n'
)


def make_executable(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class GlobalPreCommitCiGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="agents-pre-commit-ci-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.bin_dir = self.root / "fake-bin"
        self.bin_dir.mkdir()
        self.log_file = self.root / "commands.log"
        self.base_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.base_env["PYTHONDONTWRITEBYTECODE"] = "1"
        self.base_env["PATH"] = f"{self.bin_dir}{os.pathsep}{self.base_env.get('PATH', '')}"
        self.base_env["STUB_LOG"] = str(self.log_file)
        self.base_env["STAGED_FILE_GATE_JOBS"] = "1"
        self.base_env.pop("GLOBAL_PRE_COMMIT_ACTIVE", None)
        self.base_env.pop("FAIL_PATTERN", None)

        real_cargo = subprocess.run(
            ["which", "cargo"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        ).stdout.strip()
        self.base_env["REAL_CARGO"] = real_cargo
        self._install_stub("crate")
        self._install_stub("cargo")

        self.git("init", "--initial-branch=master")
        self.git("config", "user.name", "Test Author")
        self.git("config", "user.email", "test@example.com")
        self.write("Cargo.toml", WORKSPACE_TOML)
        self.write("app/Cargo.toml", APP_TOML)
        self.write("app/src/lib.rs", "mod r#fn;\npub use r#fn::*;\n")
        self.write("app/src/fn.rs", CLEAN_RS)
        self.write("README.md", "# Fixture\n")
        self.git("add", ".")
        self.baseline()

    def _install_stub(self, name: str) -> None:
        metadata_passthrough = (
            'if [[ "${1:-}" == "metadata" ]]; then\n'
            '    exec "$REAL_CARGO" "$@"\n'
            'fi\n'
            if name == "cargo"
            else ""
        )
        script = (
            "#!/usr/bin/env bash\n"
            "set -euo pipefail\n"
            f"{metadata_passthrough}"
            f"CMD=\"{name} $*\"\n"
            "printf '%s\\n' \"$CMD\" >> \"$STUB_LOG\"\n"
            "if [[ -n \"${FAIL_PATTERN:-}\" && \"$CMD\" == *\"${FAIL_PATTERN}\"* ]]; then\n"
            "    echo \"stub failure: $CMD\" >&2\n"
            "    exit 1\n"
            "fi\n"
            "exit 0\n"
        )
        make_executable(self.bin_dir / name, script)

    def git(self, *args: str, input_text: str | None = None) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=self.repo,
            env=self.base_env,
            input=input_text,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        return proc.stdout.strip()

    def write(self, rel_path: str, content: str) -> Path:
        path = self.repo / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def baseline(self) -> None:
        tree = self.git("write-tree")
        commit = self.git("commit-tree", tree, input_text="chore: baseline fixture\n")
        self.git("update-ref", "HEAD", commit)

    def run_hook(self, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        if self.log_file.exists():
            self.log_file.unlink()
        env = dict(self.base_env)
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            ["bash", str(PRE_COMMIT_HOOK)],
            cwd=self.repo,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )

    def logged_commands(self) -> list[str]:
        if not self.log_file.exists():
            return []
        return self.log_file.read_text(encoding="utf-8").splitlines()

    def test_runs_all_pre_publish_ci_gates_for_generic_rust_workspace(self) -> None:
        make_executable(
            self.repo / "scripts/test/coverage-gate.sh",
            "#!/usr/bin/env bash\n"
            "printf 'coverage-gate.sh\\n' >> \"$STUB_LOG\"\n"
            "if [[ \"${FAIL_PATTERN:-}\" == 'coverage-gate.sh' ]]; then exit 1; fi\n",
        )
        make_executable(
            self.repo / "scripts/bench/stress-bench.sh",
            "#!/usr/bin/env bash\n"
            "printf 'stress-bench.sh\\n' >> \"$STUB_LOG\"\n"
            "if [[ \"${FAIL_PATTERN:-}\" == 'stress-bench.sh' ]]; then exit 1; fi\n",
        )
        self.write("app/src/fn.rs", CLEAN_RS + "\n")
        self.git("add", "app/src/fn.rs", "scripts/test/coverage-gate.sh", "scripts/bench/stress-bench.sh")

        res = self.run_hook()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        cmds = self.logged_commands()
        self.assertIn("crate fmt --check", cmds)
        self.assertIn("cargo fmt --all -- --check", cmds)
        self.assertTrue(
            any(cmd.startswith("cargo clippy") and "-D warnings" in cmd for cmd in cmds),
            f"expected strict clippy gate in {cmds}",
        )
        self.assertTrue(
            any(cmd.startswith("cargo test") and "--workspace" in cmd for cmd in cmds),
            f"expected workspace unit test gate in {cmds}",
        )
        self.assertIn("coverage-gate.sh", cmds)
        self.assertIn("stress-bench.sh", cmds)

    def test_blocks_when_any_pre_publish_ci_gate_fails(self) -> None:
        make_executable(
            self.repo / "scripts/test/coverage-gate.sh",
            "#!/usr/bin/env bash\n"
            "printf 'coverage-gate.sh\\n' >> \"$STUB_LOG\"\n"
            "if [[ \"${FAIL_PATTERN:-}\" == 'coverage-gate.sh' ]]; then exit 1; fi\n",
        )
        make_executable(
            self.repo / "scripts/bench/stress-bench.sh",
            "#!/usr/bin/env bash\n"
            "printf 'stress-bench.sh\\n' >> \"$STUB_LOG\"\n"
            "if [[ \"${FAIL_PATTERN:-}\" == 'stress-bench.sh' ]]; then exit 1; fi\n",
        )
        self.write("app/src/fn.rs", CLEAN_RS + "\n")
        self.git("add", "app/src/fn.rs", "scripts/test/coverage-gate.sh", "scripts/bench/stress-bench.sh")

        for pattern in (
            "crate fmt --check",
            "cargo fmt --all -- --check",
            "cargo clippy",
            "cargo test",
            "coverage-gate.sh",
            "stress-bench.sh",
        ):
            with self.subTest(fail_pattern=pattern):
                res = self.run_hook({"FAIL_PATTERN": pattern})
                self.assertNotEqual(res.returncode, 0, f"expected failure for {pattern}")

    def test_delegates_to_repo_local_githooks_pre_commit(self) -> None:
        make_executable(
            self.repo / ".githooks/pre-commit",
            "#!/usr/bin/env bash\n"
            "printf 'repo-local-hook GLOBAL=%s\\n' \"${GLOBAL_PRE_COMMIT_ACTIVE:-0}\" >> \"$STUB_LOG\"\n"
            "if [[ \"${FAIL_PATTERN:-}\" == 'repo-local-hook' ]]; then exit 1; fi\n",
        )
        self.write("app/src/fn.rs", CLEAN_RS + "\n")
        self.git("add", ".githooks/pre-commit", "app/src/fn.rs")

        ok = self.run_hook()
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("repo-local-hook GLOBAL=1", self.logged_commands())

        blocked = self.run_hook({"FAIL_PATTERN": "repo-local-hook"})
        self.assertNotEqual(blocked.returncode, 0)

    def test_crate_const_spacing_uses_the_index_and_preserves_boundaries(self) -> None:
        rel = "app/src/const.rs"
        first = "pub(crate) const ONE: u8 = 1;\n"
        second = "pub(crate) const TWO: u8 = 2;\n"
        compact = first + second
        dirty = first + "\n" + second
        self.write(rel, dirty)
        self.git("add", rel)
        self.write(rel, compact)
        result = self.run_hook()
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("verify_pub_group_order", result.stdout + result.stderr)
        self.assertIn("TWO", result.stdout + result.stderr)
        self.assertEqual(self.logged_commands(), [])
        self.assertEqual((self.repo / rel).read_text(), compact)
        self.assertEqual(self.git("show", ":" + rel), dirty.strip())
        grouped = "/// Public constant.\npub const PUBLIC: u8 = 0;\n\n" + compact
        grouped += "\n/// A documented constant.\npub(crate) const THREE: u8 = 3;\n"
        self.write(rel, grouped)
        self.git("add", rel)
        self.write(rel, dirty)
        clean = self.run_hook()
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertEqual((self.repo / rel).read_text(), dirty)
        self.assertEqual(self.git("show", ":" + rel), grouped.strip())

    def test_replacing_a_legacy_gap_with_a_different_gap_is_blocked(self) -> None:
        rel = "app/src/const.rs"
        one = "pub(crate) const ONE: u8 = 1;\n"
        two = "pub(crate) const TWO: u8 = 2;\n"
        three = "pub(crate) const THREE: u8 = 3;\n"
        self.write(rel, one + "\n" + two + three)
        self.git("add", rel)
        self.baseline()
        self.write(rel, one + two + "\n" + three)
        self.git("add", rel)
        result = self.run_hook()
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("THREE", result.stdout + result.stderr)
        self.write(rel, one + "\n" + two + three.replace("= 3;", "= 4;"))
        self.git("add", rel)
        allowed = self.run_hook()
        self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)

    def test_blocks_rust_standards_violation_before_running_ci_gates(self) -> None:
        self.write("app/src/fn.rs", BAD_RS)
        self.git("add", "app/src/fn.rs")

        res = self.run_hook()
        self.assertNotEqual(res.returncode, 0)
        self.assertEqual(self.logged_commands(), [])

    def test_skips_ci_gates_for_non_code_readme_only_commit(self) -> None:
        self.write("README.md", "# Updated\n")
        self.git("add", "README.md")

        res = self.run_hook()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(self.logged_commands(), [])

    def test_triggers_ci_gates_when_workflow_file_is_staged(self) -> None:
        self.write(".github/workflows/rust.yml", "name: Rust\n")
        self.git("add", ".github/workflows/rust.yml")

        res = self.run_hook()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        cmds = self.logged_commands()
        self.assertTrue(any(cmd.startswith("cargo test") for cmd in cmds), f"expected cargo test in {cmds}")

    def test_single_package_crate_runs_non_workspace_cargo_test(self) -> None:
        self.write("Cargo.toml", APP_TOML)
        self.write(
            "src/lib.rs",
            "//! app\n//!\n//! Single-package fixture crate.\n\nmod r#fn;\n\npub use r#fn::*;\n",
        )
        self.write("src/fn.rs", CLEAN_RS)
        self.git("add", "Cargo.toml", "src/lib.rs", "src/fn.rs")

        res = self.run_hook()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        cmds = self.logged_commands()
        self.assertIn("cargo test --all-features", cmds)

    def test_inherited_parent_git_env_never_corrupts_parent_repo(self) -> None:
        parent_repo = self.root / "parent-repo"
        parent_repo.mkdir()
        subprocess.run(
            ["git", "init", "--initial-branch=master"],
            cwd=parent_repo,
            env=self.base_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        (parent_repo / "README.md").write_text("# Parent\n", encoding="utf-8")
        subprocess.run(
            ["git", "add", "README.md"],
            cwd=parent_repo,
            env=self.base_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        poisoned_env = dict(self.base_env)
        poisoned_env["GIT_DIR"] = str(parent_repo / ".git")
        poisoned_env["GIT_INDEX_FILE"] = str(parent_repo / ".git" / "index")
        poisoned_env["GIT_WORK_TREE"] = str(parent_repo)
        res = subprocess.run(
            [
                "python3",
                str(Path(__file__).resolve()),
                "GlobalPreCommitCiGateTests.test_skips_ci_gates_for_non_code_readme_only_commit",
            ],
            cwd=HOOKS_DIR,
            env=poisoned_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        bare = subprocess.run(
            ["git", "config", "--get", "core.bare"],
            cwd=parent_repo,
            env=self.base_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        ).stdout.strip()
        self.assertEqual(bare, "false")


if __name__ == "__main__":
    unittest.main(verbosity=2)
