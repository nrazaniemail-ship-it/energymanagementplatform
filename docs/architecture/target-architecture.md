# Nemo Target Architecture

**Status:** Proposed baseline v1.0

## 1. Architecture principles

1. Industrial workflows first: daily operational value must not be subordinated to compliance paperwork.
2. One source of truth: master data, measurements, production context and evidence are governed centrally.
3. Explicit boundaries: modules own their domain rules and persistence; cross-module access uses application interfaces or published events.
4. Traceability by design: every important measurement, transformation, calculation, recommendation and approval has provenance.
5. Tenant isolation by default: every tenant-owned record is scoped and authorized server-side.
6. Standards are capabilities, not isolated silos: ISO workflows consume shared domain data.
7. Incremental evolution: retain useful existing behavior and migrate behind stable contracts.
8. Explainable analytics: baselines, EnPIs and savings calculations retain model version, inputs, assumptions and validation results.

## 2. Logical layers

### Presentation
React, Vite and TypeScript. Refine provides application composition patterns (routing, resources, data providers, auth providers and access control). Ant Design Pro is a design reference, not a requirement to import its entire application scaffold. Use Ant Design components selectively after checking peer dependencies, licensing, maintenance and compatibility. Provide Persian RTL and English LTR from the beginning.

### API / application
FastAPI routers expose versioned REST resources. Application services implement use cases, transaction boundaries, authorization checks and orchestration. Pydantic schemas define request/response DTOs. OpenAPI is the source for generated TypeScript API types.

### Domain
Pure domain rules and entities for organization, industrial asset hierarchy, energy carriers/streams, meters and tags, production context, bills, energy review, SEUs, EnPIs, EnBs, objectives, action plans, operational control, M&V, audit and management review. Domain code must not depend on FastAPI, SQLAlchemy or UI libraries.

### Infrastructure
SQLAlchemy repositories, Alembic migrations, PostgreSQL, optional TimescaleDB, object storage, background jobs, identity provider integration, logging, metrics and external industrial connectors.

## 3. Backend module contract

Each backend module should follow a consistent internal shape where complexity warrants it:

```text
modules/<module>/
  api/              # FastAPI routers and dependency wiring
  application/      # use cases, commands, queries, DTO mapping
  domain/           # entities, value objects, policies, domain events
  infrastructure/   # ORM mappings, repositories, external adapters
  tests/
```

Do not create empty layers mechanically. A small module may start with fewer files, but dependencies must point inward: API and infrastructure depend on application/domain; domain depends on neither.

Initial bounded contexts:
- identity_access
- organizations
- industrial_structure
- energy_resources
- measurement
- production_context
- bill_assessment
- energy_performance
- energy_review
- improvement_actions
- measurement_verification
- enms_management
- reporting
- integrations

## 4. Frontend feature architecture

Organize by business capability rather than technical file type:

```text
src/
  app/                 # router, providers, app shell
  routes/              # route composition
  features/
    organizations/
    industrial-structure/
    meters/
    data-quality/
    production/
    bills/
    energy-performance/
    energy-review/
    actions/
    m-and-v/
    enms/
    reports/
  shared/
    api/               # generated OpenAPI client/types and data provider
    auth/
    components/
    hooks/
    i18n/
    layout/
    permissions/
    theme/
    utils/
  assets/
  styles/
```

Feature modules own pages, feature-specific components, hooks and validation. Shared code is promoted only when at least two features genuinely reuse it. Avoid a giant global components folder.

## 5. Data and integration

- PostgreSQL is the transactional source of truth.
- Time-series persistence is accessed through a dedicated abstraction. TimescaleDB is a candidate extension, not an assumed dependency until load, retention, hypertable and backup tests pass.
- Raw imported files are stored in object storage; metadata, checksum, ownership and processing status are stored in PostgreSQL.
- Ingestion is idempotent and records source, timestamp, unit, quality status and transformation lineage.
- Industrial protocols (OPC UA, Modbus, MQTT, historian exports) terminate in adapters; domain modules consume normalized measurements, never protocol-specific payloads.
- Background processing handles imports, OCR, aggregation and long-running analytics. The initial implementation may use a simple worker; do not introduce a broker until workload requires it.

## 6. Energy domain requirements

Model energy carrier and physical quantity separately. Support electricity, natural gas, fuels, steam, compressed air, oxygen, nitrogen, argon, water and relevant process gases where applicable. Distinguish purchased energy, generated energy, recovered energy, exported energy and internal transfers to avoid double counting.

Measurement records must preserve:
- asset/meter/tag and organizational scope;
- observed value and unit;
- event time and ingestion time;
- source and source record identifier;
- quality/validation status;
- raw and normalized values where transformation occurs;
- correction history and actor.

Production context must be time-aligned with measurements and include product/grade, route, heat/batch where applicable, throughput, operating state, planned/unplanned downtime and relevant process variables. For steelmaking, EAF, DRI, BF-BOF, ladle furnace, casting, reheating and rolling must be modeled as configurable process routes, not hard-coded assumptions.

## 7. ISO 50000 capability model

ISO requirements should map to configurable workflows, evidence records, responsibilities, approvals and audit trails. Shared domain data should support energy review, SEU determination, EnPI/EnB, objectives, action plans, operational control, monitoring, internal audit and management review. Keep standard edition, clause mapping and applicability metadata versioned. The software supports implementation; it does not itself certify conformity.

## 8. Quality attributes

- Security: authenticated identity, server-side authorization, tenant isolation, least privilege and auditable privileged actions.
- Reliability: idempotent ingestion, explicit transaction boundaries and recoverable background jobs.
- Performance: pagination, filtering, bounded queries, indexes and time-series aggregation.
- Observability: structured logs, request IDs, metrics, health/readiness endpoints and error correlation.
- Maintainability: typed contracts, module ownership, ADRs and automated checks.
- Localization: locale-aware numbers, dates, units and RTL/LTR layout.
