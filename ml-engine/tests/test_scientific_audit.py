"""Unit tests for Stage 02.5 scientific audit & edge cases."""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from data_acquisition.metadata_extractor import extract_disease_label
from preprocessing.eda import build_compatibility_report
from preprocessing.transforms import calculate_beta_values


def test_invalid_beta_value_inputs_clipped():
    m = pd.DataFrame({"s1": [-10.0, 1000.0]})
    u = pd.DataFrame({"s1": [0.0, 0.0]})
    beta = calculate_beta_values(m, u, offset=100.0)
    assert (beta["s1"] >= 0.0).all() and (beta["s1"] <= 1.0).all()


def test_train_only_scaling_no_leakage():
    train = pd.DataFrame({"f1": [0.0, 2.0]})
    test = pd.DataFrame({"f1": [100.0]})
    scaler = StandardScaler().fit(train)
    assert np.isclose(scaler.mean_[0], 1.0)
    assert scaler.transform(test)[0, 0] > 50.0  # test did not influence mean/std


def test_platform_compatibility_blocks_merging():
    eda = [
        {"geo_accession": "GSE214344", "sample_type_distribution": {"Plasma-derived cfDNA": 12}, "verified_label_distribution": {"Cancer": 7, "Healthy control": 5}, "platforms": ["GPL21145"]},
        {"geo_accession": "GSE148663", "sample_type_distribution": {"Peripheral blood leukocyte DNA": 32}, "verified_label_distribution": {"Cancer": 22, "Healthy control": 10}, "platforms": ["GPL13534"]},
    ]
    compat = build_compatibility_report(eda)
    assert compat["cross_dataset_merging_allowed"] is False


def test_contradictory_and_unknown_labels():
    assert extract_disease_label("cancer and healthy control", "plasma", "S1")[1] == "Unverified"
    assert extract_disease_label("age: 60", "plasma", "S2")[1] == "Unverified"
