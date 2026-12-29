#!/usr/bin/env python3
"""Bidirectional + mutation + hook-gate self-test for verify_crates_io_manifest.py (§13.2)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import verify_crates_io_manifest as verifier


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_compliant_and_violating_cases() -> None:
    with tempfile.TemporaryDirectory(prefix="crates-io-manifest-test-") as td:
        root = Path(td)

        # 1. Compliant workspace (exact boundary: 1000-char desc, 5 keywords of 20 chars, 5 categories)
        ok_ws = root / "compliant"
        exact_1000 = "a" * 1000
        exact_kw = "k" * 20
        _write(
            ok_ws / "Cargo.toml",
            f'''[workspace]
members = ["lib-a", "internal-bin"]

[workspace.package]
edition = "2024"
description = """{exact_1000}"""
keywords = ["{exact_kw}", "http", "async-io", "rust_2024", "v2"]
categories = ["network-programming", "web-programming", "asynchronous", "caching", "encoding"]
''',
        )
        _write(
            ok_ws / "lib-a" / "Cargo.toml",
            """[package]
name = "lib-a"
version = "0.1.0"
edition.workspace = true
description.workspace = true
keywords.workspace = true
categories.workspace = true
""",
        )
        # publish = false crate with >1000-char description must be skipped.
        _write(
            ok_ws / "internal-bin" / "Cargo.toml",
            f'''[package]
name = "internal-bin"
version = "0.1.0"
edition = "2024"
publish = false
description = """{"x" * 1500}"""
keywords = ["a", "b", "c", "d", "e", "f"]
''',
        )
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_DIR / "verify_crates_io_manifest.py"), str(ok_ws)],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, f"expected compliant workspace to pass:\n{proc.stdout}\n{proc.stderr}"

        # 2. Multiline basic string trimming (leading newline + line-ending backslash)
        ok_ml = root / "compliant-multiline"
        _write(
            ok_ml / "Cargo.toml",
            '[package]\nname = "ml"\nversion = "0.1.0"\nedition = "2024"\n'
            'description = """\n' + ("b" * 500) + '\\\n    ' + ("c" * 500) + '"""\n',
        )
        assert verifier.audit_one(ok_ml / "Cargo.toml") == []

        # 3. Violating description (>1000 chars)
        bad_desc = root / "bad-desc"
        _write(
            bad_desc / "Cargo.toml",
            f'''[package]
name = "bad-desc"
version = "0.1.0"
edition = "2024"
description = """{"d" * 1001}"""
''',
        )
        hits = verifier.audit_one(bad_desc / "Cargo.toml")
        assert len(hits) == 1 and "1001 chars" in hits[0] and "1000" in hits[0], hits

        # 4. Violating keywords (>5 entries, >20 chars, invalid char) + >5 categories
        bad_meta = root / "bad-meta"
        _write(
            bad_meta / "Cargo.toml",
            '''[package]
name = "bad-meta"
version = "0.1.0"
edition = "2024"
description = "short"
keywords = ["ok", "toolongkeywordname123", "bad space", "k4", "k5", "k6"]
categories = ["c1", "c2", "c3", "c4", "c5", "c6"]
''',
        )
        meta_hits = verifier.audit_one(bad_meta / "Cargo.toml")
        assert len(meta_hits) == 4, f"expected 4 hits, got {meta_hits}"

        # 5. Violating workspace member inheriting >1000-char workspace description
        bad_ws = root / "bad-ws"
        _write(
            bad_ws / "Cargo.toml",
            f'''[workspace]
members = ["sub"]

[workspace.package]
edition = "2024"
description = """{"w" * 1050}"""
''',
        )
        _write(
            bad_ws / "sub" / "Cargo.toml",
            """[package]
name = "sub"
version = "0.1.0"
description.workspace = true
""",
        )
        ws_hits = verifier.audit_one(bad_ws / "sub" / "Cargo.toml")
        assert len(ws_hits) == 1 and "1050 chars" in ws_hits[0], ws_hits

        # 6. Head-baseline snapshot suffix + non-Cargo.toml skip
        snap = bad_desc / "Cargo.head-baseline.toml"
        snap.write_text((bad_desc / "Cargo.toml").read_text(encoding="utf-8"), encoding="utf-8")
        assert len(verifier.audit_one(snap)) == 1
        other = bad_desc / "rustfmt.toml"
        other.write_text(f'description = "{"z" * 1200}"\n', encoding="utf-8")
        assert verifier.audit_one(other) == []

        # 7. Mutation guard: raising MAX_DESCRIPTION_LEN must silence violating fixture
        orig_limit = verifier.MAX_DESCRIPTION_LEN
        try:
            verifier.MAX_DESCRIPTION_LEN = 10_000
            assert verifier.audit_one(bad_desc / "Cargo.toml") == []
        finally:
            verifier.MAX_DESCRIPTION_LEN = orig_limit
        assert len(verifier.audit_one(bad_desc / "Cargo.toml")) == 1


def test_staged_file_gate_integration() -> None:
    gate_script = SCRIPT_DIR / "staged_file_gate.py"
    with tempfile.TemporaryDirectory(prefix="crates-io-manifest-gate-") as td:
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
                    **os.environ,
                    "PYTHONDONTWRITEBYTECODE": "1",
                    "STAGED_FILE_GATE_JOBS": "1",
                    "STAGED_FILE_GATE_ONLY_VERIFIERS": "verify_crates_io_manifest",
                },
            )

        git("init", "--initial-branch=master")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.com")
        compliant = (
            '[package]\nname = "demo"\nversion = "0.1.0"\nedition = "2024"\n'
            'description = "Short valid description."\n'
            'keywords = ["http", "server"]\n'
            'categories = ["network-programming"]\n'
        )
        _write(repo / "Cargo.toml", compliant)
        git("add", "Cargo.toml")
        git("commit", "--no-verify", "-m", "chore: baseline")

        # Expanding description past 1000 chars must block (+1 new violation).
        too_long = compliant.replace('"Short valid description."', f'"""{"x" * 1018}"""')
        _write(repo / "Cargo.toml", too_long)
        git("add", "Cargo.toml")
        res = run_gate()
        assert res.returncode == 1, f"expected block on >1000-char description:\n{res.stdout}\n{res.stderr}"
        assert "verify_crates_io_manifest" in res.stdout and "+1 new" in res.stdout, res.stdout

        # Adding a 6th keyword must also block (+1 new violation).
        too_many_kw = compliant.replace(
            'keywords = ["http", "server"]',
            'keywords = ["k1", "k2", "k3", "k4", "k5", "k6"]',
        )
        _write(repo / "Cargo.toml", too_many_kw)
        git("add", "Cargo.toml")
        res_kw = run_gate()
        assert res_kw.returncode == 1 and "verify_crates_io_manifest" in res_kw.stdout, res_kw.stdout

        # Restoring compliant manifest must pass.
        _write(repo / "Cargo.toml", compliant)
        git("add", "Cargo.toml")
        res_ok = run_gate()
        assert res_ok.returncode == 0, f"expected compliant pass:\n{res_ok.stdout}\n{res_ok.stderr}"


if __name__ == "__main__":
    test_compliant_and_violating_cases()
    test_staged_file_gate_integration()
    print("OK: self_test_crates_io_manifest.py passed")
