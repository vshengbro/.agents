#!/usr/bin/env python3
"""§5.7 — prohibit directly exported top-level free `pub fn` in production crates.

Every public function must be classified by functional responsibility as an
associated function (`Struct::fn` / `Enum::fn`) inside an `impl` block (using a
zero-sized namespace struct when no stateful domain type owns it).

Exemptions (free-function form mandated by Rust/FFI/WASM or non-public):
  - `pub(crate) fn`, `pub(super) fn`, `pub(in ...) fn`, and private `fn`
  - Methods / associated functions inside `impl` or `trait` blocks (brace depth > 0)
  - Functions inside `extern "..." { ... }` blocks or declared `pub [unsafe] extern "..." fn`
  - Proc-macro entrypoints (`#[proc_macro]`, `#[proc_macro_attribute]`, `#[proc_macro_derive]`)
  - WASM/FFI entrypoints (`#[wasm_bindgen...]`, `#[no_mangle]`, `#[unsafe(no_mangle)]`)
  - Binary entrypoints (`fn main`) and test code (`tests/`, `#[cfg(test)]` blocks)

Usage:
    python3 verify_no_pub_free_fn.py [ROOT]
Exit 0 clean, 1 violations found, 2 usage error.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

SKIP_DIRS = {"target", ".git", "node_modules", ".cargo", "tmp", "fixtures"}

PUB_FREE_FN_RE = re.compile(
    r"^\s*pub\s+(?:default\s+)?(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?(?:extern\s+\"[^\"]+\"\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*)\b"
)
PUB_EXTERN_FN_RE = re.compile(
    r"^\s*pub\s+(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?extern\s+\"[^\"]+\"\s+fn\b"
)
EXEMPT_ATTR_RE = re.compile(
    r"#\[\s*(?:proc_macro(?:_attribute|_derive)?|wasm_bindgen|no_mangle|unsafe\s*\(\s*no_mangle\s*\)|test)\b"
)
CFG_TEST_RE = re.compile(r"#\[\s*cfg\s*\(\s*test\s*\)\s*\]")


def _strip_comments_and_strings(text: str) -> List[str]:
    """Mask string/char literals and comments with spaces while keeping newlines."""
    out: List[str] = []
    i = 0
    n = len(text)
    block_depth = 0
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if block_depth > 0:
            if ch == "/" and nxt == "*":
                block_depth += 1
                out.append("  ")
                i += 2
                continue
            if ch == "*" and nxt == "/":
                block_depth -= 1
                out.append("  ")
                i += 2
                continue
            out.append("\n" if ch == "\n" else " ")
            i += 1
            continue
        if ch == "/" and nxt == "/":
            while i < n and text[i] != "\n":
                out.append(" ")
                i += 1
            continue
        if ch == "/" and nxt == "*":
            block_depth = 1
            out.append("  ")
            i += 2
            continue
        # Raw string literal: r#"..."# or br#"..."# or cr#"..."#
        if ch in ("r", "b", "c"):
            start = i
            j = i
            if ch in ("b", "c") and j + 1 < n and text[j + 1] == "r":
                j += 1
            if text[j] == "r":
                k = j + 1
                while k < n and text[k] == "#":
                    k += 1
                if k < n and text[k] == '"':
                    hashes = k - (j + 1)
                    end_marker = '"' + ("#" * hashes)
                    # Keep quotes for extern "C" detection only on normal strings;
                    # raw strings are never extern ABI strings.
                    k += 1
                    while k < n:
                        if text.startswith(end_marker, k):
                            k += len(end_marker)
                            break
                        k += 1
                    for c in text[start:k]:
                        out.append("\n" if c == "\n" else " ")
                    i = k
                    continue
        if ch == '"':
            # Keep short ABI strings immediately following `extern` intact, mask others.
            prev_word = "".join(out[-12:]).rstrip()
            keep_literal = prev_word.endswith("extern")
            out.append('"' if keep_literal else " ")
            i += 1
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    out.append(c + text[i + 1] if keep_literal else "  ")
                    i += 2
                    continue
                if c == '"':
                    out.append('"' if keep_literal else " ")
                    i += 1
                    break
                out.append("\n" if c == "\n" else (c if keep_literal else " "))
                i += 1
            continue
        if ch == "'" and i + 2 < n:
            # Char literal (avoid lifetimes like `'a`)
            if text[i + 1] == "\\":
                k = i + 2
                while k < n and text[k] != "'" and text[k] != "\n":
                    k += 1
                if k < n and text[k] == "'":
                    out.append(" " * (k - i + 1))
                    i = k + 1
                    continue
            elif text[i + 2] == "'":
                out.append("   ")
                i += 3
                continue
        out.append(ch)
        i += 1
    return "".join(out).splitlines()


def _is_test_path(path: Path) -> bool:
    parts = path.parts
    if "tests" in parts or "benches" in parts or "examples" in parts:
        return True
    name = path.name
    return name.endswith("_test.rs") or name == "tests.rs"


def _scan_lines(lines: List[str], rel: str) -> List[str]:
    findings: List[str] = []
    brace_depth = 0
    in_cfg_test_depth: int | None = None
    pending_exempt = False
    pending_cfg_test = False
    attr_bracket_depth = 0

    for lineno, line in enumerate(lines, start=1):
        stripped = line.strip()

        if in_cfg_test_depth is not None:
            brace_depth += line.count("{") - line.count("}")
            if brace_depth <= in_cfg_test_depth:
                in_cfg_test_depth = None
            continue

        if brace_depth == 0:
            if attr_bracket_depth > 0:
                if EXEMPT_ATTR_RE.search(line):
                    pending_exempt = True
                if CFG_TEST_RE.search(line):
                    pending_cfg_test = True
                attr_bracket_depth += line.count("[") - line.count("]")
                brace_depth += line.count("{") - line.count("}")
                continue

            if stripped.startswith("#["):
                if EXEMPT_ATTR_RE.search(line):
                    pending_exempt = True
                if CFG_TEST_RE.search(line):
                    pending_cfg_test = True
                attr_bracket_depth = max(0, line.count("[") - line.count("]"))
                brace_depth += line.count("{") - line.count("}")
                continue

            if not stripped:
                continue

            if pending_cfg_test:
                if "{" in line:
                    in_cfg_test_depth = brace_depth
                    brace_depth += line.count("{") - line.count("}")
                    pending_cfg_test = False
                    pending_exempt = False
                    continue
                if stripped.endswith(";"):
                    pending_cfg_test = False
                    pending_exempt = False
                    continue

            match = PUB_FREE_FN_RE.match(line)
            if match:
                fn_name = match.group(1)
                is_extern_fn = bool(PUB_EXTERN_FN_RE.match(line))
                if not pending_exempt and not is_extern_fn and fn_name != "main":
                    findings.append(
                        f"{rel}:{lineno}: public free fn `{fn_name}` must be moved into a Struct/Enum static associated fn (§5.7)"
                    )
                pending_exempt = False
                pending_cfg_test = False
            elif not stripped.startswith(("where",)):
                pending_exempt = False
                pending_cfg_test = False

        brace_depth += line.count("{") - line.count("}")
        if brace_depth < 0:
            brace_depth = 0

    return findings


def audit_one(path: Path, root: Path | None = None) -> List[str]:
    """Audit a single Rust file for directly exported top-level free `pub fn`."""
    if path.suffix != ".rs" or not path.is_file():
        return []
    if _is_test_path(path):
        return []
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    lines = _strip_comments_and_strings(raw)
    if root is not None:
        try:
            rel = str(path.resolve().relative_to(root.resolve()))
        except ValueError:
            rel = str(path)
    else:
        rel = str(path)
    return _scan_lines(lines, rel)


def iter_rust_files(root: Path) -> List[Path]:
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for fname in sorted(filenames):
            if fname.endswith(".rs"):
                p = Path(dirpath) / fname
                if not _is_test_path(p):
                    files.append(p)
    return files


def audit_tree(root: Path) -> Tuple[List[str], int, int]:
    all_findings: List[str] = []
    files_with_hits = 0
    checked = 0
    for path in iter_rust_files(root):
        checked += 1
        hits = audit_one(path, root)
        if hits:
            files_with_hits += 1
            all_findings.extend(hits)
    return all_findings, files_with_hits, checked


def main(argv: List[str]) -> int:
    if len(argv) > 2:
        print("usage: verify_no_pub_free_fn.py [ROOT]", file=sys.stderr)
        return 2
    root = Path(argv[1]).resolve() if len(argv) == 2 else Path.cwd().resolve()
    if not root.exists():
        print(f"error: path does not exist: {root}", file=sys.stderr)
        return 2
    if root.is_file():
        hits = audit_one(root, root.parent)
        files_with_hits = 1 if hits else 0
        checked = 1
    else:
        hits, files_with_hits, checked = audit_tree(root)
    for line in hits:
        print(line)
    print(
        f"=== pub-free-fn (§5.7): {len(hits)} violation(s) in {files_with_hits} file(s) ({checked} checked) ==="
    )
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
