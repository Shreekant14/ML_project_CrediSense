# Phase 3 — Simple machine learning workflow

CrediSense uses one fixed algorithm: **Random Forest**. This keeps the project easy to understand and avoids an unnecessary model-selection interface.

## Workflow
1. Admin uploads `cs-training.csv` from Give Me Some Credit.
2. The API validates the `SeriousDlqin2yrs` binary target.
3. The pipeline removes the identifier column `Id`, imputes missing values and one-hot encodes categorical columns.
4. Data is split once using a stratified 80/20 train/test split (`random_state=42`).
5. A Random Forest classifier is trained on 80%.
6. Metrics and a confusion matrix are calculated on the held-out 20%.
7. The fitted preprocessing + model pipeline is saved as one versioned artifact. A successful retraining automatically becomes the current version.

## Metrics
Accuracy, precision, recall, F1, ROC-AUC, PR-AUC, Brier score and confusion matrix are reported. The held-out test metrics are for this educational project; repeated experimentation against the same test split can overfit decisions to that test set.

## Target caveat
`SeriousDlqin2yrs` represents serious delinquency within the dataset's two-year observation period. It is not a direct loan default label and does not establish loan approval suitability.
