# 🏥 Predicting 30-Day Hospital Readmissions for Chemotherapy Patients

## What Is This Project About?

When a patient undergoing chemotherapy is discharged from the hospital, there's a chance they might need to come back within 30 days — this is called a **readmission**. Readmissions are bad for patients (more suffering), bad for hospitals (penalties and costs), and often **preventable** if we can identify high-risk patients before they leave.

**Our goal:** Build a machine learning model that looks at a patient's data during their hospital stay and predicts — *"Will this chemotherapy patient be readmitted within 30 days of discharge?"*

If we can predict this accurately, doctors can take extra steps for high-risk patients — schedule follow-up calls, arrange home health visits, adjust medications, or keep them longer before discharging.

---

## How Does It Work? (The Simple Version)

```
Patient gets admitted to hospital for chemotherapy
                    ↓
We collect their data during the stay:
  • Demographics (age, gender)
  • Diagnoses (what conditions they have)
  • Lab results (blood tests)
  • Medications prescribed
  • ICU stay details (if any)
  • Vital signs (heart rate, blood pressure, etc.)
                    ↓
All this data gets fed into our ML model
                    ↓
Model outputs: "HIGH RISK" or "LOW RISK" of 30-day readmission
                    ↓
Doctors can take preventive action for high-risk patients
```

---

## The Dataset We're Using

We're using **MIMIC-IV** (Medical Information Mart for Intensive Care, version IV) — a large, freely available clinical database developed by MIT and Beth Israel Deaconess Medical Center. It contains real (de-identified) patient data from a hospital in Boston.

### Quick Facts

| Detail | Value |
|--------|-------|
| **Dataset version** | MIMIC-IV Clinical Database Demo v2.2 |
| **Number of patients** | 100 (demo subset) |
| **Number of hospital admissions** | 275 |
| **Chemotherapy patients found** | ~5 |
| **Cancer patients found** | 44 |
| **Admissions with 30-day readmission** | 54 |
| **Data format** | CSV files compressed as `.csv.gz` |

### What's Inside the Dataset?

The data is organized into **two folders**:

#### 📁 `hosp/` — Hospital-wide Data (22 files)

Everything that happens during a hospital visit:

| File | What It Contains | Why We Need It |
|------|-----------------|----------------|
| `patients.csv.gz` | Age, gender, date of death | To know basic patient demographics |
| `admissions.csv.gz` | Admission & discharge dates, insurance, discharge location | To calculate readmission and get admission details |
| `diagnoses_icd.csv.gz` | All diagnosis codes for each visit | To find chemo patients and count comorbidities |
| `procedures_icd.csv.gz` | All procedures performed | To find chemo administration procedures |
| `prescriptions.csv.gz` | All medications prescribed | To find chemo drugs and count medications |
| `labevents.csv.gz` | Blood test results (107K+ results!) | To check patient health at discharge (WBC, hemoglobin, etc.) |
| `drgcodes.csv.gz` | Billing severity scores | Pre-calculated severity and mortality risk |
| `transfers.csv.gz` | Patient movements within hospital | To measure care complexity |
| `services.csv.gz` | Which department treated the patient | To know if they were under oncology |
| `emar.csv.gz` | Medication administration records | To verify medications were actually given |
| `pharmacy.csv.gz` | Pharmacy order details | Additional medication detail |
| `microbiologyevents.csv.gz` | Infection culture results | To detect infections (critical for chemo patients) |
| `omr.csv.gz` | Height, weight, BMI, blood pressure | Patient body measurements |
| `d_icd_diagnoses.csv.gz` | Dictionary: diagnosis code → name | Lookup table (not used directly in model) |
| `d_icd_procedures.csv.gz` | Dictionary: procedure code → name | Lookup table (not used directly in model) |
| `d_labitems.csv.gz` | Dictionary: lab test ID → name | Lookup table to identify lab tests |

*Files we don't use: `provider`, `d_hcpcs`, `hcpcsevents`, `poe`, `poe_detail`, `emar_detail`*

#### 📁 `icu/` — ICU-specific Data (9 files)

High-frequency data recorded in the Intensive Care Unit:

