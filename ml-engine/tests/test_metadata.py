"""Tests for metadata_extractor."""

from data_acquisition.metadata_extractor import classify_sample_type, extract_disease_label


def test_classify_sample_type():
    assert classify_sample_type("plasma cfDNA", "tissue: plasma", "Sample 1") == "Plasma-derived cfDNA"
    assert classify_sample_type("peripheral blood leukocytes", "cell type: leukocyte", "S2") == "Peripheral blood leukocyte DNA"
    assert classify_sample_type("primary breast tumor", "tissue: tumor", "S3") == "Tumour tissue"
    assert classify_sample_type("unknown source", "", "S4") == "Unknown"


def test_extract_disease_label_no_fabrication():
    # Never infer healthy just because cancer is absent
    assert extract_disease_label("age: 55", "plasma", "Sample 1") == ("Unknown", "Unverified", "UNVERIFIED")
    assert extract_disease_label("disease: breast cancer", "plasma", "S2") == ("Cancer", "Cancer", "VERIFIED_FROM_GEO_METADATA")
    assert extract_disease_label("disease: healthy control", "plasma", "S3") == ("Healthy control", "Healthy control", "VERIFIED_FROM_GEO_METADATA")
