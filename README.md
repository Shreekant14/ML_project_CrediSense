# CrediSense

A small local college project for estimating serious delinquency using a **three-algorithm soft-voting ensemble**: Random Forest, Logistic Regression, and Linear SVM.

## What the app contains

- Overview: API/database status and a few prediction counts.
- Dataset: upload a labelled CSV, inspect its row/column count, and train the three-algorithm ensemble.
- Prediction: enter the ten Give Me Some Credit features and generate an estimate.
- History: view saved predictions.

There is no login, registration, role-selection workflow, user directory, audit screen, or model-selection interface. The backend uses an existing active administrator row as an internal local identity because older database records reference users. This is not a sign-in feature and the app is intended for a trusted local/demo environment, not public deployment.

## Run on Windows with Docker Desktop

1. Install and start Docker Desktop.
2. Copy `.env.example` to `.env` if you do not already have `.env`.
3. Keep the existing `.env` when upgrading an existing installation. Do not overwrite it.
4. In PowerShell, change directory to the folder containing `docker-compose.yml`.
5. Run:

   ```powershell
   docker compose up --build
   ```

6. Open `http://localhost:5173`.

API docs: `http://localhost:8000/docs`  
Health: `http://localhost:8000/api/v1/health`

To stop the app, run `docker compose down`. **Do not use `docker compose down -v`** unless you intentionally want to delete the PostgreSQL database volume.

## Dataset and training

Upload a CSV containing the target column `SeriousDlqin2yrs` with both 0 and 1 labels. The project uses the ten Give Me Some Credit input features and a stratified 80/20 train/test split. Training fits Random Forest, Logistic Regression, and Linear SVM, evaluates each on the same stratified 20% holdout set, and saves their equal-weight soft-voting ensemble. The training report includes individual-model metrics and ensemble metrics. The Linear SVM uses probability calibration so it can participate in soft voting. Only CSV files are accepted; the upload limit is 100 MB.

## What the prediction means

The source dataset target is `SeriousDlqin2yrs`: serious delinquency within the dataset's two-year observation period. The output is an educational dataset-target estimate. It is **not** loan approval, a lending recommendation, or a general probability of loan default. This is a student project, not a validated production credit model.

## Existing data

This simplified version keeps the existing PostgreSQL volume and database tables. Existing applicants, applications, accounts, datasets, trained model records, and prediction history are not intentionally deleted. The new interface no longer exposes the old account/application management screens. Keep the `ml` folder because it contains uploaded datasets and model artifacts.

## Project structure

- `frontend/` — React + TypeScript + Vite
- `backend/` — FastAPI + SQLAlchemy
- `ml/data/raw/` — uploaded training CSV files (mounted as `/ml/data/raw`)
- `ml/artifacts/` — trained model artifacts
- `docker-compose.yml` — local services
