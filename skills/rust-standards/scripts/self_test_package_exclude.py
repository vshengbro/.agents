#!/usr/bin/env python3
"""Bidirectional + mutation self-test for verify_package_exclude.py (§13.2)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import verify_package_exclude as verifier


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_compliant_and_violating_cases() -> None:
    with tempfile.TemporaryDirectory(prefix="pkg-exclude-test-") as td:
        root = Path(td)

        # 1. Compliant workspace root + inheriting publishable member + publish=false member
        ok_ws = root / "compliant"
        _write(
            ok_ws / "Cargo.toml",
            """[workspace]
members = ["lib-a", "internal-bin"]

[workspace.package]
edition = "2024"
exclude = [
    "AGENTS.md",
    "CLAUDE.md",
    ".agents",
    ".claude",
    ".codex",
    ".cursor",
    ".githooks",
    ".github",
    "target",
    "Cargo.lock",
]
""",
        )
        _write(
            ok_ws / "lib-a" / "Cargo.toml",
            """[package]
name = "lib-a"
version = "0.1.0"
edition.workspace = true
exclude.workspace = true
""",
        )
        _write(
            ok_ws / "internal-bin" / "Cargo.toml",
            """[package]
name = "internal-bin"
version = "0.1.0"
edition = "2024"
publish = false
""",
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_DIR / "verify_package_exclude.py"), str(ok_ws)],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, f"expected compliant workspace to pass:\n{proc.stdout}\n{proc.stderr}"

        # 2. Compliant glob patterns (**/AGENTS.md, .agents/**, /target)
        ok_glob = root / "compliant-glob"
        _write(
            ok_glob / "Cargo.toml",
            """[package]
name = "glob-crate"
version = "0.1.0"
edition = "2024"
exclude = [
    "**/AGENTS.md",
    "**/CLAUDE.md",
    ".agents/**",
    ".claude/**",
    ".codex/**",
    ".cursor/**",
    ".githooks/",
    ".github/**",
    "/target",
]
""",
        )
        assert verifier.audit_one(ok_glob / "Cargo.toml") == []

        # 3. Violating publishable crate missing AGENTS.md and .agents
        bad = root / "violating"
        _write(
            bad / "Cargo.toml",
            """[package]
name = "bad-crate"
version = "0.1.0"
edition = "2024"
exclude = ["target", ".github"]
""",
        )
        hits = verifier.audit_one(bad / "Cargo.toml")
        assert len(hits) == 7, f"expected 7 hits, got {hits}"
        joined_hits = "\n".join(hits)
        assert "AGENTS.md" in joined_hits and ".agents" in joined_hits and ".githooks" in joined_hits, joined_hits

        # 4. Violating publishable crate with NO exclude field at all
        bad_no_exc = root / "violating-no-exclude"
        _write(
            bad_no_exc / "Cargo.toml",
            """[package]
name = "no-exclude-crate"
version = "0.1.0"
edition = "2024"
""",
        )
        hits_no_exc = verifier.audit_one(bad_no_exc / "Cargo.toml")
        assert len(hits_no_exc) == len(verifier.REQUIRED_EXCLUDES), hits_no_exc
        assert any("AGENTS.md" in h for h in hits_no_exc), hits_no_exc

        # 5. Violating workspace member inheriting incomplete workspace.package.exclude
        bad_ws = root / "violating-ws"
        _write(
            bad_ws / "Cargo.toml",
            """[workspace]
members = ["sub"]

[workspace.package]
edition = "2024"
exclude = ["target", ".github"]
""",
        )
        _write(
            bad_ws / "sub" / "Cargo.toml",
            """[package]