| File | What It Contains | Why We Need It |
|------|-----------------|----------------|
| `icustays.csv.gz` | ICU admission details, length of stay | To know if patient needed intensive care |
| `chartevents.csv.gz` | Vital signs — HR, BP, SpO2, temp (668K+ records!) | To assess patient stability |
| `inputevents.csv.gz` | IV fluids and medications given | To detect blood transfusions, vasopressor use |
| `outputevents.csv.gz` | Urine and drainage output | To assess kidney function |
| `d_items.csv.gz` | Dictionary: item ID → vital sign name | Lookup table for ICU items |

*Files we don't use: `caregiver`, `datetimeevents`, `ingredientevents`, `procedureevents`*

---

## How Do We Find Chemotherapy Patients?

There's no single "chemotherapy" column in the data. We search **three different places** and combine the results:

```
Method 1: DIAGNOSIS CODES
  └── Look for ICD codes like "Z5111" (Encounter for chemotherapy)

Method 2: PROCEDURE CODES
  └── Look for codes like "9925" (Injection of chemo substance)

Method 3: PRESCRIPTION DRUGS
  └── Search drug names for: Methotrexate, Carboplatin, Etoposide,
      Tamoxifen, Cisplatin, Doxorubicin, Paclitaxel, etc.

If ANY of these match → Patient is in our chemotherapy cohort
```

---

## What Features Do We Feed Into the Model?

We extract **45 features** from the data, grouped into categories:

| Category | # Features | Examples |
|----------|-----------|---------|
| **Demographics** | 6 | Age, gender, insurance, marital status, race, admission type |
| **Admission Info** | 3 | Length of stay, discharge location, ED wait time |
| **Comorbidities** | 7 | Charlson Index, diabetes flag, heart failure flag, renal disease, COPD, liver disease, cancer type |
| **Lab Results** | 6 | Last WBC, hemoglobin, platelets, creatinine, albumin, abnormal lab count |
| **Medications** | 5 | Number of medications, chemo drug type, chemo route, antibiotics flag, med administration count |
| **ICU Data** | 8 | Had ICU stay, ICU length of stay, max heart rate, min BP, max temperature, min SpO2, fever flag, fluid balance |
| **Hospital Stay** | 4 | Number of transfers, primary service, DRG severity, DRG mortality |
| **Other** | 3 | BMI, positive infection culture flag, prior admissions in past year |
| **History** | 3 | Number of prior admissions, previous readmission flag, days since last discharge |

**Target variable:** `readmit_30day` → **1** (readmitted within 30 days) or **0** (not readmitted)

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **Python** | Primary programming language |
| **Pandas** | Data manipulation and feature engineering |
| **Scikit-learn** | ML model training, evaluation, and pipelines |
| **XGBoost / LightGBM** | Gradient boosting models (primary models) |
| **Google BigQuery** | Querying full MIMIC-IV dataset at scale |
| **Flask / FastAPI** | REST API for serving predictions |
| **Streamlit** | Interactive dashboard for clinicians |
| **Docker** | Containerization for deployment |
| **Google Cloud Platform** | Cloud deployment (Cloud Run / App Engine) |
| **MLflow** | Experiment tracking and model registry |
| **Jupyter Notebooks** | Exploration and prototyping |

---

## Project Roadmap 🗺️

### Phase 1: Data Exploration & Understanding ✅ *(Current)*
> *"Understand what we have before we build anything"*

- [x] Set up project repository
- [x] Understand the MIMIC-IV demo dataset structure
- [x] Identify all relevant tables and their relationships
- [x] Document how each table contributes to the project
- [x] Find chemotherapy patients in the demo data
- [x] Verify 30-day readmission calculation logic
- [ ] Exploratory Data Analysis (EDA) notebook with visualizations

**Deliverable:** EDA notebook, dataset documentation

---

### Phase 2: Data Pipeline & Feature Engineering
> *"Turn raw hospital data into model-ready features"*

- [ ] Build cohort selection module (identify chemo patients)
- [ ] Build target variable construction (30-day readmission labels)
- [ ] Build feature extraction functions for each category:
  - [ ] Demographic features
  - [ ] Comorbidity features (Charlson Index calculation)
  - [ ] Lab result features (last-before-discharge values)
  - [ ] Medication features
  - [ ] ICU features (vitals aggregation)
  - [ ] Hospital stay features
