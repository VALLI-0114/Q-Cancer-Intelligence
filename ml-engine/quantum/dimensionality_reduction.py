"""Fold-safe dimensionality reduction for quantum feature encoding."""

from typing import Any, Dict, Tuple
import numpy as np
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import MinMaxScaler, StandardScaler


def reduce_fold_features(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    n_components: int,
    method: str = "pca",
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, Any]]:
    """Fit imputer, scaler, and dimensionality reduction ONLY on X_train, then scale to [0, pi]."""
    imp = SimpleImputer(strategy="median").fit(X_train)
    X_tr = imp.transform(X_train)
    X_va = imp.transform(X_val)

    scaler = StandardScaler().fit(X_tr)
    X_tr = scaler.transform(X_tr)
    X_va = scaler.transform(X_va)

    if method == "pca":
        if n_components > min(X_tr.shape[0], X_tr.shape[1]):
            raise ValueError(f"PCA n_components={n_components} exceeds train shape {X_tr.shape}")
        reducer = PCA(n_components=n_components, random_state=seed).fit(X_tr)
        X_tr_red = reducer.transform(X_tr)
        X_va_red = reducer.transform(X_va)
        info = {"method": "pca", "explained_variance_ratio_sum": round(float(np.sum(reducer.explained_variance_ratio_)), 4)}
    elif method == "selectkbest":
        k = min(n_components, X_tr.shape[1])
        reducer = SelectKBest(score_func=f_classif, k=k).fit(X_tr, y_train)
        X_tr_red = reducer.transform(X_tr)
        X_va_red = reducer.transform(X_va)
        info = {"method": "selectkbest", "selected_indices": reducer.get_support(indices=True).tolist()}
    else:
        raise ValueError(f"Unsupported reduction method: {method}")

    # Scale reduced features to [0, pi] for angle encoding (fitted on train only)
    angle_scaler = MinMaxScaler(feature_range=(0.0, float(np.pi))).fit(X_tr_red)
    return angle_scaler.transform(X_tr_red), np.clip(angle_scaler.transform(X_va_red), 0.0, float(np.pi)), info
