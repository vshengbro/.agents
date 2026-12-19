#!/usr/bin/env python3
"""Bidirectional + mutation self-test for verify_no_pub_free_fn.py (§5.7)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
VERIFIER = SCRIPT_DIR / "verify_no_pub_free_fn.py"
sys.path.insert(0, str(SCRIPT_DIR))
import verify_no_pub_free_fn as mod  # noqa: E402


COMPLIANT_SRC = '''pub struct Service;

impl Service {
    pub fn run() -> bool {
        true
    }

    pub async fn fetch() -> usize {
        1
    }
}

pub trait Runner {
    fn execute(&self);
}

pub(crate) fn internal_helper() -> u32 {
    42
}

pub(super) fn parent_helper() -> u32 {
    7
}

fn private_helper() {}

#[proc_macro]
pub fn my_macro(input: TokenStream) -> TokenStream {
    input
}

#[proc_macro_attribute]
pub fn my_attr(attr: TokenStream, item: TokenStream) -> TokenStream {
    item
}

#[proc_macro_derive(MyDerive)]
pub fn my_derive(input: TokenStream) -> TokenStream {
    input
}

#[wasm_bindgen(start)]
pub fn wasm_entry() {}

#[unsafe(no_mangle)]
pub extern "C" fn ffi_entry() {}

pub extern "C" fn c_abi_entry() {}

extern "C" {
    pub fn foreign_sym();
}

const EXAMPLE: &str = "pub fn inside_string() {}";

#[cfg(test)]
mod tests {
    pub fn test_helper() {}
}
'''

VIOLATING_SRC = '''pub fn leaked_free_fn() -> u32 {
    1
}

pub async fn leaked_async_fn() -> u32 {
    2
}

pub const fn leaked_const_fn() -> u32 {
    3
}

pub unsafe fn leaked_unsafe_fn() -> u32 {
    4
}

pub struct Proper;

impl Proper {
    pub fn ok_associated_fn() -> u32 {
        5
    }
}
'''


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="self-test-pub-free-fn-") as tmp:
        root = Path(tmp)
        comp = root / "compliant" / "src" / "lib.rs"
        comp.parent.mkdir(parents=True)
        comp.write_text(COMPLIANT_SRC, encoding="utf-8")

        test_dir_file = root / "compliant" / "tests" / "helper.rs"
        test_dir_file.parent.mkdir(parents=True)
        test_dir_file.write_text("pub fn ok_in_tests() {}\n", encoding="utf-8")

        viol = root / "violating" / "src" / "fn.rs"
        viol.parent.mkdir(parents=True)
        viol.write_text(VIOLATING_SRC, encoding="utf-8")

        r_ok = subprocess.run(
            [sys.executable, "-B", str(VERIFIER), str(root / "compliant")],
            capture_output=True,
            text=True,
            check=False,
        )
        assert r_ok.returncode == 0, f"compliant should pass: {r_ok.stdout}\n{r_ok.stderr}"
        assert "0 violation(s)" in r_ok.stdout, r_ok.stdout

        r_bad = subprocess.run(
            [sys.executable, "-B", str(VERIFIER), str(root / "violating")],
            capture_output=True,
            text=True,
            check=False,
        )
        assert r_bad.returncode == 1, f"violating should fail: {r_bad.stdout}\n{r_bad.stderr}"
        assert "4 violation(s)" in r_bad.stdout, r_bad.stdout
        for name in ("leaked_free_fn", "leaked_async_fn", "leaked_const_fn", "leaked_unsafe_fn"):
            assert name in r_bad.stdout, f"missing {name} in:\n{r_bad.stdout}"
        assert "ok_associated_fn" not in r_bad.stdout, r_bad.stdout

        hits = mod.audit_one(viol, root / "violating")
        assert len(hits) == 4, hits
        assert mod.audit_one(comp, root / "compliant") == []
        assert mod.audit_one(test_dir_file, root / "compliant") == []

        orig_re = mod.PUB_FREE_FN_RE
        try:
            mod.PUB_FREE_FN_RE = mod.re.compile(r"$^")
            assert mod.audit_one(viol, root / "violating") == [], "mutation check failed"
        finally:
            mod.PUB_FREE_FN_RE = orig_re

    print("PASS: self_test_no_pub_free_fn (compliant=0, violating=4, mutation verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
