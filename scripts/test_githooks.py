#!/usr/bin/env python3
"""Unit tests for the ~/.agents repository git commit hooks."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
PRE_COMMIT_HOOK = REPO_ROOT / ".githooks" / "pre-commit"
COMMIT_MSG_HOOK = REPO_ROOT / ".githooks" / "commit-msg"


def make_executable(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class AgentsRepoGitHooksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="agents-repo-hooks-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "agents-fixture"
        self.repo.mkdir()
        self.log_file = self.root / "hook-runs.log"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"
        self.env["AGENTS_HOOK_LOG"] = str(self.log_file)
        self.env.pop("AGENTS_HOOK_FAIL", None)
        self.env.pop("AGENTS_HOOK_SELF_TEST_ACTIVE", None)

        self.git("init", "--initial-branch=master")
        # Inherit the host's configured global git identity rather than overriding it.

        # Install stub scripts matching every pre-publish check required in ~/.agents.
        for rel_script in (
            "scripts/audit_skills.py",
            "scripts/update_skill_lock.py",
            "scripts/test_update_skill_lock.py",
            "scripts/test_githooks.py",
            "skills/git-standards/scripts/classify_change.py",
            "skills/git-standards/scripts/style_blocks_test.py",
            "skills/rust-standards/references/hooks/tests/test_dep_order_links.py",
            "skills/rust-standards/references/hooks/tests/test_pre_commit_ci_gates.py",
        ):
            self._write_stub_py(rel_script)

        # Copy the real English commit verifier so commit-msg tests exercise real validation.
        real_verifier = REPO_ROOT / "skills/git-standards/scripts/verify_english_only.py"
        dst_verifier = self.repo / "skills/git-standards/scripts/verify_english_only.py"
        dst_verifier.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(real_verifier, dst_verifier)

        self.git("add", ".")
        tree = self.git("write-tree")
        commit = self.git("commit-tree", tree, input_text="chore(hooks): baseline fixture\n")
        self.git("update-ref", "HEAD", commit)

    def _write_stub_py(self, rel_path: str) -> None:
        content = (
            "#!/usr/bin/env python3\n"
            "import os, sys\n"
            "entry = f'{rel} ' + ' '.join(sys.argv[1:])\n"
            "with open(os.environ['AGENTS_HOOK_LOG'], 'a', encoding='utf-8') as fh:\n"
            "    fh.write(entry.strip() + '\\n')\n"
            "fail = os.environ.get('AGENTS_HOOK_FAIL', '')\n"
            "if fail and fail in entry:\n"
            "    sys.stderr.write(f'forced failure: {entry}\\n')\n"
            "    sys.exit(1)\n"
            "sys.exit(0)\n"
        ).replace("{rel}", rel_path)
        make_executable(self.repo / rel_path, content)

    def git(self, *args: str, input_text: str | None = None) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=self.repo,
            env=self.env,
            input=input_text,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        return proc.stdout.strip()

    def run_pre_commit(self, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        self.assertTrue(PRE_COMMIT_HOOK.is_file(), f"missing hook: {PRE_COMMIT_HOOK}")
        if self.log_file.exists():
            self.log_file.unlink()
        env = dict(self.env)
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

    def run_commit_msg(self, message: str) -> subprocess.CompletedProcess[str]:
        self.assertTrue(COMMIT_MSG_HOOK.is_file(), f"missing hook: {COMMIT_MSG_HOOK}")
        msg_file = self.root / "COMMIT_EDITMSG"
        msg_file.write_text(message, encoding="utf-8")
        return subprocess.run(
            ["bash", str(COMMIT_MSG_HOOK), str(msg_file)],
            cwd=self.repo,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )

    def test_pre_commit_runs_all_audits_and_unit_tests(self) -> None:
        (self.repo / "skills/example.md").write_text("# Example\n", encoding="utf-8")
        self.git("add", "skills/example.md")

        res = self.run_pre_commit()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = self.log_file.read_text(encoding="utf-8").splitlines()
        for expected in (
            "scripts/audit_skills.py",
            "scripts/update_skill_lock.py --check",
            "scripts/test_update_skill_lock.py",
            "skills/git-standards/scripts/classify_change.py --self-test",
            "skills/git-standards/scripts/style_blocks_test.py",
            "skills/rust-standards/references/hooks/tests/test_dep_order_links.py",
            "skills/rust-standards/references/hooks/tests/test_pre_commit_ci_gates.py",
            "scripts/test_githooks.py",
        ):
            self.assertIn(expected, lines)

    def test_pre_commit_blocks_when_any_gate_fails(self) -> None:
        (self.repo / "skills/example.md").write_text("# Example\n", encoding="utf-8")
        self.git("add", "skills/example.md")

        for fail_target in (
            "scripts/audit_skills.py",
            "scripts/update_skill_lock.py",
            "scripts/test_update_skill_lock.py",
            "classify_change.py",
            "style_blocks_test.py",
            "test_dep_order_links.py",
            "test_pre_commit_ci_gates.py",
        ):
            with self.subTest(fail_target=fail_target):
                res = self.run_pre_commit({"AGENTS_HOOK_FAIL": fail_target})
                self.assertNotEqual(res.returncode, 0, f"expected failure for {fail_target}")

    def test_pre_commit_blocks_staged_pycache_artifacts(self) -> None:
        pyc = self.repo / "scripts/__pycache__/leak.cpython-314.pyc"
        pyc.parent.mkdir(parents=True, exist_ok=True)
        pyc.write_bytes(b"\x00\x01")
        self.git("add", "-f", "scripts/__pycache__/leak.cpython-314.pyc")

        res = self.run_pre_commit()
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("pycache", (res.stdout + res.stderr).lower())

    def test_commit_msg_enforces_english_conventional_commits(self) -> None:
        ok = self.run_commit_msg("test(hooks): verify pre-publish commit gates\n")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)

        non_english = self.run_commit_msg("feat(hooks): 补全提交钩子单测\n")
        self.assertNotEqual(non_english.returncode, 0)

        too_long = self.run_commit_msg(
            "feat(hooks): " + ("a" * 70) + "\n"
        )
        self.assertNotEqual(too_long.returncode, 0)

    def test_inherited_parent_git_env_never_corrupts_parent_repo(self) -> None:
        parent_repo = self.root / "parent-repo"
        parent_repo.mkdir()
        subprocess.run(
            ["git", "init", "--initial-branch=master"],
            cwd=parent_repo,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        (parent_repo / "README.md").write_text("# Parent\n", encoding="utf-8")
        subprocess.run(
            ["git", "add", "README.md"],
            cwd=parent_repo,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        poisoned_env = dict(self.env)
        poisoned_env["GIT_DIR"] = str(parent_repo / ".git")
        poisoned_env["GIT_INDEX_FILE"] = str(parent_repo / ".git" / "index")
        poisoned_env["GIT_WORK_TREE"] = str(parent_repo)
        res = subprocess.run(
            [
                "python3",
                str(REPO_ROOT / "scripts" / "test_githooks.py"),
                "AgentsRepoGitHooksTests.test_pre_commit_runs_all_audits_and_unit_tests",
            ],
            cwd=REPO_ROOT,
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
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        ).stdout.strip()
        self.assertEqual(bare, "false")
        cached = subprocess.run(
            ["git", "diff", "--cached", "--name-only"],
            cwd=parent_repo,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        ).stdout.strip().splitlines()
        self.assertEqual(cached, ["README.md"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
