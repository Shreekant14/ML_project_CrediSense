# CrediSense architecture — Phase 1

- `frontend/`: React + TypeScript single-page application.
- `backend/`: FastAPI application and versioned REST API.
- `db`: PostgreSQL persistence service.
- `ml/`: isolated dataset, training, evaluation and model artifact workspace.

The frontend calls the API; the API owns business logic and persistence. Training will run as an admin-authorized workflow separate from prediction requests. The API will load a versioned, validated model artifact for inference; it will not train a model per request.

## Trust boundaries

Secrets live in `.env` and are not committed. The browser never connects directly to PostgreSQL. Admin-only authorization will protect dataset and model lifecycle endpoints. Prediction output is advisory and must not independently approve or reject an applicant.