- [ ] Handle missing values strategy
- [ ] Create the final feature matrix (one row per admission)
- [ ] Write unit tests for each feature extraction function

**Deliverable:** Clean feature matrix CSV, reusable Python modules

---

### Phase 3: Model Development & Evaluation
> *"Train models and find the best one"*

- [ ] Split data into train/test sets (stratified by target)
- [ ] Establish a baseline model (Logistic Regression)
- [ ] Train advanced models:
  - [ ] Random Forest
  - [ ] XGBoost
  - [ ] LightGBM
- [ ] Handle class imbalance (SMOTE / class weights)
- [ ] Hyperparameter tuning (GridSearch / Optuna)
- [ ] Evaluate using clinical metrics:
  - [ ] AUROC (Area Under ROC Curve)
  - [ ] AUPRC (Area Under Precision-Recall Curve)
  - [ ] Sensitivity / Specificity
  - [ ] F1 Score
- [ ] Feature importance analysis (SHAP values)
- [ ] Model interpretability report

**Deliverable:** Trained model, evaluation report, SHAP analysis

---

### Phase 4: BigQuery Migration
> *"Scale from 100 patients to 300,000+"*

- [ ] Set up Google Cloud project and BigQuery access
- [ ] Get MIMIC-IV access on PhysioNet (requires credentialing)
- [ ] Port cohort selection logic to BigQuery SQL
- [ ] Port feature engineering to BigQuery SQL
- [ ] Validate BigQuery results match local demo results
- [ ] Retrain model on full dataset
- [ ] Re-evaluate model performance at scale

**Deliverable:** BigQuery SQL scripts, full-scale trained model

---

### Phase 5: API Development
> *"Make the model accessible via a web API"*

- [ ] Build a REST API using FastAPI
  - [ ] `POST /predict` — accepts patient data, returns risk score
  - [ ] `GET /health` — health check endpoint
  - [ ] `GET /model-info` — model version and metadata
- [ ] Input validation and error handling
- [ ] Request/response logging
- [ ] API documentation (auto-generated Swagger/OpenAPI)
- [ ] Write API integration tests

**Deliverable:** Working FastAPI application

---

### Phase 6: Dashboard / Frontend
> *"Give clinicians a visual tool to use"*

- [ ] Build an interactive Streamlit dashboard with:
  - [ ] Patient risk score lookup
  - [ ] Feature importance visualization for each prediction
  - [ ] Cohort-level readmission statistics
  - [ ] Model performance metrics display
  - [ ] Historical prediction tracking
- [ ] Design for clinical users (non-technical, simple, clear)

**Deliverable:** Streamlit web dashboard

---

### Phase 7: Containerization & Deployment
> *"Package everything and ship it"*

- [ ] Create Dockerfiles for:
  - [ ] API service
  - [ ] Dashboard service
- [ ] Create `docker-compose.yml` for local multi-service setup
- [ ] Set up CI/CD pipeline (GitHub Actions)
  - [ ] Automated testing on push
  - [ ] Docker image build and push
  - [ ] Automated deployment on merge to main
- [ ] Deploy to Google Cloud:
  - [ ] Cloud Run (for API)
  - [ ] Cloud Run (for Dashboard)
  - [ ] Cloud Storage (for model artifacts)
- [ ] Set up monitoring and alerting
- [ ] Load testing

**Deliverable:** Deployed, production-ready application

---

### Phase 8: Documentation & Handoff
> *"Make sure anyone can pick this up"*

- [ ] Complete API documentation
- [ ] User guide for the dashboard
- [ ] Model card (describing model, its limitations, intended use)
- [ ] Architecture diagram
- [ ] Deployment runbook
- [ ] Future improvement recommendations

**Deliverable:** Complete project documentation

---

## Project Structure

