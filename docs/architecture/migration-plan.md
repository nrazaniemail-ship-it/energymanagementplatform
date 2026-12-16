# Architecture & Foundation Migration Plan

**Status:** Proposed  
**Principle:** additive, reversible and test-gated migration

## Phase 0 — Baseline and inventory

- Record current default branch, commit and directory inventory.
- Identify existing API routes, ORM models, Alembic history, settings, tests and bill-assessment behavior.
- Capture prototype screens and current user flows as acceptance references.
- Record unresolved product/domain questions.
- Establish CI checks before moving code.

**Exit criteria:** inventory and behavior baseline reviewed; no existing capability removed.

## Phase 1 — Architecture decisions and contracts

- Approve ADR 0001 and module boundaries.
- Define tenant, organization, enterprise, site, area, unit, equipment and EnMS scope concepts.
- Define API error envelope, pagination, filtering, timestamps, identifiers and versioning.
- Define measurement, unit, quality and provenance contracts.
- Generate OpenAPI and TypeScript contracts in CI.

**Exit criteria:** API and domain contracts reviewed; contract generation is reproducible.

## Phase 2 — Frontend foundation

- Add React + Vite + TypeScript strict application under `apps/web`.
- Pin Node and package manager versions and commit lockfile.
- Add Refine providers and route/resource configuration.
- Establish Ant Design theme tokens, RTL shell, localization and responsive navigation.
- Verify every adopted UI package against actual installed dependency versions.
- Add lint, typecheck, unit test and production build scripts.

**Exit criteria:** authenticated-ready shell, sample resource page backed by a mock/API data provider, RTL/LTR smoke test, clean build.

## Phase 3 — Backend hardening

- Separate API, application, domain and infrastructure concerns within existing FastAPI application.
- Replace implicit development assumptions with explicit environment configuration.
- Add PostgreSQL integration and Alembic migration checks.
- Implement authentication integration and server-side authorization.
- Enforce tenant scope on every tenant-owned read/write.
- Add audit events for privileged and business-critical changes.
- Preserve bill-assessment endpoints and add regression tests before refactoring.

**Exit criteria:** migrations run from empty database; authorization and cross-tenant denial tests pass; bill workflow regression suite passes.

## Phase 4 — Industrial data foundation

- Implement organization and industrial asset hierarchy.
- Define energy carrier, physical quantity, unit and conversion metadata.
- Implement meter/tag registry and measurement ingestion contract.
- Support source timestamp, ingestion timestamp, quality, provenance and correction history.
- Validate time-series storage option with representative volume, retention, aggregation and backup tests.
- Add production context and time alignment.

**Exit criteria:** import a representative steel plant dataset, trace each value to its source, detect invalid units/duplicates/gaps, and query data by site/asset/time range.

## Phase 5 — Analytics and EnMS enablement

- Implement energy balance and reconciliation.
- Implement configurable EnPI and EnB calculations with model metadata and validation.
- Implement energy review, SEU and opportunity workflows.
- Connect action plans and M&V to baseline and evidence.
- Map ISO clause applicability and evidence requirements by standard edition.
- Add audit and management-review workflows.

**Exit criteria:** a pilot site can complete a traceable energy review and follow an improvement action from opportunity to verified result.

## Phase 6 — Pilot readiness

- Security review and threat model.
- Backup/restore and recovery exercise.
- Performance and load tests using realistic data.
- Operational dashboards, logs, metrics and alerting.
- User acceptance tests with plant energy and production stakeholders.
- Documented deployment, upgrade and rollback runbooks.

**Exit criteria:** pilot acceptance checklist signed off; known limitations and support process documented.

## Migration safety rules

- No destructive schema changes without a migration and rollback/forward-fix plan.
- No removal of prototype behavior until replacement is accepted.
- No module is declared production-ready based solely on a screen or documentation.
- No tenant-owned query may omit authorization scope.
- No energy KPI is released without unit, boundary, time basis and calculation definition.
