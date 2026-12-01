# Windows terminal E2E

Six testRigor cases exercise the CLI through a hosted Windows desktop:

| Case | User workflow |
| --- | --- |
| TC-01 | Add, prioritize, complete and archive a task. |
| TC-02 | Keep active and completed tasks after reopening the terminal. |
| TC-03 | Filter by project, context and intersection; retain all tasks. |
| TC-04 | Append details while preserving priority and tags after reopening. |
| TC-05 | Cancel deletion, then confirm it while retaining another task. |
| TC-06 | Remove duplicates and preserve a distinct task after reopening. |

The native shell tests cover CLI logic. These cases add Windows launch,
keyboard input, visible terminal output, confirmation and session persistence.
They use an isolated portable package and reset its task files before use and
during successful cleanup. They do not access a user's normal todo
configuration.

## Run in GitHub Actions

See [CI.md](CI.md) for setup and operational details. The workflow is manual
and opt-in; normal pushes and pull requests do not dispatch desktop tests.

Configure a Windows desktop suite and these repository values:

| Type | Name | Value |
| --- | --- | --- |
| Secret | `TESTRIGOR_CI_TOKEN` | Credential authorized for that suite. |
| Variable | `TESTRIGOR_SUITE_ID` | Its suite ID. |
| Variable | `TESTRIGOR_E2E_ENABLED` | `true` to enable manual dispatch. |

Run **Windows desktop E2E (opt-in)** from the repository's default branch.
Missing configuration skips the desktop job. The runner builds this checkout,
checks the pinned portable runtime, verifies the package locally and uploads
it through CLI 3.0.0. Synchronous execution preserves the CLI exit status and
saves JUnit, source identity, harness hashes and build logs as an Actions
artifact.

The YAML UUIDs identify cases in the existing development suite. A different
suite needs an approved identity mapping and verification. Coordinate all
manual, local and CI runs sharing a suite; a new CLI run can cancel active
remote work. Routine CI omits `--explicit-mutations` and does not replace
saved suite content.

## Package and test conventions

The [Windows environment](../windows/README.md) documents the package
lifecycle. The hosted service extracts into a desktop directory with the
suffix `.zip.out`. CLI uploads can add a timestamp to the archive name. The
launcher opens PowerShell and requires one matching package beneath a desktop
directory; missing or ambiguous matches fail. This desktop CLI has no server,
HTTP URL or tunnel.

Only `test-cases/*.yaml` and `rules/*.txt` are executable contribution files.
Select all six with the `desktop` label; `phase4` selects only TC-02 through
TC-06. Supply all four rules for standalone syntax validation, including the
nested reset-and-close rule.

Clear the terminal before list assertions so old output cannot satisfy a
check. The hosted keyboard input uses explicit space, shift+= and shift+2
sequences for project/context symbols. Whole tag strings corrupted input in
this environment. Visual assertions handle count output and acknowledgments
where exact OCR gave false failures. These behaviors were verified on the
configured hosted Windows environment; other keyboard layouts need separate
validation.

The hosted service ran case flows concurrently even though suite metadata
reported one node. Submissions were serialized and fixtures were distinct in
the observed listings. Node metadata alone does not prove isolation or
sequential case execution.

## Verification scope

At application commit `2551c2dbcd2b778f387e52eb44fdd55ef9489eff`, the six
cases passed three consecutive clean runs on an unchanged harness and package,
with automatic retries confirmed at zero. One later authoritative CLI run also
passed:
[HsetdtCrSfTXPFYMj](https://app.testrigor.com/test-suites/N9yevCqLmn2jdkAZj/runs/HsetdtCrSfTXPFYMj).
Its CLI exit code was zero and JUnit reported six tests with no failures,
errors or skips. These results cover that existing cloud package.

The later [hosted workflow verification][hosted-run] built and uploaded commit
`fd2a1a45a8c187b5a7291bcc71f1eb41fe75d7a4`, then passed all six cases in
testRigor run `EKLX7JBWZbtMuYshN`. JUnit and the source/package identity
artifact were downloaded and checked. This is one clean hosted run of the
updated launcher, separate from the older reliability streak.

[hosted-run]: https://github.com/AntonioVCruz/todo.txt-cli/actions/runs/46769626280
