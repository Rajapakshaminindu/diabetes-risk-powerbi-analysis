# 🏥 Diabetes Risk & Patient Health Analytics Dashboard

An end-to-end Healthcare Business Intelligence and Data Analytics project built using **Microsoft Power BI**, **Power Query (M)**, **DAX**, and **Python**. This interactive dashboard investigates how patient lifestyle habits, physical activity levels, and clinical metrics correlate with diabetes risk across **15,000 patient records** spanning **18 Indian cities**.

---

## 📊 Interactive Dashboard Overview

![Diabetes Risk Analytics Dashboard](images/dashboard_preview.png)

> **Note on Preview Screenshot:** The preview above shows the dashboard with the **`city` slicer filtered to `Bengaluru`** (1,535 patients). Both the **full 15,000-patient dataset** and the **Bengaluru slicer view** are summarized below.

---

## 💡 Key Analytical Findings & Clinical Insights

### 1. Full Dataset Cohort (15,000 Patients Across 18 Cities)
- **Demographic & Clinical Baseline**:
  - **Total Patient Population**: 15,000 patients
  - **Average Age**: 44.33 years
  - **Average BMI**: 23.06 $kg/m^2$
- **Diabetes Risk Distribution**:
  - **Low Risk**: 9,000 patients (**60.00%**)
  - **Moderate Risk**: 3,750 patients (**25.00%**)
  - **High Risk**: 2,250 patients (**15.00%**)
- **Sedentary Lifestyle Directly Elevates Diabetes Risk**:
  - **Sedentary Cohort**: **1,040 of 4,950** patients are High Risk (**21.01%**).
  - **Moderate Activity Cohort**: **711 of 4,950** patients are High Risk (**14.36%**).
  - **Active Cohort**: **499 of 5,100** patients are High Risk (**9.78%**).
  - **Takeaway**: Regular physical activity is associated with a **>2x lower high-risk rate** compared to a sedentary routine (9.78% vs. 21.01%).
- **BMI Category Breakdown (WHO Thresholds)**:
  - **Normal Weight**: **57.73%** (8,660 patients)
  - **Overweight**: **24.15%** (3,622 patients)
  - **Underweight**: **12.37%** (1,856 patients)
  - **Obese**: **5.75%** (862 patients)
  - **Takeaway**: Nearly **30% of the total cohort** (4,484 patients) falls into Overweight or Obese categories.

### 2. Bengaluru Slicer View (Shown in Dashboard Preview — 1,535 Patients)
- **Baseline**: 1,535 patients | Average Age: **44.48 years** | Average BMI: **22.97 $kg/m^2$**
- **BMI Breakdown**: Normal **57.85%** (888), Overweight **23.45%** (360), Underweight **13.22%** (203), Obese **5.47%** (84)
- **Activity vs. High Risk**: Sedentary **17.63%** (95 / 539), Moderate **14.69%** (73 / 497), Active **8.02%** (40 / 499)

---

## 🛠️ Data Pipeline & Transformation (Power Query & Python)

- **Missing Data Handling**: Replaced blank and null values in `smoking_status` (472 missing), `alcohol_consumption` (3,788 missing), and `income_bracket` (463 missing) with `"Unknown"` to maintain slicer integrity.
- **Clinical Categorization (`bmi_category`)**: Implemented standard World Health Organization (WHO) BMI classifications using Power Query M (also available in [`powerbi/power_query.m`](powerbi/power_query.m)):
  ```powerquery
  if [bmi] <= 18.5 then "Underweight"
  else if [bmi] <= 24.9 then "Normal"
  else if [bmi] <= 29.9 then "Overweight"
  else "Obese"
  ```
- **Aggregation Correction**: Configured KPI and visual aggregations using distinct patient counts (`DISTINCTCOUNT('diabetes_risk'[patient_id])` — see [`powerbi/measures.dax`](powerbi/measures.dax)) rather than raw numeric sums.

---

## 🎛️ Dashboard Features & Visual Architecture

