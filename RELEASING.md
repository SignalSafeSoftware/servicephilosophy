# Releasing `servicephilosophy`

The current release is **0.1.3**, verified from actual PyPI wheel/sdist metadata and runtime bytes at source commit `86b76bb59eefd4830a92c2eb8dfe290f1afce2f2`. Repository: [SignalSafeSoftware/servicephilosophy](https://github.com/SignalSafeSoftware/servicephilosophy).

## Checks and artifacts

```sh
uv sync --frozen --extra dev
uv lock --check
uv run ruff check src tests scripts docs/examples
uv run ruff format --check src tests scripts docs/examples
uv run mypy --strict src scripts docs/examples tests
uv run bandit -r src -q
uv run pytest -q
uv run python scripts/smoke_package.py
```

The smoke script builds wheel/sdist, validates metadata, installs the actual wheel
in a clean environment, and verifies public imports and `py.typed`. Inspect both
archives for source/metadata ownership before approving their hashes.
Run `docs/examples/factory_service.py`; runtime dependencies must remain empty.

### Complete package qualification

CI covers Python 3.12, 3.13, 3.14 and 3.15. The package, smoke script, quality
helpers and executable documentation example must retain 100% line and branch
coverage. `scripts/quality.py coverage` normalizes the real Coverage.py file paths
without changing hit counters; `scripts/quality.py audit` exports every locked
registry version and artifact hash, including platform-specific dependencies.
The independent full-lock advisory audit checks all severities.

The required Scan job also runs the shared verifier's tests with its separately
hash-pinned coverage tool and requires 100% coverage of that implementation. It
indexes both owned Python sources and the verifier, then checks exact checkout
revision/analysis identity, all active findings including Accepted, hotspots,
overall/new dependency risks and raw uncovered line/condition counts. See
[the shared completion policy](.codex/skills/sonar-code-audit/SKILL.md) and
[`sonar-coverage.json`](sonar-coverage.json) for executable ownership and report
inputs. No eligible authored file has a coverage exception.

Complete package qualification requires every package check, audit, scan and
artifact consumer check to succeed. Missing credentials, inaccessible evidence
or a fork's deliberately skipped trusted scan cannot establish qualification.
Existing fork tests remain available without exposing scanner credentials.
An optional already-authorized `SONAR_READ_TOKEN` can supply read access;
missing private metrics remain a verification failure. Tag scans additionally
require the checked-out revision to equal the freshly fetched Git default-branch
head before analysis, preventing an older tag from replacing main's evidence.
This does not authorize release dispatch or tag creation.

Build dependencies use setuptools `>=84.2.1,<85` and wheel `>=0.46.2,<1`.
They are build tools, not runtime dependencies. The frozen development lock also
records both build tools. Package smoke and CI build with `--no-isolation` after
the frozen tool installation so the audited versions produce the artifacts. The source version, built metadata,
imported version and approved tag must agree; do not select a tag from a dirty checkout.

## Coordinated unpublished dependencies

For release preparation, test exact built upstream archives in disposable consumers.
A candidate dependency need not already exist in the public registry. Do not invent
registry URLs/hashes, commit temporary local source overrides, or claim a stale lock
passed frozen verification. Publish approved upstream packages first; regenerate
this repository's real registry lock, rerun frozen CI and installed-artifact checks,
and verify the runtime payload matches the reviewed candidate before dependent publication.

## Existing workflow interfaces

`.github/workflows/ci.yml` runs checks/tests on PRs. Every same-repository PR scans
and waits for the configured quality gate; forks receive no scanner secret.
Pushes to `main`, `v*`
tags and manual dispatch run scanning. Release requires successful checks, tests,
scan and package smoke; a skipped/failed scan cannot publish.

**Manual dispatch on `main` is a publishing action.** It is not a check-only preview.
After explicit release approval and all required checks, use the exact approved
`v0.1.3` tag on the reviewed main commit (or the existing approved main dispatch).
A PR, release note or this file does not itself authorize tag creation or upload.
Do not retag or retry a version until registry readback proves whether it exists.

## Publisher identity and verification

Existing PyPI trusted publisher: owner `SignalSafeSoftware`, repository `servicephilosophy`,
workflow `ci.yml`, environment `pypi`. GitHub grants `id-token: write` only to the
publish job. Scanner configuration uses `PACKAGES_SONAR_TOKEN`; no credential
values belong in docs, build artifacts or review packets. Automatic Sonar analysis
must remain off because CI submits coverage-backed analysis.

After publication, read back wheel/sdist and metadata from PyPI, check version,
license, dependencies, imports and runtime/source hashes, then update the coordinated
consumer locks. Registry success and host adoption/deployment are separate evidence.
