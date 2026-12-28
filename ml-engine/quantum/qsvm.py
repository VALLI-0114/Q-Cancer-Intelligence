"""QSVM wrapper using precomputed quantum fidelity kernel."""

from typing import Tuple
import numpy as np
from sklearn.svm import SVC


def train_and_predict_qsvm(
    K_train: np.ndarray,
    y_train: np.ndarray,
    K_val: np.ndarray,
    C: float = 1.0,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, SVC]:
    """Fit SVC(kernel='precomputed') on K_train and predict on K_val."""
    clf = SVC(kernel="precomputed", C=C, class_weight="balanced", probability=True, random_state=seed)
    clf.fit(K_train, y_train)
    y_pred = clf.predict(K_val)
    y_prob = clf.predict_proba(K_val)[:, 1]
    decision = clf.decision_function(K_val)
    return y_pred, y_prob, decision, clf
