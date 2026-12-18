# Windows desktop E2E demonstration

Six testRigor cases exercise the CLI through a hosted Windows desktop.
This optional demonstration adds launch, keyboard input, visible output and
session persistence checks alongside the project's native shell tests.

| Case | Workflow |
| --- | --- |
| TC-01 | Add, prioritize, complete and archive a task. |
| TC-02 | Preserve active and completed tasks after reopening the terminal. |
| TC-03 | Filter by project, context and their intersection. |
| TC-04 | Append details while retaining priority and tags after reopening. |
| TC-05 | Cancel deletion, then confirm it while retaining another task. |
| TC-06 | Remove duplicates while preserving a distinct task after reopening. |

Tests use a portable package with separate data and configuration. Each case
resets the package's task files before use and during successful cleanup.

## Build and inspect locally

On Windows x86_64, with Git and Python 3.13 available, run:

```text
python e2e/testrigor/ci.py build
```

The builder downloads checksum-pinned MinGit, GNU Make and chmod, archives
the checked-out commit and runs the upstream Makefile. It retains the
archive's recorded version because the snapshot has no Git metadata.
A package self-check verifies CLI behavior with temporary fixtures.

Extract `artifacts/desktop-package/ci-build/todo-cli-desktop-win64.zip`,
then open `Start-Todo.cmd`. The package includes Bash and its tools;
it requires no separate Git installation, WSL or administrator access.
`Verify-Package.cmd` checks the bundled tools and a CLI lifecycle.

Inside the terminal, use `todo`, `todo-status` and `todo-logs`.
`exit` closes it. Tasks persist across launches. `todo-reset` empties only
the package's `data/todo.txt`, `data/done.txt` and `data/report.txt`.
`Manage-Todo.cmd` supports install, status, logs, reset, restart and verify.

## Optional GitHub Actions

The `Windows desktop E2E (opt-in)` workflow runs only by manual dispatch
after the workflow is present on the repository's default branch.

| Type | Name | Value |
| --- | --- | --- |
| Secret | `TESTRIGOR_CI_TOKEN` | Credential authorized for the suite. |
| Variable | `TESTRIGOR_SUITE_ID` | Dedicated Windows desktop suite ID. |
| Variable | `TESTRIGOR_E2E_ENABLED` | `true` to enable execution. |

Missing configuration skips the desktop job. There are no cloud runs on
push, pull requests or a schedule. The workflow builds and checks the source
package, uploads it with CLI 3.0.0 and runs the six cases synchronously.
A successful job requires a complete passing JUnit report. A fallback
collector handles upload responses that omit CLI report generation.

Artifacts contain JUnit, source and package identity, harness hashes, a
redacted CLI log and build logs; retention is seven days. Screenshots remain
in testRigor. Test execution uses the suite owner's cloud account.
The job is advisory and has a 30-minute timeout.

Access to the same suite is serialized within the repository without
canceling older workflows. Coordinate other repositories and local runs too:
the CLI can cancel an existing suite run. A job timeout does not prove its
remote run stopped; check the suite before dispatching again.
To disable execution, unset the opt-in variable or remove the workflow.
The suite owner is responsible for credentials, rotation and failure triage.

## Test conventions

Case filenames supply stable names. The files contain no account-specific
case UUIDs. Only `test-cases/*.yaml` and `rules/*.txt` are supplied; use the
`desktop` label to select all six. Routine CI omits `--explicit-mutations`
and leaves saved suite objects unchanged.

The launcher opens PowerShell and resolves one exact inner package path
beneath the desktop. This handles timestamped upload filenames. Missing or
ambiguous matches and failed readiness checks stop the case. The CLI has
no server, HTTP endpoint or tunnel.

Lists are cleared before assertions to avoid matching stale output.
Explicit key sequences enter project/context symbols because whole tag
strings were corrupted in the tested terminal. Visual assertions handle
counts and acknowledgments where exact OCR gave false failures.
Other keyboard layouts require separate verification.

Hosted case flows ran concurrently despite one-node suite metadata.
Distinct fixtures and cleanup were observed; metadata alone does not
establish general platform isolation.

## Verification evidence

[Hosted run 46769626280][hosted-run] passed all six cases at commit
`fd2a1a45a8c187b5a7291bcc71f1eb41fe75d7a4`, with zero JUnit failures,
errors or skips. Its artifact records the built source and package checksum.
This is historical evidence for that revision, not a hosted result for
subsequent cleanup or rebasing. Current validation belongs in the PR checks.

[hosted-run]: https://github.com/AntonioVCruz/todo.txt-cli/actions/runs/46769626280
