# N100 Financial Intelligence

A complete financial analytics platform for the **Nifty 100** universe built using **Python, SQLite, FastAPI, Streamlit, and Scikit-learn**.

The project performs data ingestion, financial ratio computation, company clustering, portfolio analytics, report generation, and exposes the results through REST APIs and an interactive dashboard.

---

# Features

- ETL pipeline for loading financial datasets
- SQLite database with normalized schema
- Financial ratio computation
- Growth and profitability analysis
- Composite Quality Score generation
- Company clustering using Machine Learning
- Portfolio analytics
- Peer comparison
- Sector analytics
- PDF report generation
- FastAPI REST API
- Interactive Streamlit dashboard
- Automated unit and API tests

---

# Technology Stack

- Python 3.11+
- FastAPI
- Streamlit
- SQLite
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Pytest
- Ruff
- Black

---

# Project Structure

```
n100-financial-intelligence/
│
├── data/
│   └── raw/
│
├── db/
│   ├── nifty100.db
│   └── schema.sql
│
├── docs/
│   ├── openapi.json
│   ├── postman_collection.json
│   └── analyst_guide.pdf
│
├── output/
│   ├── cluster_labels.csv
│   ├── outlier_report.csv
│   ├── portfolio_stats.csv
│   └── perf_notes.md
│
├── reports/
│   └── pytest_report.html
│
├── src/
│   ├── analytics/
│   ├── api/
│   ├── dashboard/
│   ├── etl/
│   ├── reports/
│   └── screener/
│
├── tests/
│
├── requirements.txt
└── README.md
```

---

# Installation

## Clone Repository

```bash
git clone <repository-url>
cd n100-financial-intelligence
```

## Create Virtual Environment

### Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Running the ETL Pipeline

```bash
python -m src.etl.loader
```

The ETL pipeline will

- Create the database schema
- Load Excel datasets
- Normalize data
- Perform validation
- Populate SQLite database

---

# Running FastAPI

```bash
uvicorn src.api.main:app --reload
```

Swagger UI

```
http://127.0.0.1:8000/docs
```

OpenAPI Specification

```
http://127.0.0.1:8000/openapi.json
```

---

# Running Streamlit Dashboard

```bash
streamlit run src/dashboard/app.py
```

---

# Running Tests

Run all tests

```bash
pytest
```

Generate HTML report

```bash
pytest tests --html=reports/pytest_report.html
```

---

# Code Quality

Format code

```bash
black src tests
```

Run lint checks

```bash
ruff check src tests
```

---

# API Documentation

Interactive Swagger

```
http://127.0.0.1:8000/docs
```

OpenAPI JSON

```
docs/openapi.json
```

Postman Collection

```
docs/postman_collection.json
```

---

# Dashboard Modules

- Home
- Company Profile
- Screener
- Peer Comparison
- Financial Trends
- Sector Analysis
- Capital Allocation
- Reports
- Valuation

---

# Output Files

The project generates

- cluster_labels.csv
- outlier_report.csv
- portfolio_stats.csv
- pytest_report.html
- openapi.json
- postman_collection.json
- analyst_guide.pdf
- perf_notes.md

---

# Testing

The project includes

- Unit Tests
- API Tests
- ETL Validation Tests
- Performance Tests

Run all tests

```bash
pytest
```

---

# Troubleshooting

### Database not found

Run the ETL pipeline before starting the API.

### Streamlit page not opening

Verify that

```bash
streamlit run src/dashboard/app.py
```

is executed from the project root.

### API not responding

Verify that FastAPI is running

```bash
uvicorn src.api.main:app --reload
```

---

# Author

**Sahil Pratap Singh**

B.Tech Electronics & Communication Engineering

---

# License

This project was developed for educational and analytical purposes.