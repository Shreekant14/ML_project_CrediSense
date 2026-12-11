# Phase 5 — Application integration, analytics and exports

## Included

- Staff-facing applicant directory: create, list and archive applicant records.
- Loan application workflow: create applications, list records and update operational status.
- Optional association of a Give Me Some Credit distress prediction with an existing loan application.
- Prediction records retain the applicant and application identifiers when linked.
- Database-backed dashboard aggregates and recent applications.
- Risk distribution and portfolio analytics endpoints.
- CSV exports for applications and predictions.

## API endpoints

- `GET /api/v1/analytics/dashboard`
- `GET /api/v1/analytics/recent-applications`
- `GET /api/v1/analytics/risk-distribution`
- `GET /api/v1/reports/applications.csv`
- `GET /api/v1/reports/predictions.csv`
- Existing `/api/v1/applicants`, `/api/v1/applications` and `/api/v1/predictions` endpoints remain in use.

## Database change

Phase 5 adds nullable `predictions.application_id`. On startup, the API performs a small additive PostgreSQL migration for databases created in earlier phases. Existing prediction rows remain standalone and are not deleted.

## Risk interpretation

Risk bands are descriptive groups of the Give Me Some Credit `SeriousDlqin2yrs` model estimate: Low < 20%, Medium 20% to < 50%, High >= 50%. These bands are UI groupings, not lending cutoffs or approval recommendations. The model target is serious delinquency within the dataset's two-year observation period, not loan repayment for a newly created application.

## Run

Keep the existing `.env` file. From the project root:

```powershell
docker compose up --build
```

Do not run `docker compose down -v` when preserving local database data.
