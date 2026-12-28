"""Reproducible, leakage-free preprocessing transformations for methylation data."""

from typing import Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, StratifiedShuffleSplit


def calculate_beta_values(
    methylated: pd.DataFrame,
    unmethylated: pd.DataFrame,
    offset: float = 100.0,
) -> pd.DataFrame:
    """Compute Illumina methylation beta values: M / (M + U + offset), clipped to [0, 1]."""
    denom = methylated + unmethylated + offset
    beta = methylated.div(denom.replace(0, np.nan))
    return beta.clip(lower=0.0, upper=1.0)


def filter_probes_by_detection_pval(
    beta_df: pd.DataFrame,
    pval_df: pd.DataFrame,
    pval_thresh: float = 0.05,
    max_fail_frac: float = 0.2,
) -> pd.DataFrame:
    """Drop probes (rows) whose detection p-value exceeds pval_thresh in > max_fail_frac of samples."""
    fail_frac = (pval_df > pval_thresh).mean(axis=1)
    keep_mask = fail_frac <= max_fail_frac
    return beta_df.loc[keep_mask].copy()


def remove_duplicate_features(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate feature columns (or index names) deterministically."""
    return df.loc[:, ~df.columns.duplicated(keep="first")].copy()


def impute_missing_values(
    train_df: pd.DataFrame,
    test_df: Optional[pd.DataFrame] = None,
    strategy: str = "median",
) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Impute missing values using statistics fitted ONLY on train_df."""
    if strategy == "median":
        fill_vals = train_df.median(axis=0)
    elif strategy == "mean":
        fill_vals = train_df.mean(axis=0)
    else:
        raise ValueError(f"Unsupported imputation strategy: {strategy}")

    fill_vals = fill_vals.fillna(0.0)
    train_out = train_df.fillna(fill_vals)
    test_out = test_df.fillna(fill_vals) if test_df is not None else None
    return train_out, test_out


def select_top_variance_features(
    train_df: pd.DataFrame,
    test_df: Optional[pd.DataFrame] = None,
    k: int = 100,
) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Select top-k highest-variance features fitted ONLY on train_df."""
    variances = train_df.var(axis=0).fillna(0.0)
    top_cols = variances.nlargest(min(k, len(variances))).index.tolist()
    train_out = train_df[top_cols].copy()
    test_out = test_df[top_cols].copy() if test_df is not None else None
    return train_out, test_out


def patient_level_split(
    X: pd.DataFrame,
    y: pd.Series,
    patient_ids: Optional[pd.Series] = None,
    test_size: float = 0.2,
    seed: int = 42,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Split data without patient leakage when patient_ids are provided."""
    if patient_ids is not None and patient_ids.nunique() >= 2 and patient_ids.nunique() < len(X):
        splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        train_idx, test_idx = next(splitter.split(X, y, groups=patient_ids))
    else:
        splitter = StratifiedShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
        train_idx, test_idx = next(splitter.split(X, y))

    return X.iloc[train_idx].copy(), X.iloc[test_idx].copy(), y.iloc[train_idx].copy(), y.iloc[test_idx].copy()
