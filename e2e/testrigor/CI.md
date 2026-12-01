# Optional Windows desktop CI

Status: Phase 5 draft. Workflow structure and local checks are verified
separately from hosted execution. The updated project credential passed the
CLI's Node HTTPS access check and passed authoritative run `HsetdtCrSfTXPFYMj`
on 2026-12-01: six cases passed, CLI exit 0 and JUnit with zero
failures/errors/skips. Final saved case definitions and rule bodies match the
contributed files. Python urllib's default user agent returned 403 for the
same HTTPS endpoint; changing only its user agent to `node` returned a
recognized status. That 403 does not establish CLI authentication failure.
Hosted CI and the Windows cloud upload path remain unverified.

The proposed workflow runs only by manual dispatch on the repository's default
branch. It requires variable `TESTRIGOR_E2E_ENABLED=true`, variable
`TESTRIGOR_SUITE_ID`, and secret `TESTRIGOR_CI_TOKEN`. Missing configuration
skips the desktop job successfully. The secret maps to `TESTRIGOR_API_KEY`
only in the configuration check and CLI run. There are no PR, push or
scheduled triggers. There is no required branch-protection check; a dispatched
test failure still fails its job. Enabling or publishing the workflow requires
separate approval.

The Windows runner downloads checksum-pinned runtime/build tools and builds
the checked-out application through the upstream Makefile. It verifies the
package locally before uploading it with CLI 3.0.0 `--file-path`. CLI uploads
can add a timestamp to the archive name. Launch steps resolve one matching
`Desktop/*/todo-cli-desktop-win64/Start-Todo.cmd` from a verified PowerShell
console and stop on a missing startup banner or readiness check. The Run
dialog opens only the shell executable. No server, HTTP port or tunnel is needed.

Only `test-cases/*.yaml` and `rules/*.txt` under this directory are supplied.
The historical `phase4-drafts` directory is excluded. Routine CI omits
`--explicit-mutations`: it executes supplied definitions without replacing
saved suite content. An authoritative replacement remains a separately
authorized maintenance action. When used, the CLI derives rule labels from
`.txt` filenames; these differ from the existing phase labels. The server
retained the existing saved rule labels in the verified authoritative run;
runtime results included the filename labels inherited from the supplied
rules. Rule bodies matched.

Source commit, package digest, build metadata and harness hashes are saved in
`artifacts/desktop-package/ci/identity.json`, alongside synchronous JUnit
output and a redacted CLI log. If the upload path omits report generation, a
Node helper retrieves JUnit from the run report endpoint after the serialized
execution. The CLI exit status propagates to the job; a successful CLI result
also requires a complete passing JUnit report. Unique run/attempt artifact
names retain these files and local build logs for seven days. Remote desktop
diagnostic screenshots remain in testRigor; there are no container logs.
Artifacts contain no token or environment dump.

Concurrency uses the configured suite ID and never cancels an older workflow.
Every workflow sharing a suite must use the same group. GitHub concurrency
only coordinates jobs in that repository: coordinate local runs and other
repositories manually. The CLI can cancel an existing remote run when starting
another. Job timeout is 30 minutes; a timeout or manual cancellation does not
prove the remote run stopped. Check testRigor before dispatching again.
Automatic retries were last confirmed at zero for the development suite.

Before activation, resolve these ownership decisions with the maintainers:

- Trigger/check policy: manual default-branch dispatch; no required check.
- Suite: prefer a dedicated CI suite; coordinate use of the development suite.
- Credential: use a suite-authorized credential in the Actions secret.
- Service owner and billing: agree on a maintainer or external owner.
- Token custody: name an administrator; rotate after access
  changes/revocation.
- Failure triage: name an owner to review JUnit, logs and desktop screenshots.
- Removal: disable the opt-in variable, revoke the token and remove the
  workflow.

Do not configure a different suite blindly: confirm Windows type, uploaded
package behavior, rule bindings and retry policy. Existing YAML UUIDs identify
cases in the development suite; provisioning another suite requires an
explicit mapping and approved validation rather than reusing these UUIDs by
assumption.

Local preparation can use `python e2e/testrigor/ci.py gate` without
credentials; it reports disabled and performs no network or build. `build`
requires Windows and downloads pinned inputs if missing. `run` performs a
cloud execution and upload; run it only within an approved scope.
