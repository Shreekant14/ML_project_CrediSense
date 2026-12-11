# CrediSense ML workspace

Upload the official Give Me Some Credit **training** CSV through the Admin-only `/api/v1/ml/datasets/upload` endpoint. The required target column is `SeriousDlqin2yrs` (0/1). Do not upload the competition test file because it has no labels.

The pipeline drops the `Id` identifier, uses a stratified 80/20 train/test split with random_state=42, fits imputation and scaling/encoding inside sklearn Pipelines, and compares Logistic Regression, Decision Tree (Gini and Entropy), Random Forest, SVM, KNN and MLP. It reports accuracy, precision, recall, F1, ROC-AUC, PR-AUC, Brier score and confusion matrix. SVM is capped at a stratified 15,000-row training subset to keep local training practical.

Artifacts are stored under `ml/artifacts/` (mounted as `/ml/artifacts` in the API container). This is a local development pipeline, not a production lending model. The dataset target measures financial distress during the dataset's observation period; it is not a direct loan default label. Model outputs are experimental and must not drive lending decisions.
