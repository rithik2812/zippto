# 🌙 Zippto Night Owl — Night Delivery Profitability Analysis

**India AI Open · Round 2 · Data Analyst (Build)**

An end-to-end business analytics project evaluating the financial sustainability of midnight grocery deliveries, customer behaviour, city-level unit economics, and the impact of free-delivery incentives across four Indian cities.

---

## 🔗 Live Dashboard

**[🚀 View Interactive Streamlit Dashboard](https://zippto-bqu5xvksje9nejnjpw8u5b.streamlit.app/)**

Explore night-versus-day performance, city-level economics, delivery metrics, weekly trends, and experiment results through interactive filters and visualisations.

---

## 📌 1. Business Context

Zippto, a 10-minute grocery delivery platform, introduced a midnight delivery programme operating between **12:00 AM and 4:00 AM IST** across four cities:

- Bengaluru
- Mumbai
- Gurugram
- Hyderabad

The programme was launched on **28 September 2026**.

The business wanted to evaluate whether the night-delivery programme was financially sustainable and whether free-delivery incentives could improve customer activity.

### Key Business Questions

1. Is midnight delivery financially sustainable?
2. How does night-time performance compare with daytime operations?
3. Which cities have stronger night-delivery economics?
4. Does free delivery increase night-order frequency?
5. Should Zippto continue, modify, or expand the programme?

**Objective:** Convert raw operational data into actionable insights and recommendations for business and finance stakeholders.

---

## 🛠️ 2. Solution Overview

Built an end-to-end analytics solution comprising a Python data-processing pipeline, an interactive Streamlit dashboard, and a CFO-focused decision report.

### A. Data Processing & Analytics — `analysis.py`

Implemented using **Python, Pandas, and NumPy**.

- Processed approximately **340K raw order records**.
- Removed duplicate order records using source-priority rules.
- Standardised city names across different naming conventions.
- Normalised timestamps into Indian Standard Time (IST).
- Processed refund adjustments and excluded test orders.
- Integrated order, store, rider-cost, and experiment-assignment data.
- Calculated GMV, Average Order Value (AOV), delivery performance, and contribution margin.
- Accounted for fixed night-store operating costs, including store-nights with zero orders.
- Generated cleaned datasets and data-quality audit outputs.

### B. Interactive Dashboard — `app.py`

Developed using **Streamlit**.

Dashboard capabilities include:

- **Night vs. Day Analysis:** Compare order volume, GMV, AOV, delivery performance, and contribution margin.
- **City-Level Economics:** Examine city-wise GMV and night contribution per order.
- **Operational Performance:** Track on-time delivery and refund rates.
- **Weekly Trends:** Explore changes in night and day performance over time.
- **Experiment Analysis:** Compare treatment and control group performance.
- **Interactive Filters:** Filter results by city, operating period, and experiment group.

### C. Business Calculations — `compute_answers.py`

Implemented calculations for the 12 business questions, including:

- Order volume and GMV.
- Average Order Value.
- Night versus day performance.
- City-level contribution economics.
- Customer repeat behaviour.
- Refund and delivery performance.
- Free-delivery experiment outcomes.

### D. CFO Decision Report — `make_report.py`

Generated a business-focused report covering:

- Executive summary and key findings.
- Night-versus-day performance.
- City-level unit economics.
- Free-delivery experiment results.
- Data-quality methodology.
- Strategic recommendations and limitations.

---

## 📊 3. Key Findings

### A. Night vs. Day Performance

| Metric | Night | Day |
|:---|---:|---:|
| Average Order Value (AOV) | ₹475.08 | ₹575.30 |
| On-Time Delivery Rate | 80.31% | 66.58% |
| Contribution per Order | **-₹24.36** | **+₹94.88** |
| Refund Rate | 2.72% | 1.81% |

**Key Insight:** Night deliveries achieved better on-time performance than daytime deliveries, but generated negative contribution per order under the supplied cost assumptions.

### B. City-Level Night Economics

| City | Contribution per Night Order |
|:---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

**Key Insight:** Bengaluru had the least negative contribution per night order, while Gurugram and Hyderabad showed substantially weaker unit economics.

### C. Free-Delivery Experiment

Users were randomly assigned to treatment and control groups.

| Experiment Group | Assigned Users | Night Orders per User |
|:---|---:|---:|
| Free Delivery (Treatment) | 21,098 | 0.7467 |
| Control | 20,902 | 0.6501 |

**Observed Order-Frequency Lift: +14.85%**

The treatment group recorded approximately 14.85% more night orders per assigned user than the control group.

> **Important:** The observed increase in order frequency does not establish improved profitability or statistical significance. The submitted analysis does not report a confidence interval or significance test for this lift.

---

## 💡 4. Business Recommendations

Based on the financial and operational findings:

1. **Avoid blanket free night delivery:** Increased order frequency does not necessarily translate into higher contribution profit.
2. **Use targeted incentives:** Evaluate selective promotions instead of subsidising every night order.
3. **Investigate weaker-performing cities:** Prioritise operational improvements in Gurugram and Hyderabad.
4. **Monitor Bengaluru as a pilot:** It has the least negative night contribution, but remains loss-making.
5. **Establish profitability thresholds:** Require four consecutive weeks of positive city-level contribution before scaling the programme.

---

## 🧹 5. Data Cleaning & Methodology

The raw dataset required several preprocessing steps before business analysis.

| Data Challenge | Approach |
|:---|:---|
| Duplicate order records | Applied source-priority-based deduplication |
| Inconsistent city names | Standardised city aliases |
| Mixed timezone formats | Localised naive timestamps to IST and converted timezone-aware timestamps |
| Test transactions | Excluded test orders |
| Refund records | Aggregated refund adjustments by original order ID |
| Missing refund values | Filled missing refund adjustments with zero |
| Fixed store operating costs | Generated a complete store-night matrix, including zero-order nights |

### Contribution Margin Calculation

The project uses the supplied cost assumptions to calculate contribution margin.

```text
Net Revenue =
    22% × (GMV - Discount + Refund Adjustment)
    + Delivery Fee

Contribution Margin =
    Net Revenue
    - Rider Cost
    - Packaging Cost
    - Allocated Store Cost
```

**Note:** Refund adjustments are stored as negative values. Contribution margin represents the costs included in the supplied model, not full company net profit.

---

## 📁 6. Project Structure

```text
zippto-night-owl/
│
├── analysis.py              # Data cleaning and unit economics
├── app.py                   # Interactive Streamlit dashboard
├── compute_answers.py       # Calculations for 12 business questions
├── make_report.py           # CFO decision report generation
│
├── input_v1.1.zip            # Original case-study dataset
├── cost_sheet.json           # Business cost assumptions
├── questions.md              # Business problem statements
├── requirements.txt          # Python dependencies
│
├── sql/
│   └── 12_questions.sql      # SQL queries for business questions
│
├── outputs/
│   ├── clean_orders.csv
│   ├── city_hour_economics.csv
│   └── data_quality_audit.csv
│
└── report/
    └── CFO_Decision_Memo.pdf
```

---

## ⚙️ 7. Tech Stack

| Category | Technologies |
|:---|:---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualisation | Streamlit |
| Database Querying | PostgreSQL, SQL |
| Reporting | ReportLab |
| Data Formats | CSV, JSON, ZIP |

---

## 🚀 8. Run Locally

### Step 1: Clone the Repository

```bash
git clone https://github.com/rithik2812/zippto.git
cd zippto
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Launch the Dashboard

```bash
streamlit run app.py
```

The first dashboard launch automatically executes `analysis.py` against `input_v1.1.zip` if the required cleaned output is unavailable.

The pipeline generates the cleaned dataset and supporting analytical outputs inside the `outputs/` directory.

The original input archive is included to support reproducibility without requiring large generated CSV files to be committed.

---

## ⚠️ 9. Limitations & Future Improvements

- Add confidence intervals and statistical significance testing for experiment outcomes.
- Analyse novelty effects to distinguish short-term promotional responses from sustained behaviour.
- Evaluate contribution profit per assigned customer as the primary experiment outcome.
- Make experiment metrics dynamically responsive to dashboard filters.
- Improve city-level cost allocation and handle zero-order city edge cases explicitly.
- Automate report generation directly from analytical outputs.
- Expand validation to handle new city aliases and inconsistent source records.

---

## 🎯 10. Final Takeaway

The analysis highlights an important business distinction: **higher order frequency and better delivery performance do not necessarily imply profitability.**

Although Zippto's night-delivery programme demonstrated stronger on-time performance and an observed increase in order frequency under free delivery, its contribution economics remained negative across all four cities.

The recommended strategy is to move away from blanket subsidies, improve city-level operating efficiency, and prioritise contribution profitability before expanding the night-delivery programme.

---

**Built with Python, Pandas, NumPy, SQL, and Streamlit.**
