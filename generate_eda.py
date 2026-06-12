import nbformat as nbf

nb = nbf.v4.new_notebook()

nb.cells = [
    nbf.v4.new_markdown_cell("""# Exploratory Data Analysis (EDA) - MIMIC-IV Demo
This notebook explores the MIMIC-IV Clinical Database Demo dataset to understand the hospital and ICU data, identify chemotherapy patients, and verify 30-day readmissions.

## 1. Setup and Imports
"""),
    nbf.v4.new_code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set visualization style
plt.style.use('ggplot')
sns.set_palette('muted')

# Path to the data
DATA_DIR = '../mimic-iv-clinical-database-demo-2.2'
HOSP_DIR = os.path.join(DATA_DIR, 'hosp')
ICU_DIR = os.path.join(DATA_DIR, 'icu')
"""),
    
    nbf.v4.new_markdown_cell("""## 2. Dataset Structure Overview
Let's explore the patients and admissions tables first."""),
    nbf.v4.new_code_cell("""# Load core hospital tables
patients = pd.read_csv(os.path.join(HOSP_DIR, 'patients.csv.gz'))
admissions = pd.read_csv(os.path.join(HOSP_DIR, 'admissions.csv.gz'))

print(f"Total Unique Patients: {patients['subject_id'].nunique()}")
print(f"Total Hospital Admissions: {admissions['hadm_id'].nunique()}")

# Merge admissions with patient demographics
df = pd.merge(admissions, patients, on='subject_id')
df.head()
"""),
    
    nbf.v4.new_markdown_cell("""## 3. Demographics and Admission Stats"""),
    nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Gender distribution
sns.countplot(data=patients, x='gender', ax=axes[0])
axes[0].set_title('Gender Distribution')

# Admission types
sns.countplot(data=admissions, y='admission_type', ax=axes[1], order=admissions['admission_type'].value_counts().index)
axes[1].set_title('Admission Types')

plt.tight_layout()
plt.show()
"""),
    
    nbf.v4.new_markdown_cell("""## 4. Identifying Chemotherapy Patients
We will search for chemotherapy exposure via diagnoses (ICD codes)."""),
    nbf.v4.new_code_cell("""# Load Diagnoses and Dictionary
diagnoses = pd.read_csv(os.path.join(HOSP_DIR, 'diagnoses_icd.csv.gz'))
d_icd_diag = pd.read_csv(os.path.join(HOSP_DIR, 'd_icd_diagnoses.csv.gz'))

# Merge to get diagnosis titles
diag_full = pd.merge(diagnoses, d_icd_diag, on=['icd_code', 'icd_version'])

# Find Chemo-related diagnoses
chemo_mask = diag_full['long_title'].str.contains('chemo', case=False, na=False)
chemo_diagnoses = diag_full[chemo_mask]

print(f"Number of admissions with chemo diagnoses: {chemo_diagnoses['hadm_id'].nunique()}")
chemo_diagnoses['long_title'].value_counts().head()
"""),
    
    nbf.v4.new_markdown_cell("""## 5. 30-Day Readmission Calculation
We need to flag if a patient was readmitted within 30 days of their previous discharge."""),
    nbf.v4.new_code_cell("""# Sort by patient and admission time
adm_sorted = admissions.sort_values(['subject_id', 'admittime'])

# Convert dates to datetime
adm_sorted['admittime'] = pd.to_datetime(adm_sorted['admittime'])
adm_sorted['dischtime'] = pd.to_datetime(adm_sorted['dischtime'])

# Calculate time to next admission
adm_sorted['next_admittime'] = adm_sorted.groupby('subject_id')['admittime'].shift(-1)
adm_sorted['days_to_next_adm'] = (adm_sorted['next_admittime'] - adm_sorted['dischtime']).dt.days

# Flag 30-day readmissions
adm_sorted['readmit_30day'] = ((adm_sorted['days_to_next_adm'] >= 0) & (adm_sorted['days_to_next_adm'] <= 30)).astype(int)

# Count readmissions
readmission_counts = adm_sorted['readmit_30day'].value_counts()
print(readmission_counts)

# Plot Readmissions
plt.figure(figsize=(6, 4))
sns.countplot(data=adm_sorted, x='readmit_30day')
plt.title('30-Day Readmission Distribution')
plt.xticks([0, 1], ['No Readmission', 'Readmitted (<=30 days)'])
plt.show()
""")
]

with open(r'C:\MCA\Project\MIMIC-IV\notebooks\01_eda.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print("Notebook generated successfully at C:\\MCA\\Project\\MIMIC-IV\\notebooks\\01_eda.ipynb")
