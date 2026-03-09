# Product Tracking ETL Pipeline

## Overview

This project implements a small-scale **data engineering pipeline** that collects product data from a website, processes it, and loads it into a **PostgreSQL data warehouse** for analysis and visualization.

The workflow is orchestrated using **Apache Airflow**, which schedules and manages the tasks of the pipeline including web scraping, data loading, transformation, validation, and storage.

The goal of this project is to demonstrate how different tools used in **data engineering and DataOps** can work together in a structured pipeline.

---

# Pipeline Architecture

```
Apache Airflow DAG (Orchestration)
│
▼
Web Scraping (Selenium)
│
▼
Temporary Storage (Shelve DB)
│
▼
PostgreSQL Staging Layer
│
▼
Data Transformation (Pandas)
│
▼
Data Validation / Quality Checks
│
▼
PostgreSQL Core Data Warehouse
│
▼
Power BI Dashboard
```

### Pipeline Explanation

**1. Apache Airflow (Orchestration)**  
Airflow manages the workflow as a Directed Acyclic Graph (DAG).  
It schedules and executes each step in the pipeline.

**2. Web Scraping (Selenium)**  
Selenium automates a browser to extract product data from the target website.

**3. Temporary Storage (Shelve DB)**  
The scraped data is temporarily stored locally using Shelve before being processed.

**4. PostgreSQL Staging Layer**  
Raw data is inserted into a staging schema in PostgreSQL.

**5. Data Transformation (Pandas)**  
The data is cleaned and transformed using Pandas.

**6. Data Validation / Quality Checks**  
Basic validation rules are applied to ensure the dataset quality.

Examples:
- Missing values check
- Duplicate removal
- Data type verification

**7. PostgreSQL Core Data Warehouse**  
The validated dataset is loaded into the core warehouse tables used for analytics.

**8. Power BI Dashboard**  
Power BI connects to PostgreSQL to visualize the data and build dashboards.

---

# Project Structure

```
project/
│
├── dags/
│   └── etl_pipeline.py
│
├── seleniumweb/
│   └── main.py
│
├── ETL_functions/
│   └── ETL.py
│
├── utils/
│   └── validation.py
│
├── tests/
│   └── test_validation.py
│
├── docs/
│   └── sphinx_documentation/
│
├── .github/
│   └── workflows/
│
└── README.md
```

### Folder Description

**dags/**  
Contains the Airflow DAG responsible for orchestrating the ETL workflow.

**seleniumweb/**  
Contains the Selenium scraper that extracts product data from the website.

**ETL_functions/**  
Contains the core ETL logic including data loading and transformation functions.

**utils/**  
Utility modules such as validation and data quality checks.

**tests/**  
Contains automated tests written with pytest to validate data quality functions.

**docs/**  
Project documentation generated with Sphinx.

**.github/workflows/**  
Contains the CI pipeline configuration for automated testing.

---

# DataOps Practices in This Project

This project integrates basic **DataOps principles** to improve reliability and automation.

### Version Control
The entire project is managed using **Git and GitHub**.

### Automated Testing

Tests are written using **pytest** and executed automatically in the CI pipeline.

Example test:

```
pytest tests/
```

These tests verify data validation logic and help detect issues early.

### Continuous Integration (CI)

GitHub Actions runs automated tests whenever code is pushed to the repository.

Example workflow steps:

```
Push code to GitHub
        │
        ▼
GitHub Actions Trigger
        │
        ▼
Install Dependencies
        │
        ▼
Run Unit Tests (pytest)
        │
        ▼
Validate Data Quality Functions
```

This ensures that new code changes do not break existing functionality.

---

# Technologies Used

- Python
- Selenium
- Pandas
- PostgreSQL
- Apache Airflow
- Pytest
- GitHub Actions
- Power BI

---


# Expected Outcome

After the pipeline runs:

- Data is scraped from the website
- Cleaned and validated
- Stored in the PostgreSQL data warehouse
- Visualized in Power BI dashboards

---

# Notes

This project is intended as a **learning example of a small ETL pipeline with DataOps practices**, not a production-grade system.
