# N100 Financial Intelligence
## Analyst Guide

Author: Sahil Pratap Singh

---

# 1. Introduction

N100 Financial Intelligence is a financial analytics platform developed for analysing companies in the Nifty 100 universe. The application combines an ETL pipeline, a SQLite database, FastAPI REST APIs, and a Streamlit dashboard to provide financial insights.

Main capabilities include:

- Financial ratio analysis
- Company screening
- Sector analysis
- Peer comparison
- Portfolio analytics
- Company clustering
- PDF report generation

---

# 2. System Requirements

- Python 3.11+
- SQLite
- Windows/Linux/macOS
- Internet browser

Required packages are listed in requirements.txt.

---

# 3. Installing the Project

Create a virtual environment.

```bash
python -m venv .venv
```

Activate it.

Windows

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies.

```bash
pip install -r requirements.txt
```

---

# 4. Running the ETL Pipeline

Run

```bash
python -m src.etl.loader
```

The ETL process

- Creates database schema
- Loads Excel files
- Normalizes data
- Validates records
- Populates SQLite database

---

# 5. Running FastAPI

Start the API.

```bash
uvicorn src.api.main:app --reload
```

Swagger UI

```
http://127.0.0.1:8000/docs
```

---

# 6. Running Streamlit

Launch the dashboard.

```bash
streamlit run src/dashboard/app.py
```

The sidebar contains:

- Home
- Company Profile
- Screener
- Peer Comparison
- Trends
- Sector Analysis
- Capital Allocation
- Reports
- Valuation

---

# 7. Dashboard Pages

## Home

Displays project overview.

## Company Profile

Shows company financial metrics.

## Screener

Filter companies using financial ratios.

## Peer Comparison

Compare multiple companies.

## Trends

Visualize historical financial performance.

## Sector Analysis

Analyze industries and sectors.

## Capital Allocation

Review free cash flow and capital efficiency.

## Reports

Generate PDF reports.

## Valuation

Displays available valuation information.

---

# 8. API Endpoints

Examples

GET /api/v1/health

GET /api/v1/companies

GET /api/v1/screener

GET /api/v1/sectors

GET /api/v1/portfolio

GET /api/v1/peers

---

# 9. Running Tests

Run

```bash
pytest
```

Generate HTML report

```bash
pytest tests --html=reports/pytest_report.html
```

---

# 10. Troubleshooting

## Database missing

Run the ETL pipeline.

## API not starting

Check that port 8000 is available.

## Dashboard not opening

Verify the correct location of app.py.

---

# 11. Project Outputs

The project generates:

- SQLite database
- Cluster labels
- Portfolio statistics
- Outlier reports
- HTML test report
- OpenAPI specification
- Postman collection

---

# 12. Conclusion

N100 Financial Intelligence provides a complete workflow from raw financial data ingestion to interactive analytics through REST APIs and a Streamlit dashboard.