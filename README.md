# Zippto Night Owl — v1.1

India AI Open · Round 2 · Data Analyst (Build)

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

The first dashboard launch automatically runs `analysis.py` against `input_v1.1.zip` and creates `outputs/clean_orders.csv`. The raw input archive is included so the project is reproducible; no large generated CSV needs to be committed.

## Project structure
- `analysis.py` — data cleaning, timezone normalization, refunds, unit economics and audit outputs.
- `app.py` — interactive Streamlit dashboard; prepares outputs on first launch.
- `input_v1.1.zip` — original case-study input dataset.
- `sql/12_questions.sql` — PostgreSQL-style queries for the 12 business questions.
- `outputs/` — compact answer, audit and city/hour output files.
- `report/` — CFO decision memo.

Night is defined as 00:00–03:59 IST. Programme launch is 28 September 2026. Currency is INR.
