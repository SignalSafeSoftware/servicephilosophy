# Dependency security

Maintainer: SignalSafeSoftware repository owners. Review this baseline monthly and
when workflows, package managers, default branches or publishing methods change.

## Protection baseline

- Dependabot alerts, dependency graph and automatic security updates are enabled.
- `.github/dependabot.yml` schedules version updates for the repository's owned
  manifests and workflows. Keep documented compatibility ignores; a major upgrade
  requires its normal coordinated migration.
- Every pull request runs `Dependency review`: GitHub dependency review (new high/critical vulnerabilities in runtime, development and unknown scopes).
- The default branch (`main`) uses the `Dependency protection`
  repository ruleset: pull requests, resolved conversations and required checks;
  deletion and force pushes are blocked. No routine bypass is configured.
- Independent review is required where the project's contribution instructions
  require it. The ruleset does not require an unavailable second maintainer's
  approval in this single-maintainer organization.

## Required check contexts

- `Checks (Python 3.12)`
- `Checks (Python 3.13)`
- `Checks (Python 3.15)`
- `Dependency review`
- `Smoke package`
- `Tests (Python 3.12)`
- `Tests (Python 3.13)`
- `Tests (Python 3.15)`

These names match GitHub Actions check contexts. After a workflow/job rename,
update the ruleset in repository Settings → Rules before relying on the new name.
Keep required workflows eligible for every pull request to the protected branch;
workflow-level path filters can otherwise leave required checks pending forever.

## Handling dependency updates

Inspect the release notes and dependency diff. Merge only after the required and
applicable checks pass. Major versions, peer/runtime changes and documented
compatibility exceptions require review and relevant integration verification;
no blanket Dependabot auto-merge is configured. Vulnerability alerts can exist
before a patch is available; enabling protection does not resolve that backlog.
Do not dismiss an alert merely to obtain a passing check.

## Whole-lock and Sonar verification

Every PR audits every registry package/version in `uv.lock`, including transitive
and development dependencies and packages selected only on other platforms, with
hash-verified inputs and no package installation/build by the advisory scanner.
This complements GitHub's high/critical PR dependency review. Unmapped advisories,
malicious-package and license policy findings still require the separate Sonar
inventory review; pip-audit does not establish those inventories are clean.

Every trusted PR runs Sonar after successful checks, tests and the whole-lock
audit, and waits for the configured quality gate. The existing required
`Smoke package` context aggregates those prerequisites and the eligible Sonar scan
before building and checking the package. It runs after failed/skipped prerequisites
and fails explicitly; only a fork PR may skip the secret-backed scan. Fork PRs
receive no scanner secret. No branch-protection setting change is needed.

The development Docutils minimum is 0.23.1, fixing
[CVE-2026-144963](https://github.com/advisories/GHSA-c3cf-rq9c-2hg9),
[CVE-2026-144965](https://github.com/advisories/GHSA-7284-627f-6q4p) and
[CVE-2026-144966](https://github.com/advisories/GHSA-v94f-35v7-v735).
Runtime dependencies remain empty.

The Wheel build-tool floor is 0.46.2, fixing
[CVE-2026-24049](https://github.com/pypa/wheel/security/advisories/GHSA-8rrh-rw8j-w5fx).
Both build tools are recorded in the development lock and audited with its full
graph; artifact checks use those frozen tools with build isolation disabled.

## Setuptools Unicode exclusion advisory — 2026-12-13

The fresh PR scan reports CVE-2026-145817 for the newly frozen build tool Setuptools 84.2.1 (Sonar Low; CVSS 5.7 Medium). The registry still has no fixed release. The owning [data exclusion review](https://github.com/pypa/setuptools/pull/5375) and [package discovery review](https://github.com/pypa/setuptools/pull/5398) concern NFC/NFD mismatches between exclusion patterns and names on disk.

For this exact package, all 50 tracked input paths, 20 normal sdist paths and 10 normal wheel paths are ASCII and NFC. No `exclude-package-data` or package-discovery exclusion is configured; the manifest's `prune tests` pattern is ASCII. All five package source/typing members in the normal wheel match the checked-in source hashes. The required Unicode mismatch does not occur in these verified inputs or outputs. Setuptools is a frozen build tool, absent from the default consumer's runtime requirements; that scope alone is not the reason for the decision.

Independent Simulator Core review executed the archive/source inventory and verified the actual packaging declarations. The user approved evidence-backed reviewed dispositions. The package-specific Safe proposal applies to this reviewed build only, and does not claim an upstream fix. Re-review for non-ASCII or untrusted build inputs, packaging/discovery/exclusion changes, artifact membership changes or a supported fixed release. The provider decision and final analysis are verified separately; a zero pip-audit result did not cover this advisory.

The coverage producer also normalizes all six owned Python file paths to the repository root before upload. Verification preserves every line/branch hit and every non-path coverage attribute; Python 3.12–3.15 are declared explicitly to the analyzer.
