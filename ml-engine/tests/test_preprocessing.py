"""Tests for Stage 02 preprocessing transforms (leakage-free, reproducible)."""

import numpy as np
import pandas as pd
from preprocessing.transforms import (
    calculate_beta_values,
    filter_probes_by_detection_pval,
    impute_missing_values,
    patient_level_split,
    remove_duplicate_features,
    select_top_variance_features,
)


def test_calculate_beta_values():
    m = pd.DataFrame({"s1": [900.0], "s2": [0.0]})
    u = pd.DataFrame({"s1": [0.0], "s2": [900.0]})
    beta = calculate_beta_values(m, u, offset=100.0)
    assert np.isclose(beta.loc[0, "s1"], 0.9)
    assert np.isclose(beta.loc[0, "s2"], 0.0)


def test_filter_probes_by_detection_pval():
    beta = pd.DataFrame({"s1": [0.5, 0.2], "s2": [0.6, 0.3]}, index=["cg1", "cg2"])
    pval = pd.DataFrame({"s1": [0.01, 0.50], "s2": [0.02, 0.80]}, index=["cg1", "cg2"])
    filtered = filter_probes_by_detection_pval(beta, pval, pval_thresh=0.05, max_fail_frac=0.2)
    assert list(filtered.index) == ["cg1"]


def test_no_train_test_leakage_in_imputation_and_selection():
    train = pd.DataFrame({"f1": [1.0, 2.0, np.nan], "f2": [10.0, 10.0, 10.0]})
    test = pd.DataFrame({"f1": [np.nan, 100.0], "f2": [50.0, 60.0]})

    tr_imp, te_imp = impute_missing_values(train, test, strategy="median")
    assert tr_imp["f1"].iloc[2] == 1.5
    assert te_imp["f1"].iloc[0] == 1.5  # fitted on train, not test (100.0)

    tr_sel, te_sel = select_top_variance_features(tr_imp, te_imp, k=1)
    assert list(tr_sel.columns) == ["f1"]
    assert list(te_sel.columns) == ["f1"]


def test_patient_level_split_no_leakage_and_reproducible():
    X = pd.DataFrame({"f1": range(8)})
    y = pd.Series([0, 0, 1, 1, 0, 0, 1, 1])
    pids = pd.Series(["p1", "p1", "p2", "p2", "p3", "p3", "p4", "p4"])

    X_tr1, X_te1, _, _ = patient_level_split(X, y, patient_ids=pids, test_size=0.25, seed=42)
    X_tr2, X_te2, _, _ = patient_level_split(X, y, patient_ids=pids, test_size=0.25, seed=42)
    assert X_tr1.index.tolist() == X_tr2.index.tolist()
    assert set(pids.iloc[X_tr1.index]).isdisjoint(set(pids.iloc[X_te1.index]))


def test_remove_duplicate_features():
    df = pd.DataFrame([[1, 2, 3]], columns=["a", "a", "b"])
    out = remove_duplicate_features(df)
    assert list(out.columns) == ["a", "b"]
