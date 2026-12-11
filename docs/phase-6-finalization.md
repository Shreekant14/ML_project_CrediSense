# Phase 6 — Finalization

## Scope delivered

- Administrator workspace for creating accounts, changing active status, and reviewing the latest audit events.
- Role-aware navigation: user administration is exposed only to administrators in the frontend; backend routes enforce the same role boundary.
- Dashboard date is generated at runtime rather than being hard-coded.
- Consolidated project documentation with the correct interpretation of the Give Me Some Credit target.
- Existing Phase 1–5 features retained: authentication, applicants, applications, Random Forest training, prediction history, analytics, and CSV exports.

## Validation checklist

Run these checks in the local Docker environment:

1. `docker compose up --build` completes without build errors.
2. Admin can sign in, create a loan officer, activate/deactivate accounts, and inspect audit logs.
3. A loan officer cannot call `/api/v1/users` or `/api/v1/admin/audit-logs` successfully.
4. Applicant users cannot access staff-only applicant directory, prediction, or report functions.
5. Admin can upload a labelled dataset and train the fixed Random Forest.
6. A loan officer can create a distress prediction after a model has been trained.
7. Applications, analytics, and CSV exports reflect saved PostgreSQL records.
8. Restart containers and verify PostgreSQL data remains available.

## Known limits

- The project uses `Base.metadata.create_all` rather than a versioned migration framework. Do not assume schema changes are automatically migrated for an existing database.
- The dashboard and analytics are descriptive operational summaries, not validated credit-risk governance or fairness monitoring.
- PDF reporting, notification delivery, production cloud deployment, and formal model monitoring are outside this local college-project scope.
- The Random Forest output is tied to `SeriousDlqin2yrs` in the source dataset; it is not an approval recommendation or a generic loan-default probability.
