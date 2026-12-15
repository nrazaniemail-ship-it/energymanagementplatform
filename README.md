# Nemo (نمو) — Energy Management Platform (Steel Supply Chain)

**Live demo (GitHub Pages, synthetic data):** https://nrazaniemail-ship-it.github.io/energymanagementplatform/

ISO 50001-based industrial energy management platform, initially focused on steel (EAF, DRI, BF-BOF, reheating/rolling, utilities).

## Layout
- `docs/PROJECT_INSTRUCTIONS.md` — product thesis, 6-month pilot map, analytics and architecture rules
- `docs/references/` — steel domain, data architecture, ISO 50001 module map, pilot playbook
- `modules/bill-assessment/schema.sql` — draft PostgreSQL schema for the bill assessment module (electricity, gas, water)
- `backend/` — FastAPI + SQLAlchemy/Alembic backend, bill assessment vertical slice (see backend/README.md)
- `prototypes/nemo/index.html` — Nemo app UI prototype (home + bill assessment, icon in `icon.png`)
- `prototypes/launcher/index.html` — static RTL Persian launcher prototype (sample data only)

## Status
Pre-pilot design. All numbers in the prototype are sample data.
