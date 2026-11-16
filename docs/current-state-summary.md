# servicephilosophy current-state summary

Updated 2026-11-08. This checkpoint verifies local source-manifest versions and documentation ownership. It does not establish registry publication, deployment or a new full-package audit.

## Documentation checkpoint — 2026-11-08

The simulator editor follow-up preserves this package's existing package ownership and source metadata. No implementation or dependency change for this package is introduced by the collection layout, row highlight or Delete-spacing work. See the [ecosystem checkpoint](../../docs/current-state-summary.md) for the current host/candidate boundaries. Tests for this package were not rerun in this documentation-only refresh; historical verification remains dated evidence.

## Current role and source metadata

Generic Python service foundations, independent of product routing and UI.

| Distribution | Source version | Source authority |
| --- | --- | --- |
| `servicephilosophy` | `0.1.1` | [`pyproject.toml`](../pyproject.toml) |

Source versions, installed host versions and staged candidate versions are separate authorities. See the [complete ecosystem inventory](../../docs/package-inventory.md) and [DeliveryPlus consumption summary](../../../DeliveryPlus/docs/ai/signalsafe-packages.md).

## Current integration checkpoint

No implementation, API, dependency, adoption or release change for this package is claimed by the simulator-editor extraction. Only its source metadata and documentation entry points were refreshed here; tests for unrelated packages were not rerun. Current DeliveryPlus local Home/database boundaries are described by the [project context](../../../DeliveryPlus/docs/ai/project-context.md), not by older proposed-tenancy notes.

## Historical inspection record

The preserved material below describes its original dated inspection. Its uses of “current”, version tables, planned tenancy work and test counts are historical; the source snapshot above and current host documentation take precedence. No new verification of those older claims is implied.

Source inspection: 2026-10-15. This records the local source state and a future DeliveryPlus change; it does not certify registry publication, deployed versions or new test execution.

### Current source

Small typed factory-aware base and protocols for service/repository components, without a domain model or runtime dependencies.

| Language | Distribution | Source version | Authority |
| --- | --- | --- | --- |
| Python | `servicephilosophy` | `0.1.1` | `pyproject.toml` |

`ServiceRepository` stores an optional generic factory and exposes `factory`, `maybe_factory` and `has_factory`. `RepositoryFactoryProtocol` is a marker; neither API knows SQL, HTTP, companies, tenancy or frameworks.

### Planned customer-subdomain impact

No package API change is expected. DeliveryPlus constructs a factory with its already selected session and opaque authenticated context. Keep Company entities, host registry/grants, database lookup and security policy in administration/runtime host adapters; do not add tenant-aware service bases or rename Company into a portable Organization entity.

Status: **No shared tenancy change expected; host factory composition changes.** This documentation refresh changes no runtime code, API contract, dependency, artifact pin or package version.

The DeliveryPlus [feature plan](../../../DeliveryPlus/docs/features/customer-subdomains.md) owns the proposed direct `company123.deliveryplus.local` login and one database per customer. Company records, trusted host registry, central entitlement definitions and company grants remain administration-only; opaque auth/job tenant identity remains a host security boundary. Portable packages must not recreate Company as a renamed generic entity. The [ecosystem summary](../../../DeliveryPlus/docs/ai/signalsafe-packages.md) maps related packages and the host [architecture handoff](../../../DeliveryPlus/docs/ai/project-context.md) separates current implementation from the target.

### Evidence and next checks

- [`src/servicephilosophy/repository.py`](../src/servicephilosophy/repository.py) (line 10)
- [`src/servicephilosophy/protocols.py`](../src/servicephilosophy/protocols.py) (line 23)

Keep the existing strict typing, unit tests and package checks when implementation changes. Documentation checks cover this refresh only.

- Factory lifetime and authenticated context propagation require host verification.
