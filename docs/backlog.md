# servicephilosophy · Engineering review backlog

18 December 2026 · [Scanned revision `f63352697412`](https://github.com/SignalSafeSoftware/servicephilosophy/commit/f63352697412a44a5361c443e88c8b84db047619) · `main`

## How to review

Start with the highest severity below. This snapshot has 6 review items, 14 grouped job diagnostics and no GitHub Code Quality inventory. See the scope decision below.

Check the linked evidence at the scanned revision before comparing current behavior. Each nested job checkbox covers repeated log lines in that job and step. Repetition does not establish multiple defects. Confidence is high that the recorded messages occurred. Impact remains a hypothesis until the suggested validation is complete.

Check a box only after recording the reviewer, date, decision and supporting link under the item. Keep deferred work unchecked with a reason and a review trigger. Retain existing warnings, thresholds and security controls during verification.

## Review order

- [Medium · 1](#medium-priority)
- [Low · 5](#low-priority)

## Medium priority

### PY-PATH · Verify Python extraction after the dynload warning

- [ ] **Medium · Review** — CodeQL reported “Failed to find dynload path”. Python 3 extraction continued. The warning alone cannot establish whether any import or file was missed.
- **Review** — Check the extractor version, interpreter search path and indexed project files. Compare source roots with the analysis inventory. If this is a hosted runner issue, record the runner image and upstream tracking link.
- **Verify** — Show a completed Python analysis for the same source roots and evidence that expected files were extracted. Keep the warning visible while an upstream fix is pending.

- [ ] `PY-PATH-01` · [Analyze (python) · 155373178136](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996157/job/155373178136) · `github/codeql-action/analyze` · 5 lines

## Low priority

### PY-PROBE · Classify the Python 2 discovery message

- [ ] **Low · Review** — The discovery probe failed to find Python 2 before the scanner continued with Python 3. This can be normal on current runners.
- **Review** — Confirm this is an optional probe and that no repository task requires Python 2. Do not reinstall an obsolete interpreter.
- **Verify** — Link the successful Python 3 extraction and record the probe as expected if coverage is intact.

- [ ] `PY-PROBE-01` · [Analyze (python) · 155373178136](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996157/job/155373178136) · `github/codeql-action/analyze` · 1 line

### PY-VERSION · Confirm the Python version used by CodeQL

- [ ] **Low · Review** — The discovery step selected Python 3 by default. Its minor version can differ from the package test runtime.
- **Review** — Compare the logged interpreter with the supported Python versions and syntax in the scanned files.
- **Verify** — Record the selected interpreter and confirm that extraction had no unsupported syntax or missing files.

- [ ] `PY-VERSION-01` · [Analyze (python) · 155373178136](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996157/job/155373178136) · `github/codeql-action/analyze` · 1 line

### QUALITY-SCOPE · Record the Code Quality coverage decision

- [ ] **Low · Decision pending** — GitHub Code Quality was off at the time of the scan. There is no finding count for this service. CodeQL security checks have a separate scope.
- **Review** — Consider the coverage already supplied by lint, tests and Sonar. Review cost and owner approval before changing settings.
- **Verify** — Document the decision and compensating checks, or link a complete first inventory if later enabled.

### SIGNATURE · Verify the scanner signing key

- [ ] **Low · Review** — GPG reported a locally uncertified signing key during scanner installation. An uncertified trust chain alone does not establish a bad signature.
- **Review** — Check the action revision, the successful signature result and the fingerprint against the publisher’s documented key. Keep the signature check enabled.
- **Verify** — Record the verified signer and action revision. Escalate a mismatch or a failed signature before running the scanner again.

- [ ] `SIGNATURE-01` · [Scan · 155373640510](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373640510) · `SonarSource/sonarqube-scan-action` · 1 line

### UV · Make uv selection reproducible

- [ ] **Low · Review** — The setup action could not infer a version and fell back to latest. A runner refresh can change the installer between otherwise identical runs.
- **Review** — Check the working directory and current project policy for uv. Prefer an existing supported version declaration over adding a second pin.
- **Verify** — Record the resolved version and confirm a clean locked install and the same validation jobs.

- [ ] `UV-01` · [Checks (Python 3.12) · 155373167330](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167330) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-02` · [Checks (Python 3.13) · 155373167651](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167651) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-03` · [Checks (Python 3.14) · 155373167996](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167996) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-04` · [Checks (Python 3.15) · 155373167713](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167713) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-05` · [Locked dependency audit · 155373167600](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167600) · `astral-sh/setup-uv@1db35dd8eee11c5894872e0b383ae6c406cf738d` · 1 line
- [ ] `UV-06` · [Smoke package · 155374361440](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155374361440) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-07` · [Tests (Python 3.12) · 155373167805](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167805) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-08` · [Tests (Python 3.13) · 155373167709](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167709) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-09` · [Tests (Python 3.14) · 155373167773](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167773) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line
- [ ] `UV-10` · [Tests (Python 3.15) · 155373167683](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238/job/155373167683) · `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951` · 1 line

## Evidence and limits

The scan recorded 2 successful runs at this revision. Failing open PRs numbered 0. GitHub reported 0 open Dependabot security alerts. Job links may require repository access. A successful workflow can contain retries, scanner errors or intentionally skipped checks.

[SonarCloud evidence](https://github.com/SignalSafeSoftware/servicephilosophy/actions/runs/50363996238) for `SignalSafeSoftware_servicephilosophy` matched the scanned branch and commit. The gate passed with 1448 measured lines and 508 conditions. The report showed zero uncovered lines or conditions, zero code issues and zero security hotspots. Dependency dispositions included 10 fixed and 2 marked safe. These results apply to the analyzed scope only.

## Review record

| Item ID | Reviewer and date | Decision or next review trigger | Evidence |
| --- | --- | --- | --- |
| | | | |
