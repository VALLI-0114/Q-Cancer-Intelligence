"""Leakage-free sklearn Pipelines for Stage 03 classical ML baselines."""

from typing import Dict
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def build_model_pipelines(k_features: int = 50, seed: int = 42) -> Dict[str, Pipeline]:
    """Build leakage-free sklearn Pipelines (imputation -> scaling -> feature selection -> classifier)."""
    classifiers = {
        "logistic_regression": LogisticRegression(
            C=1.0, class_weight="balanced", max_iter=1000, random_state=seed
        ),
        "linear_svm": SVC(
            kernel="linear", C=1.0, class_weight="balanced", probability=True, random_state=seed
        ),
        "rbf_svm": SVC(
            kernel="rbf", C=1.0, class_weight="balanced", probability=True, random_state=seed
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=100, class_weight="balanced", random_state=seed
        ),
    }

    pipelines: Dict[str, Pipeline] = {}
    for name, clf in classifiers.items():
        pipelines[name] = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("selector", SelectKBest(score_func=f_classif, k=k_features)),
            ("clf", clf),
        ])
    return pipelines
