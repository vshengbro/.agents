---
name: gemini-app
description: "Use when delegating an independent coding, research, or troubleshooting task to Gemini App Task mode. Excludes tasks requiring user-controlled credentials or approvals."
license: MIT
---

# Gemini App Task Delegation

Use the configured Gemini App Task mode for bounded work that can run independently in a connected project directory. Keep coordination, integration, review, and final verification in the parent session.

## Scope and safety

- Confirm the target directory is mounted before dispatching: `geminidock resolve-mount --dir <directory>`.
- Do not delegate work that requires credentials, keychain access, account authorization, or an approval only the user can provide.
- Do not assume Gemini's report proves a change or external side effect. Inspect files, run the requested checks, and verify remote state independently.
- Never dispatch the same task twice when a prior task is still running; use its task ID to retrieve the result.

## Dispatch

Write a complete brief with the goal, context, allowed paths, prohibited changes, acceptance commands, and evidence required. Require the task to save its report as `result.md` in its task directory and end the report with `DONE`.

Use the configured `gemini-app` MCP `dispatch` operation with the target directory and brief. For a long task, request background execution or a suitable wait interval. Record the returned task ID and result path.

## Follow-up and verification

- If dispatch returns `running`, query `status` with the same task ID; do not create a duplicate task.
- Continue an existing conversation with `followup` only when a further bounded request is needed.
- Read the result report, inspect all changed files, run acceptance checks, and independently verify any external write before reporting success.
- If the target directory is not mounted, stop and ask the user to connect the parent directory rather than attempting a different path.
