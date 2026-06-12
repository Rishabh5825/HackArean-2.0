"""
MIMIC-IV Clinical Database Demo 2.2 — Exploratory Data Analysis
===============================================================
Outputs everything to: C:\MCA\Project\MIMIC-IV\scratch_eda_output.txt
"""

import os, sys, glob, textwrap
import pandas as pd
import numpy as np

BASE = r"C:\MCA\Project\MIMIC-IV\mimic-iv-clinical-database-demo-2.2"
OUT  = r"C:\MCA\Project\MIMIC-IV\scratch_eda_output.txt"

# Redirect stdout to file AND console
import io
class Tee:
    def __init__(self, *files):
        self.files = files
    def write(self, obj):
        for f in self.files:
            try:
                f.write(obj)
                f.flush()
            except UnicodeEncodeError:
                f.write(obj.encode('ascii', 'replace').decode('ascii'))
                f.flush()
    def flush(self):
        for f in self.files:
            f.flush()

fout = open(OUT, "w", encoding="utf-8")
# Wrap console stdout to handle encoding errors
console_out = io.TextIOWrapper(sys.__stdout__.buffer, encoding='utf-8', errors='replace')
sys.stdout = Tee(console_out, fout)

sep = "=" * 80
subsep = "-" * 70

# ──────────────────────────────────────────────────────────────
# 1. Schema exploration — every .csv.gz in hosp/ and icu/
# ──────────────────────────────────────────────────────────────
print(sep)
print("SECTION 1: SCHEMA EXPLORATION — ALL .csv.gz FILES")
print(sep)

all_subject_ids = set()
all_hadm_ids = set()
dataframes = {}          # cache for reuse later

for folder in ["hosp", "icu"]:
    folder_path = os.path.join(BASE, folder)
    files = sorted(glob.glob(os.path.join(folder_path, "*.csv.gz")))
    for fpath in files:
        fname = os.path.basename(fpath)
        key = f"{folder}/{fname}"
        print(f"\n{subsep}")
        print(f"FILE: {key}")
        print(f"{subsep}")
        try:
            df = pd.read_csv(fpath, compression="gzip", low_memory=False)
            dataframes[key] = df
            print(f"Shape : {df.shape[0]} rows × {df.shape[1]} columns")
            print(f"Columns: {list(df.columns)}")
            print(f"\nDtypes:\n{df.dtypes.to_string()}")
            print(f"\nFirst 3 rows:")
            print(df.head(3).to_string())
            print(f"\nMissing values per column:")
            miss = df.isnull().sum()
            print(miss[miss > 0].to_string() if miss.sum() > 0 else "  (none)")
            # collect ids
            if "subject_id" in df.columns:
                all_subject_ids.update(df["subject_id"].dropna().unique())
            if "hadm_id" in df.columns:
                all_hadm_ids.update(df["hadm_id"].dropna().astype(int).unique())
        except Exception as e:
            print(f"  ERROR reading file: {e}")

# ──────────────────────────────────────────────────────────────
# 2. Key statistics
# ──────────────────────────────────────────────────────────────
print(f"\n\n{sep}")
print("SECTION 2: KEY STATISTICS")
print(sep)
print(f"Unique subject_ids across entire dataset : {len(all_subject_ids)}")
print(f"Unique hadm_ids across entire dataset    : {len(all_hadm_ids)}")

print(f"\n--- demo_subject_id.csv ---")
demo_path = os.path.join(BASE, "demo_subject_id.csv")
if os.path.exists(demo_path):
    demo = pd.read_csv(demo_path)
    print(f"Shape: {demo.shape}")
    print(demo.to_string())
else:
    print("  File not found.")

# ──────────────────────────────────────────────────────────────
# 3. Chemotherapy patient identification
# ──────────────────────────────────────────────────────────────
print(f"\n\n{sep}")
print("SECTION 3: CHEMOTHERAPY PATIENT IDENTIFICATION")
print(sep)

# 3a. d_icd_diagnoses — long_title contains 'chemo'
print("\n--- 3a. d_icd_diagnoses.csv.gz  (long_title contains 'chemo') ---")
diag_dict = dataframes.get("hosp/d_icd_diagnoses.csv.gz")
if diag_dict is not None:
    mask = diag_dict["long_title"].str.contains("chemo", case=False, na=False)
    chemo_diag_codes = diag_dict[mask]
    print(f"Rows matching: {len(chemo_diag_codes)}")
    if len(chemo_diag_codes) > 0:
        print(chemo_diag_codes.to_string())
