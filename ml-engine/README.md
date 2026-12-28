# Q-Cancer Intelligence — Stage 01: GEO Dataset Acquisition & Validation

Automated acquisition, metadata extraction, sample-type classification, inspection, and data-quality validation for four NCBI GEO datasets: `GSE97932`, `GSE207998`, `GSE148663`, and `GSE214344`.

## Usage

Run from `q-cancer-intelligence/ml-engine`:

```powershell
# Full pipeline for all datasets
python -m data_acquisition.pipeline --all

# Single dataset
python -m data_acquisition.pipeline --accession GSE97932

# Metadata only / Inspect only / Validate only / Inventory only
python -m data_acquisition.pipeline --all --metadata-only
python -m data_acquisition.pipeline --all --inspect-only
python -m data_acquisition.pipeline --all --validate-only
python -m data_acquisition.pipeline --all --inventory-only
```

## Tests

```powershell
python -m pytest tests -v
```
