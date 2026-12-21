# macbackup contributor instructions

**Documented macbackup version: `0.16.0`.**

These instructions apply to the standalone macbackup repository.
Follow the [BackupKit instructions](https://github.com/kevinmuka/backupkit/blob/main/AGENTS.md)
for suite-wide conventions.

## Start with the checkout in use

- Identify which repository and branch contain the implementation before editing. Use the current code and tests to confirm behavior. Read the relevant manual section, then the policy guide or changelog when you need the reason for a decision.
- BackupKit can pin this repository as its `macbackup/` submodule. In the dotfiles checkout the resulting path is `tools/backupkit/macbackup/`. Follow the applicable BackupKit and dotfiles instructions when changing that integration. Keep the launcher and Zsh bridge small, publish a tested, fetchable macbackup commit first, then update the BackupKit gitlink and the dotfiles suite pin in that order.

The [English manual](README.md) and its [Italian translation](README.it.md)
describe the user contract. The [policy guide](docs/POLICY_DESIGN.md) explains
selection rules and their rationale, the [changelog](docs/CHANGELOG.md) records
technical history and verification, and the [TODO](docs/TODO.md) tracks open work.

The implementation lives in `app/` and tests live in `tests/macbackup/`.
The launcher is `bin/macbackup`, the Zsh completions live in `completions/zsh/`,
and the release builders live in `scripts/`. Use the shared Notion project page
for goals and decision context when available. Keep implementation instructions
and specifications in Git so a checkout is sufficient to work on the project.

## Preserve backup and recovery guarantees

- Keep selection in macbackup. Use the same policy for local selection and remote classification, and give rclone an exact file manifest. Preserve typed paths, rule precedence, explicit-only handling, and the protections for credentials, state, symlinks, and hard-link aliases. A missing active source or unreadable selected tree must fail safely before an archive plan can treat it as empty.
- Keep `check` and `preview` read-only for backup sources and cloud copies. Remote preview describes a plan at the time it was read. A run must recalculate it and enforce `max_delete` before writing. Verify checks the selected sources against `current`.
- Keep readable `plain` and encrypted `private` areas separate. Archive the old current copy before uploading a file to the other area. An interrupted move can leave the previous copy in history. History is sparse, and moving a file to private does not encrypt its previous plain history. Retained copies are removed only through an explicit, scoped operation such as `forget`.
- Treat incomplete work as incomplete. Preserve operation locks, path validation, and the distinction between planned work and confirmed work in saved reports. Keep destructive actions behind the existing plan and apply checks. Preserve read-only mounts and explicit restore safeguards for overwrites and symlinks.
- Keep user settings, credentials, crypt keys, real paths, inventories, and reports out of examples, fixtures, and release files. Use synthetic files and disposable local or crypt remotes for development. Run commands against the user's live storage only when the user requests that operation.

## Change the CLI and documentation together

- Keep the runtime compatible with Python 3.11 and later and the Python standard library. Put parsing in `cli.py`, policy and traversal in their existing modules, remote operations in `commands/`, and shared inventory, transport, and state logic in their respective modules. Reuse checks shared by multiple commands.
- English is the source language. Use `app/locales/it.py` for Italian and keep `MACBACKUP_LANG` as the language selector. Preserve command and flag names, JSON field names and types, exit statuses, and the ability to read existing reports unless the change explicitly introduces a compatibility break.
- When commands, flags, or accepted values change, check the parser, both localized help paths, and both Zsh completion files. Completion must work offline without executing macbackup or rclone.
- When configuration changes, check the `init` templates, built-in defaults, validation, and compatibility with existing setups. Keep documented examples usable and clearly distinguished from defaults.
- Update the English manual first when user-visible behavior changes, then update the Italian manual in the same change. Cover relevant defaults, errors, interruption, and recovery. Update `POLICY_DESIGN.md` when rule precedence, safety guarantees, or their rationale change.
- Use `CHANGELOG.md` as a technical history for maintainers. Record material changes and their rationale, compatibility or recovery implications, checks actually run, and open limits. The manuals describe current behavior. Keep unfinished work in `TODO.md` and update it when the work is completed or its status changes.

## Versioning and documentation

Apply the [shared BackupKit versioning conventions](https://github.com/kevinmuka/backupkit/blob/main/AGENTS.md#versioning-and-releases). The following checks and release procedures belong to this standalone repository.

- Maintain macbackup's independent `MAJOR.MINOR.PATCH` source version in `app/__init__.py`; `macbackup --version` reads that value.
- Review and align the version labels in this file, `README.md`, `README.it.md`, `docs/POLICY_DESIGN.md`, `docs/CHANGELOG.md` and `docs/TODO.md`. Keep both manuals aligned in meaning and preserve the Italian version label. The macbackup tests check the source version, launcher in both languages, document labels, dated version entry in the changelog and release metadata. Include any new component documents in the version check.
- Use `macbackup-vVERSION` for a published macbackup release.
- Generate the Homebrew formula, archive, and checksums from the same build; the release builder derives the version from the built command's `--version`. Verify the install from outside the checkout and distinguish a local package test from installation through a published tap. Check any affected public documentation and report if it still needs updating.

## Verify at the right scope

Run focused tests for the affected behavior, including failure or interruption when relevant. Use the full macbackup suite for changes to selection, remote planning, recovery, or shared contracts:

```sh
python3 -B -m unittest discover -s tests/macbackup -t tests -p 'test_*.py'
```

For CLI changes, exercise the launcher with both languages and compare text, JSON and exit behavior as applicable. For completion changes, use the existing Zsh tests that send Tab to an interactive shell. For packaging or layout changes, run the package tests and exercise the installed entry point from outside the checkout. Review `git diff --check` and report any skipped checks or live-provider behavior that remains unverified.
