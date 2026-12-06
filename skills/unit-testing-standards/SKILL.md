---
name: unit-testing-standards
description: "Use when adding, changing, debugging, or reviewing unit-tested behavior to enforce evidence-based existence checks, test-first delivery, and correctness over green suites. Excludes visual-only review and infrastructure setup."
license: MIT
---

# Unit Testing Standards

## Index

§1 Mandatory Rules · §2 Test Design & Workflow · §3 Verification & Delivery

## 1. Mandatory Rules

1. **No Source-Read Existence Checks**: Never open or inspect implementation files merely to decide whether code exists. Establish presence or absence through deterministic external evidence such as paths, symbol indexes, public API metadata, test results, or build artifacts. Read implementation only for behavior review, debugging, or modification.
2. **Tests Before Implementation**: For every new feature, bug fix, or behavior change, write the unit test first and run it to observe the expected failure before writing or changing production code.
3. **Correctness Beats Green Tests**: Never weaken assertions, alter expected results, skip cases, or rewrite test judgment logic to make a failing test pass. When observed behavior is wrong, fix the implementation. Change a test only when the requirement itself is proven wrong, with documented evidence and explicit review.

## 2. Test Design & Workflow

- **Behavioral Contract**: Test observable results, boundaries, and failure modes through stable public interfaces; avoid asserting private structure or incidental implementation details.
- **RED → GREEN → REFACTOR**: Add one focused failing test, implement the minimal correct change, verify the test and full suite pass, then refactor without changing behavior.
- **Bug Fixes**: Reproduce the defect with a failing regression test before editing the implementation.
- **Test Integrity**: Keep expected values independent of the implementation. Do not derive expected results from the code under test.
- **Specification Changes**: If a test encodes the wrong requirement, correct it only after the intended behavior is confirmed from authoritative requirements; record why the expectation changed.
- **Existence Evidence**: Prefer file paths, exported symbols, compiler/test discovery, and generated API metadata over reading source bodies.

## 3. Verification & Delivery

- Run the targeted test before implementation and confirm RED for the intended reason.
- Run the targeted test and full unit suite after implementation; confirm GREEN with no skipped or weakened tests.
- Review the final diff: production fixes must not silently modify test expectations or judgment logic.
- Report exact commands/results and any requirement-driven test changes.