else:
    print("  File not loaded.")

# 3b. d_icd_procedures — long_title contains 'chemo'
print("\n--- 3b. d_icd_procedures.csv.gz  (long_title contains 'chemo') ---")
proc_dict = dataframes.get("hosp/d_icd_procedures.csv.gz")
if proc_dict is not None:
    mask = proc_dict["long_title"].str.contains("chemo", case=False, na=False)
    chemo_proc_codes = proc_dict[mask]
    print(f"Rows matching: {len(chemo_proc_codes)}")
    if len(chemo_proc_codes) > 0:
        print(chemo_proc_codes.to_string())
else:
    print("  File not loaded.")

# 3c. prescriptions — common chemo drugs
print("\n--- 3c. prescriptions.csv.gz  (common chemo drug names) ---")
rx = dataframes.get("hosp/prescriptions.csv.gz")
chemo_drugs = [
    "Methotrexate", "Carboplatin", "Etoposide", "Tamoxifen",
    "Cisplatin", "Doxorubicin", "Paclitaxel", "Fluorouracil",
    "Cyclophosphamide", "Vincristine", "Irinotecan", "Gemcitabine",
    "Oxaliplatin",
]
if rx is not None:
    drug_col = "drug" if "drug" in rx.columns else None
    if drug_col is None:
        # try to find a plausible column
        for c in rx.columns:
            if "drug" in c.lower():
                drug_col = c
                break
    if drug_col:
        pattern = "|".join(chemo_drugs)
        mask = rx[drug_col].str.contains(pattern, case=False, na=False)
        chemo_rx = rx[mask]
        print(f"Rows matching (column '{drug_col}'): {len(chemo_rx)}")
        if len(chemo_rx) > 0:
            print(f"Unique patients (subject_id): {chemo_rx['subject_id'].nunique()}")
            print(f"Drug value counts:\n{chemo_rx[drug_col].value_counts().to_string()}")
            print(f"\nSample rows:")
            print(chemo_rx.head(10).to_string())
    else:
        print("  Could not find a drug-name column.")
else:
    print("  File not loaded.")

# 3d. diagnoses_icd — chemo-related ICD codes
print("\n--- 3d. diagnoses_icd.csv.gz  (chemo-related ICD codes) ---")
dx = dataframes.get("hosp/diagnoses_icd.csv.gz")
# Typical chemo ICD-10 codes: Z5111, Z5112; ICD-9: V5811, V5812, V581, 9925
chemo_icd_codes_diag = ["Z5111", "Z5112", "Z511", "V5811", "V5812", "V581"]
if dx is not None:
    mask = dx["icd_code"].isin(chemo_icd_codes_diag)
    chemo_dx = dx[mask]
    print(f"Rows matching ICD codes {chemo_icd_codes_diag}: {len(chemo_dx)}")
    if len(chemo_dx) > 0:
        print(f"Unique patients: {chemo_dx['subject_id'].nunique()}")
        print(chemo_dx.to_string())
    # Also search via the long_title matches from 3a
    if chemo_diag_codes is not None and len(chemo_diag_codes) > 0:
        all_chemo_diag_icd = chemo_diag_codes["icd_code"].tolist()
        mask2 = dx["icd_code"].isin(all_chemo_diag_icd)
        chemo_dx2 = dx[mask2]
        print(f"\nRows matching ANY chemo-related diagnosis ICD code from dictionary: {len(chemo_dx2)}")
        if len(chemo_dx2) > 0:
            print(f"Unique patients: {chemo_dx2['subject_id'].nunique()}")
            print(chemo_dx2.to_string())
else:
    print("  File not loaded.")

# 3e. procedures_icd — chemo procedure codes
print("\n--- 3e. procedures_icd.csv.gz  (chemo procedure codes) ---")
px = dataframes.get("hosp/procedures_icd.csv.gz")
chemo_proc_icd = ["9925"]  # ICD-9 chemo injection
if px is not None:
    mask = px["icd_code"].isin(chemo_proc_icd)
    chemo_px = px[mask]
    print(f"Rows matching ICD proc codes {chemo_proc_icd}: {len(chemo_px)}")
    if len(chemo_px) > 0:
        print(f"Unique patients: {chemo_px['subject_id'].nunique()}")
        print(chemo_px.to_string())
    # Also use codes from 3b
    if chemo_proc_codes is not None and len(chemo_proc_codes) > 0:
        all_chemo_proc_icd = chemo_proc_codes["icd_code"].tolist()
        mask2 = px["icd_code"].isin(all_chemo_proc_icd)
        chemo_px2 = px[mask2]
        print(f"\nRows matching ANY chemo-related procedure ICD code from dictionary: {len(chemo_px2)}")
        if len(chemo_px2) > 0:
            print(f"Unique patients: {chemo_px2['subject_id'].nunique()}")
            print(chemo_px2.to_string())