```
MIMIC-IV/
├── mimic-iv-clinical-database-demo-2.2/     # Raw demo dataset
│   ├── hosp/                                # Hospital-wide tables (.csv.gz)
│   ├── icu/                                 # ICU tables (.csv.gz)
│   └── demo_subject_id.csv                  # List of 100 patient IDs
│
├── notebooks/                               # Jupyter notebooks
│   ├── 01_eda.ipynb                         # Exploratory Data Analysis
│   ├── 02_cohort_selection.ipynb            # Finding chemo patients
│   ├── 03_feature_engineering.ipynb         # Building features
│   ├── 04_model_training.ipynb              # Training & evaluation
│   └── 05_bigquery_migration.ipynb          # Porting to BigQuery
│
├── src/                                     # Source code modules
│   ├── data/
│   │   ├── cohort.py                        # Cohort selection logic
│   │   ├── features.py                      # Feature engineering
│   │   └── preprocessing.py                 # Data cleaning & transforms
│   ├── models/
│   │   ├── train.py                         # Model training
│   │   ├── evaluate.py                      # Model evaluation
│   │   └── predict.py                       # Prediction logic
│   ├── api/
│   │   ├── app.py                           # FastAPI application
│   │   ├── schemas.py                       # Request/response models
│   │   └── routes.py                        # API endpoints
│   └── dashboard/
│       └── app.py                           # Streamlit dashboard
│
├── sql/                                     # BigQuery SQL queries
│   ├── cohort_selection.sql
│   ├── feature_engineering.sql
│   └── validation.sql
│
├── models/                                  # Saved model artifacts
│   └── model_v1.pkl
│
├── tests/                                   # Unit and integration tests
│   ├── test_cohort.py
│   ├── test_features.py
│   └── test_api.py
│
├── docker/                                  # Docker configuration
│   ├── Dockerfile.api
│   ├── Dockerfile.dashboard
│   └── docker-compose.yml
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml                        # GitHub Actions pipeline
│
├── requirements.txt                         # Python dependencies
├── README.md                                # This file
├── .gitignore
└── LICENSE
```

---

## How to Get Started

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)
- Git

### Setup
```bash
# 1. Clone the repository
git clone <repository-url>
cd MIMIC-IV

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # On Mac/Linux
venv\Scripts\activate           # On Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Verify the dataset is in place
ls mimic-iv-clinical-database-demo-2.2/hosp/
ls mimic-iv-clinical-database-demo-2.2/icu/

# 5. Run the first notebook
jupyter notebook notebooks/01_eda.ipynb
```

### Reading the Data Files
The data files are compressed CSV (`.csv.gz`). Python's Pandas library reads them directly:
```python
import pandas as pd

# Pandas auto-detects .gz compression — no extra steps needed
patients = pd.read_csv('mimic-iv-clinical-database-demo-2.2/hosp/patients.csv.gz')
print(patients.head())
```

---

## Key Terms Glossary

| Term | Meaning |
|------|---------|
| **Readmission** | When a patient returns to the hospital within a set period after discharge |
| **Chemotherapy** | Drug treatment used to kill cancer cells |
| **ICD Code** | International Classification of Diseases — standardized codes for diagnoses and procedures |
| **MIMIC-IV** | A large public clinical database from MIT containing real hospital data |
| **subject_id** | Unique identifier for each patient |
| **hadm_id** | Unique identifier for each hospital admission |
| **stay_id** | Unique identifier for each ICU stay |
| **Comorbidity** | Additional medical conditions a patient has alongside the primary condition |
| **Charlson Index** | A scoring system that predicts mortality based on comorbidities |
| **AUROC** | Area Under the ROC Curve — a metric measuring how well the model distinguishes between classes |
| **Feature Engineering** | The process of extracting useful input variables from raw data |
| **SHAP** | A method to explain what each feature contributes to a specific prediction |
| **WBC** | White Blood Cell count — critical for chemo patients (chemo destroys WBCs) |
| **Neutropenia** | Dangerously low white blood cell count — a common chemo side effect |
| **DRG** | Diagnosis Related Group — a billing classification that includes severity scores |

---

## Team

| Name | Role |
|------|------|
| — | — |

---

## License

This project uses the MIMIC-IV Clinical Database Demo, which is released under the [PhysioNet Credentialed Health Data License](https://physionet.org/content/mimic-iv-demo/2.2/).

---

> **Note:** This project is built for educational and research purposes. Any clinical deployment would require extensive validation, regulatory approval, and clinical oversight.