name = "sub"
version = "0.1.0"
exclude.workspace = true
""",
        )
        ws_hits = verifier.audit_one(bad_ws / "sub" / "Cargo.toml")
        assert len(ws_hits) == 7 and any("AGENTS.md" in h for h in ws_hits), ws_hits

        # 6. Head-baseline snapshot suffix handling for staged_file_gate.py
        snap = bad / "Cargo.head-baseline.toml"
        snap.write_text((bad / "Cargo.toml").read_text(encoding="utf-8"), encoding="utf-8")
        assert len(verifier.audit_one(snap)) == 7
        other = bad / "rustfmt.toml"
        other.write_text('edition = "2024"\n', encoding="utf-8")
        assert verifier.audit_one(other) == []

        # 7. Mutation guard: emptying REQUIRED_EXCLUDES must silence violating fixture
        orig_required = verifier.REQUIRED_EXCLUDES
        try:
            verifier.REQUIRED_EXCLUDES = ()
            assert verifier.audit_one(bad / "Cargo.toml") == []
        finally:
            verifier.REQUIRED_EXCLUDES = orig_required
        assert len(verifier.audit_one(bad / "Cargo.toml")) == 7


def test_staged_file_gate_integration() -> None:
    gate_script = SCRIPT_DIR / "staged_file_gate.py"
    with tempfile.TemporaryDirectory(prefix="pkg-exclude-gate-") as td:
        repo = Path(td) / "repo"
        repo.mkdir()

        def git(*args: str) -> None:
            subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)

        def run_gate() -> subprocess.CompletedProcess:
            return subprocess.run(
                [sys.executable, str(gate_script), str(repo), "--staged"],
                capture_output=True,
                text=True,
                env={
                    **__import__("os").environ,
                    "PYTHONDONTWRITEBYTECODE": "1",
                    "STAGED_FILE_GATE_JOBS": "1",
                    "STAGED_FILE_GATE_ONLY_VERIFIERS": "verify_package_exclude",
                },
            )

        git("init", "--initial-branch=master")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.com")
        compliant = (
            '[package]\nname = "demo"\nversion = "0.1.0"\nedition = "2024"\n'
            'exclude = ["AGENTS.md", "CLAUDE.md", ".agents", ".claude", ".codex", '
            '".cursor", ".githooks", ".github", "target"]\n'
        )
        _write(repo / "Cargo.toml", compliant)
        git("add", "Cargo.toml")
        git("commit", "--no-verify", "-m", "chore: baseline")

        # Removing AGENTS.md must block (+1 new violation).
        missing_agents = compliant.replace('"AGENTS.md", ', "")
        _write(repo / "Cargo.toml", missing_agents)
        git("add", "Cargo.toml")
        res = run_gate()
        assert res.returncode == 1, f"expected block on removing AGENTS.md:\n{res.stdout}\n{res.stderr}"
        assert "verify_package_exclude" in res.stdout and "+1 new" in res.stdout, res.stdout

        # Restoring AGENTS.md must pass.
        _write(repo / "Cargo.toml", compliant)
        git("add", "Cargo.toml")
        res_ok = run_gate()
        assert res_ok.returncode == 0, f"expected compliant pass:\n{res_ok.stdout}\n{res_ok.stderr}"

        # Legacy debt baseline: commit partial exclude, then removing another item blocks, adding one passes.
        legacy = (
            '[package]\nname = "demo"\nversion = "0.1.0"\nedition = "2024"\n'
            'exclude = ["target", ".github"]\n'
        )
        _write(repo / "Cargo.toml", legacy)
        git("add", "Cargo.toml")
        git("commit", "--no-verify", "-m", "chore: legacy baseline")

        worse = legacy.replace('"target", ', "")
        _write(repo / "Cargo.toml", worse)
        git("add", "Cargo.toml")
        res_worse = run_gate()
        assert res_worse.returncode == 1 and "+1 new" in res_worse.stdout, res_worse.stdout

        better = legacy.replace('".github"]', '".github", "AGENTS.md"]')
        _write(repo / "Cargo.toml", better)
        git("add", "Cargo.toml")
        res_better = run_gate()
        assert res_better.returncode == 0, res_better.stdout


if __name__ == "__main__":
    test_compliant_and_violating_cases()
    test_staged_file_gate_integration()
    print("OK: self_test_package_exclude.py passed")
