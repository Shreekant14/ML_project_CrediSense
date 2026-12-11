# Phase 4 — Risk prediction engine

## What it does

- Uses the single fixed Random Forest model trained in Phase 3.
- Accepts the ten Give Me Some Credit feature columns used during training.
- Validates numeric ranges and rejects unexpected input fields.
- Returns the model's positive-class probability and its default class prediction.
- Persists each prediction, model version, requesting user and feature input in PostgreSQL.
- Provides a prediction history for the signed-in administrator or loan officer.

## API

- `POST /api/v1/predictions` — create and save a prediction (admin or loan officer).
- `GET /api/v1/predictions` — list the current user's latest predictions (admin or loan officer).
- `GET /api/v1/predictions/{prediction_id}` — view a prediction; administrators can view any record, loan officers only their own.

The API requires a trained, active Random Forest artifact. If no model is available, it returns HTTP 409 and instructs an administrator to train the model.

## Feature alignment

The input fields match the Give Me Some Credit training features exactly:

1. `RevolvingUtilizationOfUnsecuredLines`
2. `age`
3. `NumberOfTime30-59DaysPastDueNotWorse`
4. `DebtRatio`
5. `MonthlyIncome`
6. `NumberOfOpenCreditLinesAndLoans`
7. `NumberOfTimes90DaysLate`
8. `NumberRealEstateLoansOrLines`
9. `NumberOfTime60-89DaysPastDueNotWorse`
10. `NumberOfDependents`

The CSV training pipeline now checks for these columns and trains only on these features (excluding `Id` and target). This avoids silently passing a mismatched set of loan-application fields into the model.

## Interpretation and limits

The target `SeriousDlqin2yrs` represents serious delinquency within the source dataset's two-year observation period. The output is not a direct loan default probability, creditworthiness assessment, loan approval, or lending recommendation. A class of 1 is the model's positive prediction at its default threshold; probability calibration and threshold suitability have not been established for real-world use.
