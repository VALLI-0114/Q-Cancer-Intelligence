"""Targeted search for independent cancer-vs-healthy plasma cfDNA methylation GEO cohorts."""

import requests
from data_acquisition.metadata_extractor import classify_sample_type, extract_disease_label
from research.stage06_1_6.pipeline import _fetch_geo_gsm_quick

url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
params = {
    "db": "gds",
    "term": 'plasma[All Fields] AND ("cfDNA"[All Fields] OR "cell-free DNA"[All Fields]) AND methylation[All Fields] AND cancer[All Fields] AND (healthy[All Fields] OR control[All Fields]) AND gse[Entry Type] AND "Homo sapiens"[Organism]',
    "retmax": 10,
    "retmode": "json",
}
r = requests.get(url, params=params, timeout=20).json()
uids = r.get("esearchresult", {}).get("idlist", [])
gses = [f"GSE{int(u) - 200000000}" for u in uids if str(u).startswith("200")]
print("Discovered GSEs:", gses)
for acc in gses[:5]:
    if acc == "GSE214344":
        continue
    try:
        gsms = _fetch_geo_gsm_quick(acc)
        mats, lbls = {}, {}
        for g in gsms:
            ch = " | ".join(g.get("characteristics", []))
            m = classify_sample_type(g.get("source_name", ""), ch, g.get("title", ""))
            _, l, _ = extract_disease_label(ch, g.get("source_name", ""), g.get("title", ""))
            mats[m] = mats.get(m, 0) + 1
            lbls[l] = lbls.get(l, 0) + 1
        print(f"{acc}: total={len(gsms)}, materials={mats}, labels={lbls}")
    except Exception as e:
        print(f"{acc}: error={e}")
