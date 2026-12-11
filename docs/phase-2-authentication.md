# Phase 2 — Database and authentication

## Implemented

- SQLAlchemy models for users, applicant profiles, loan applications and audit logs.
- PostgreSQL schema creation on API startup (initial development bootstrap; Alembic migrations are planned before production).
- Argon2 password hashing and signed JWT access tokens.
- Public applicant registration; staff accounts and role changes are administrator-managed.
- Roles: `admin`, `loan_officer`, `applicant`.
- Role-protected user administration, applicant records, application status updates, audit-log access and model administration endpoints.
- Admin-only model train/compare/activate endpoints. Training itself is intentionally a Phase 3 implementation.
- React sign-in and applicant registration screens.

## First-run administrator

Add these values to the root `.env` file before starting the stack:

```env
BOOTSTRAP_ADMIN_NAME=CrediSense Administrator
BOOTSTRAP_ADMIN_EMAIL=admin@credisense.local
BOOTSTRAP_ADMIN_PASSWORD=Choose_A_Long_Unique_Password_123!
```

Use a unique password. On API startup, the configured administrator is created only if the email does not already exist. Changing the bootstrap password later does not reset an existing account password.

Sign in at `http://localhost:5173` using the bootstrap email and password. Applicants can self-register from the sign-in screen. Create loan-officer accounts from the administrator-only `POST /api/v1/users` endpoint in Swagger.

## Main endpoints

- `POST /api/v1/auth/register` — create applicant account
- `POST /api/v1/auth/login` — issue JWT access token
- `GET /api/v1/auth/me` — current user
- `POST /api/v1/auth/logout` — audit logout; client discards token
- `GET|POST /api/v1/users` — admin-only user management
- `PATCH /api/v1/users/{id}/status` — admin-only enable/disable
- `GET|POST /api/v1/applicants` — staff applicant management
- `GET|PATCH /api/v1/applicants/{id}` — staff applicant record
- `POST /api/v1/applicants/{id}/archive` — archive applicant
- `GET|POST /api/v1/applications` — authenticated application records
- `PATCH /api/v1/applications/{id}/status` — staff status update
- `POST /api/v1/applications/{id}/archive` — staff archive
- `GET /api/v1/admin/audit-logs` — admin-only audit history
- `POST /api/v1/models/train|compare`, `PATCH /api/v1/models/{id}/activate` — admin-only placeholders for Phase 3

## Current limitations

This is a local-development implementation. JWT logout is client-side token deletion; server-side token revocation and refresh-token rotation are not yet implemented. Tokens are stored in browser local storage. Database schema is created with `create_all`; use Alembic migrations before evolving a deployed database. Do not use real applicant personal/financial data until the security hardening phase is complete. This system is decision support, not an automated credit approval/decline system.
