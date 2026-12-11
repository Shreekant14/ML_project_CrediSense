from __future__ import annotations
import uuid
from datetime import datetime, timezone
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, brier_score_loss, confusion_matrix)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV

TARGET = "SeriousDlqin2yrs"
ARTIFACT_DIR = Path("/ml/artifacts")
MAX_ROWS = 200_000
ALGORITHM = "Soft Voting Ensemble (RF + LR + Linear SVM)"
# input of the model
FEATURES = [
    "RevolvingUtilizationOfUnsecuredLines", "age", "NumberOfTime30-59DaysPastDueNotWorse",
    "DebtRatio", "MonthlyIncome", "NumberOfOpenCreditLinesAndLoans", "NumberOfTimes90DaysLate",
    "NumberRealEstateLoansOrLines", "NumberOfTime60-89DaysPastDueNotWorse", "NumberOfDependents",
]
# check that the uploaded CSV 
def inspect_csv(path: str) -> dict:
    df = pd.read_csv(path, nrows=MAX_ROWS + 1)
    if len(df) > MAX_ROWS:
        raise ValueError(f"Dataset exceeds the {MAX_ROWS:,} row safety limit.")
    if TARGET not in df.columns:
        raise ValueError(f"Required target column '{TARGET}' was not found. Upload the Give Me Some Credit training CSV (cs-training.csv).")
    missing_features = [name for name in FEATURES if name not in df.columns]
    if missing_features:
        raise ValueError("Dataset is missing required Give Me Some Credit columns: " + ", ".join(missing_features))
    if df[TARGET].isna().any():
        raise ValueError(f"Target column '{TARGET}' contains missing values.")
    values = set(pd.to_numeric(df[TARGET], errors="coerce").dropna().unique().tolist())
    if not values.issubset({0, 1}) or len(values) != 2:
        raise ValueError(f"Target '{TARGET}' must contain both binary labels 0 and 1 only.")
    return {"rows": int(len(df)), "columns": int(len(df.columns)), "target": TARGET,
            "class_counts": {str(k): int(v) for k,v in df[TARGET].value_counts().sort_index().items()},
            "column_names": [str(c) for c in df.columns]}

# preprocess the input csv 
def _preprocessor():
    return ColumnTransformer([("numeric", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]), FEATURES)], remainder="drop")

# define the three estimators to be used in the ensemble
def _estimators():
    # RF does not require scaling, but sharing the same preprocessing keeps the
    # persisted ensemble's input contract simple and consistent.
    return [
        ("random_forest", RandomForestClassifier(n_estimators=120, max_depth=12,
            min_samples_leaf=10, class_weight="balanced_subsample", n_jobs=-1, random_state=42)),
        ("logistic_regression", LogisticRegression(max_iter=1500, class_weight="balanced", solver="lbfgs")),
        ("linear_svm", CalibratedClassifierCV(LinearSVC(class_weight="balanced", dual="auto", max_iter=5000, random_state=42), method="sigmoid", cv=3)),
    ]

def _metric_pack(y_true, predicted, probabilities):
    return {
        "accuracy": float(accuracy_score(y_true, predicted)),
        "precision": float(precision_score(y_true, predicted, zero_division=0)),
        "recall": float(recall_score(y_true, predicted, zero_division=0)),
        "f1": float(f1_score(y_true, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, probabilities)),
        "pr_auc": float(average_precision_score(y_true, probabilities)),
        "brier_score": float(brier_score_loss(y_true, probabilities)),
        "confusion_matrix": confusion_matrix(y_true, predicted, labels=[0,1]).tolist(),
    }

def train_model(path: str) -> dict:
    """Train and evaluate RF, Logistic Regression, Linear SVM and their soft-voting ensemble."""
    df = pd.read_csv(path)
    if len(df) > MAX_ROWS:
        raise ValueError(f"Dataset exceeds the {MAX_ROWS:,} row safety limit.")
    if TARGET not in df.columns:
        raise ValueError(f"Missing target column: {TARGET}")
    missing_features = [name for name in FEATURES if name not in df.columns]
    if missing_features:
        raise ValueError("Dataset is missing required Give Me Some Credit columns: " + ", ".join(missing_features))
    X = df[FEATURES].apply(pd.to_numeric, errors="coerce").copy()
    y = pd.to_numeric(df[TARGET], errors="raise").astype(int)
    if y.nunique() != 2 or not set(y.unique()).issubset({0,1}):
        raise ValueError("Target must contain both classes 0 and 1.")
    if len(df) < 100:
        raise ValueError("At least 100 labelled rows are required for a meaningful train/test split.")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)
    # Fit preprocessing only on training data to prevent leakage.
    base_models = _estimators()
    individual_metrics = {}
    for name, estimator in base_models:
        individual = Pipeline([("preprocess", _preprocessor()), ("classifier", estimator)])
        individual.fit(X_train, y_train)
        p = individual.predict_proba(X_test)[:, 1]
        individual_metrics[name] = _metric_pack(y_test, (p >= 0.5).astype(int), p)
    # combine the three models into a soft-voting ensemble with equal weights
    ensemble = Pipeline([("preprocess", _preprocessor()),
        ("classifier", VotingClassifier(estimators=_estimators(), voting="soft", weights=[1,1,1], n_jobs=-1))])
    ensemble.fit(X_train, y_train)
    #final evaluation on the test set
    predicted = ensemble.predict(X_test)
    probabilities = ensemble.predict_proba(X_test)[:, 1]

    metrics = _metric_pack(y_test, predicted, probabilities)
    metrics.update({"individual_models": individual_metrics,
        "ensemble_method": "Soft voting with equal weights (1:1:1)",
        "algorithms": ["Random Forest", "Logistic Regression", "Linear SVM"] ,
        "training_rows": int(len(y_train)), "test_rows": int(len(y_test))})
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    artifact_path = ARTIFACT_DIR / f"three_algorithm_ensemble_{uuid.uuid4().hex}.joblib"
    joblib.dump(ensemble, artifact_path)
    version = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return {"algorithm": ALGORITHM, "version": version, "metrics": metrics,
        "artifact_path": str(artifact_path), "target": TARGET,
        "target_meaning": "Serious delinquency within the dataset's defined two-year observation period; not direct loan default or loan approval.",
        "split": {"train_fraction": 0.8, "test_fraction": 0.2, "random_state": 42, "stratified": True},
        "dataset_rows": int(len(df)), "feature_count": int(X.shape[1]), "positive_rate": float(y.mean())}