else:
    print("  File not loaded.")

# ──────────────────────────────────────────────────────────────
# 4. 30-day readmission analysis
# ──────────────────────────────────────────────────────────────
print(f"\n\n{sep}")
print("SECTION 4: 30-DAY READMISSION ANALYSIS")
print(sep)

adm = dataframes.get("hosp/admissions.csv.gz")
if adm is not None:
    adm = adm.copy()
    adm["admittime"]  = pd.to_datetime(adm["admittime"])
    adm["dischtime"]  = pd.to_datetime(adm["dischtime"])
    adm = adm.sort_values(["subject_id", "admittime"])

    total_admissions = len(adm)
    total_patients   = adm["subject_id"].nunique()

    # For each patient compute gap between consecutive admissions
    adm["prev_dischtime"] = adm.groupby("subject_id")["dischtime"].shift(1)
    adm["days_since_prev_discharge"] = (adm["admittime"] - adm["prev_dischtime"]).dt.total_seconds() / 86400
    adm["readmit_30d"] = adm["days_since_prev_discharge"].le(30)

    readmit_rows = adm[adm["readmit_30d"] == True]
    patients_with_readmit = readmit_rows["subject_id"].nunique()

    print(f"Total admissions           : {total_admissions}")
    print(f"Total unique patients      : {total_patients}")
    print(f"Admissions flagged ≤30-day : {len(readmit_rows)}")
    print(f"Patients with ≥1 30-day readmission: {patients_with_readmit}")
    print(f"\nReadmission gap statistics (days):")
    print(adm["days_since_prev_discharge"].dropna().describe().to_string())
    print(f"\nSample readmission rows:")
    cols = ["subject_id", "hadm_id", "admittime", "dischtime",
            "prev_dischtime", "days_since_prev_discharge", "readmit_30d"]
    print(readmit_rows[cols].head(15).to_string())
else:
    print("  admissions.csv.gz not loaded.")

# ──────────────────────────────────────────────────────────────
# 5. Cancer patient identification
# ──────────────────────────────────────────────────────────────
print(f"\n\n{sep}")
print("SECTION 5: CANCER / NEOPLASM / MALIGNANT PATIENT IDENTIFICATION")
print(sep)

if dx is not None and diag_dict is not None:
    # Merge diagnoses with dictionary
    dx_merged = dx.merge(diag_dict, on=["icd_code", "icd_version"], how="left")

    cancer_keywords = ["cancer", "neoplasm", "malignant", "carcinoma", "lymphoma",
                       "leukemia", "leukaemia", "melanoma", "sarcoma", "myeloma",
                       "tumor", "tumour", "metastasis", "metastatic"]
    pattern = "|".join(cancer_keywords)
    mask = dx_merged["long_title"].str.contains(pattern, case=False, na=False)
    cancer_dx = dx_merged[mask]

    print(f"Rows with cancer-related diagnoses: {len(cancer_dx)}")
    print(f"Unique patients with cancer diagnoses: {cancer_dx['subject_id'].nunique()}")
    print(f"Unique ICD codes matched: {cancer_dx['icd_code'].nunique()}")
    print(f"\nTop 20 cancer ICD codes:")
    top20 = cancer_dx.groupby(["icd_code", "long_title"]).size().reset_index(name="count")
    top20 = top20.sort_values("count", ascending=False).head(20)
    print(top20.to_string(index=False))

    print(f"\nCancer patients (subject_ids): {sorted(cancer_dx['subject_id'].unique())}")
else:
    print("  Required files not loaded.")

# ──────────────────────────────────────────────────────────────
# Done
# ──────────────────────────────────────────────────────────────
print(f"\n\n{sep}")
print("EXPLORATION COMPLETE")
print(f"Output saved to: {OUT}")
print(sep)

fout.close()
