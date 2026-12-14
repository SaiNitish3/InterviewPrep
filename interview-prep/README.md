# IT Interview Prep

Question bank for IT interviews. Starting with **Data Engineering**; more roles later.

## Run locally
```bash
pip install -r requirements.txt
python validate.py          # checks every question file
streamlit run app.py
```

## Add questions
Create `questions/<role>/<topic>.yaml` (for example `questions/data_engineering/pyspark.yaml`):

```yaml
topic: PySpark
questions:
  - id: spark-001            # unique across the whole repo
    level: beginner          # beginner | intermediate | advanced
    question: "..."
    answer: |
      ...
    code: |                  # optional
      ...
    lang: python             # optional (default: sql for topic SQL, python otherwise)
    tags: [spark]
```
Run `python validate.py` before every commit.

## Deploy (free)
1. Push this folder to a GitHub repo.
2. Go to Streamlit Community Cloud, click "New app", pick the repo, and set the main file to `app.py`.

## Planned topics (data engineering)
SQL, Python, PySpark, Databricks, Delta Lake and Lakehouse, Azure Data Factory, Synapse,
Data Warehousing and Modelling, Power BI, Gen AI.