| Component | Visual Type | Analytical Purpose |
| :--- | :--- | :--- |
| **Executive KPIs** | Single-value Cards | Instant visibility into Total Patients, Average Age, and Average BMI |
| **Activity vs. Risk** | Clustered Column Chart | Cross-analyzes `physical_activity_level` (Sedentary, Moderate, Active) against `diabetes_risk` (Low, Moderate, High) |
| **Weight Distribution** | Donut Chart | Shows proportional breakdown of patient health across WHO BMI categories |
| **Geographic Analysis** | Clustered Bar Chart | Tracks patient volume and health trends across 18 cities |
| **Interactive Slicers** | Slicer Panels | Dynamic filtering across `city` and `gender` (Female, Male, Other) |

---

## 📁 Repository Structure

```text
├── data/
│   └── diabetes_risk.csv            # Primary dataset (15,000 patient records, 19 columns)
├── images/
│   └── dashboard_preview.png        # High-resolution Power BI dashboard screenshot
├── powerbi/
│   ├── power_query.m                # Reusable Power Query M transformation script
│   └── measures.dax                 # Core DAX measures for KPIs and risk rates
├── scripts/
│   └── analyze_diabetes_risk.py     # Zero-dependency Python CLI for validation, cleaning & stats
├── tests/
│   └── test_analysis.py             # Unit tests verifying BMI rules, imputation, and cohort metrics
└── README.md                        # Project documentation & analytical findings
```

---

## 📋 Data Dictionary

| Field Name | Data Type | Description |
| :--- | :--- | :--- |
| `patient_id` | Integer | Unique identifier for each patient |
| `age` | Integer | Patient age (in years) |
| `gender` | Text | `Female`, `Male`, `Other` |
| `city` | Text | Patient residential city (18 Indian cities) |
| `bmi` | Decimal | Body Mass Index ($kg/m^2$) |
| `bmi_category` | Text | Derived WHO category (`Underweight`, `Normal`, `Overweight`, `Obese`) |
| `family_history_diabetes` | Text | Genetic risk indicator (`Yes` / `No`) |
| `physical_activity_level` | Text | `Sedentary`, `Moderate`, `Active` |
| `diet_type` | Text | `Vegetarian`, `Non-Vegetarian`, `Pescatarian`, `Vegan` |
| `smoking_status` | Text | `Never`, `Current`, `Former`, `Unknown` (after imputation) |
| `alcohol_consumption` | Text | `Never`, `Occasional`, `Regular`, `Unknown` (after imputation) |
| `hours_sleep_per_night` | Decimal | Average nightly sleep duration (hours) |
| `stress_level` | Integer | Self-reported stress score (1–10 scale) |
| `fasting_blood_sugar` | Integer | Fasting blood glucose level (mg/dL) |
| `hba1c_level` | Decimal | Glycated hemoglobin level (%) |
| `blood_pressure_systolic` | Integer | Systolic blood pressure (mmHg) |
| `blood_pressure_diastolic` | Integer | Diastolic blood pressure (mmHg) |
| `waist_circumference_cm` | Decimal | Waist circumference (cm) |
| `income_bracket` | Text | `Low`, `Middle`, `High`, `Unknown` (after imputation) |
| `diabetes_risk` | Text | Target risk outcome (`Low`, `Moderate`, `High`) |

---

## 🚀 How to Open / Recreate the Project

1. Clone this repository:
   ```bash
   git clone https://github.com/Rajapakshaminindu/diabetes-risk-powerbi-analysis.git
   cd diabetes-risk-powerbi-analysis
   ```
2. **Verify & Explore Data via Python (no external dependencies required)**:
   ```bash
   python scripts/analyze_diabetes_risk.py
   python scripts/analyze_diabetes_risk.py --city Bengaluru
   python -m unittest discover -s tests -v
   ```
   You can also export a cleaned CSV (including `bmi_category` and `"Unknown"` imputation) with:
   ```bash
   python scripts/analyze_diabetes_risk.py --export-clean data/diabetes_risk_cleaned.csv
   ```
3. **Recreate in Power BI**:
   - Open **Power BI Desktop** or **Power BI Service** ([app.powerbi.com](https://app.powerbi.com)).
   - Import `data/diabetes_risk.csv` and apply the M transformations in [`powerbi/power_query.m`](powerbi/power_query.m).
   - Add the KPI and risk measures from [`powerbi/measures.dax`](powerbi/measures.dax) and interact with the slicers!

---

## 👤 Author
- **GitHub**: [@Rajapakshaminindu](https://github.com/Rajapakshaminindu)
