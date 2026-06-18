# Sprint 1 Review – Data Foundation

## Sprint Goal

Build a fully loaded and validated SQLite database (`nifty100.db`) from 12 source datasets and establish the data foundation for all future analytics modules.

---

## Deliverables Completed

### ETL Components

* normaliser.py
* validator.py
* loader.py

### Database

* SQLite database created (`nifty100.db`)
* Foreign Keys enabled
* Schema implemented

### Testing

* 35+ Normaliser tests
* Validator tests
* All tests passing

### Outputs

* load_audit.csv generated
* validation_failures.csv generated

---

## Database Summary

| Table            | Rows |
| ---------------- | ---- |
| companies        | 92   |
| profitandloss    | 1164 |
| balancesheet     | 1058 |
| cashflow         | 1056 |
| analysis         | 16   |
| documents        | 1457 |
| prosandcons      | 14   |
| sectors          | 92   |
| stock_prices     | 5520 |
| financial_ratios | 1041 |

---

## Validation Results

### Foreign Key Check

PASSED

### Duplicate Checks

PASSED

### Manual Review

Companies Reviewed:

* TCS
* INFY
* RELIANCE
* HDFCBANK
* ITC

Result: PASSED

### Coverage Review

Companies with less than 5 years history:

| Company | Years |
| ------- | ----- |
| JIOFIN  | 3     |

Observation:
JIOFIN is a newly listed company and low coverage is expected.

Result: PASSED

---

## Sprint Outcome

Sprint 1 completed successfully.

Database foundation established and ready for KPI Engine development in Sprint 2.
