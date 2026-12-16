---
name: no-local-identifiers
description: >-
  Blocks local machine paths and hardware MAC addresses from commits.
  Use when committing, reviewing a staged diff, writing git hooks, or
  when a path, drive letter, home directory, or MAC address might land
  in tracked files or commit messages.
---

# No local paths or MAC addresses in commits

A commit is shared history. A disk path or a hardware address identifies a machine or a device and must not be recorded there.

## Never stage

- A drive-letter path (a letter, a colon, then a slash or backslash).
- A home directory written with a leading slash (`Users` or `home`).
- A hardware MAC address (six hex pairs separated by colons).

This includes scripts, docs, comments, commit messages, and examples. A placeholder such as `AA:BB:…` is still a MAC-shaped string. Describe the value in words, or pass it through an environment variable whose name is committed and whose value is not.

Project defaults that are already public (a documented COM port number) are not MAC addresses. Do not add a new device address to make a script convenient.

## Hook

`scripts/pre-commit` in this skill scans **added** lines of the staged diff only. It exits non-zero when a line contains a drive path, a home directory, or a colon-separated hardware address.

Install it by copying that file to `.git/hooks/pre-commit`. Do not change git config and do not set `core.hooksPath`. A repo may also keep a tracked copy at `githooks/pre-commit`; each clone still needs the copy under `.git/hooks/` because Git does not run `githooks/` on its own.

The hook script must not contain a literal path or a literal address, or it rejects itself the next time it is staged.

A same-line marker `git-allow-identifier` skips that one added line. Use it only for a clearly fake fixture inside this hook's own test. Do not use it to commit a real path or a real device address.

## Before you commit

1. Read `git diff --cached`.
2. If a path or address is present, delete it or move the value to an environment variable.
3. Run the hook on the staged diff. A clean hook is the gate, not a reason to rewrite history later.
