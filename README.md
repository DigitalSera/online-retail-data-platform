# Online Retail Data Platform

## Project Overview

The Online Retail Data Platform is an end-to-end data engineering project that extracts data from a PostgreSQL source database, loads it into a local PostgreSQL data warehouse, and transforms it into an analytics-ready dimensional model using dbt.

The platform demonstrates data extraction, incremental loading, data validation, transformation, data quality testing, and analytical querying.

## Project Objectives

- Extract data from a source PostgreSQL database.
- Load raw data into a separate warehouse staging layer.
- Implement full and incremental extraction strategies.
- Build a dimensional data model using dbt.
- Apply data quality tests and validation.
- Generate business insights using SQL.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| PostgreSQL | Source database and data warehouse |
| psycopg2 | PostgreSQL connectivity |
| SQLAlchemy | Database toolkit |
| dbt Core | Data transformation and testing |
| dbt-postgres | PostgreSQL adapter for dbt |
| pandas | Data manipulation |
| Git and GitHub | Version control |

## Architecture

The platform follows a source-to-warehouse-to-analytics architecture.

```text
Source PostgreSQL Database
          |
          v
     Python ETL
          |
          v
PostgreSQL Data Warehouse
          |
          v
   Staging Schema
          |
          v
       dbt
          |
          v
   Analytics Schema
          |
          v
Business Intelligence
and SQL Analysis
```

### Database Layers

**1. Source Layer**

The source PostgreSQL database contains seven tables:

- categories
- customers
- addresses
- products
- orders
- order_items
- payments

The source database is accessed for reading and is not modified by the extraction pipeline.

**2. Staging Layer**

Raw extracted data is loaded into the warehouse's `staging` schema.

**3. Analytics Layer**

dbt transforms staging data into dimension and fact tables within the `analytics` schema.

## Data Extraction and Loading

Python scripts were developed to extract data from the source PostgreSQL database and load it into the local warehouse.

### Initial Full Extraction

The initial extraction loads all seven source tables into the warehouse.

```powershell
python scripts\extract_to_staging.py
```

The initial load successfully processed **7,565 records** across the seven source tables.

### Incremental Extraction

An incremental extraction process was implemented to identify and load eligible records based on the `updated_at` timestamp.

```powershell
python scripts\incremental_extract.py
```

The incremental pipeline includes:

- Stored extraction watermarks.
- A seven-day overlap window to account for late-arriving records.
- Batch processing for large tables.
- Upsert operations using PostgreSQL `ON CONFLICT`.
- Connection retry logic.
- Transaction handling and rollback on errors.
- Extraction logging.

The overlap strategy helps reduce the risk of missing records around extraction boundaries while upserts prevent duplicate records.

The `order_items` table is processed in batches rather than loading the entire table into memory.

**Data limitation:** During source profiling, `updated_at` values were observed to mirror `created_at` values. This limits the ability to establish whether the source reliably tracks subsequent record updates. Periodic full-load reconciliation is therefore recommended.

## Data Warehouse Design

The warehouse follows a dimensional modelling approach.

### Dimension Tables

| Dimension | Description |
|---|---|
| dim_customer | Customer information |
| dim_product | Product information |
| dim_category | Product category information |
| dim_date | Date attributes |

### Fact Tables

| Fact Table | Grain |
|---|---|
| fact_orders | One row per order |
| fact_order_items | One row per individual order item |
| fact_payments | One row per payment transaction |

The dimensions provide descriptive context, while the fact tables contain measurable business transactions.

Surrogate keys are used in the dimensional model to support relationships between facts and dimensions.

### Warehouse Entity Relationship Diagram

The warehouse ERD is documented in:

`docs/warehouse_erd.md`

It is also represented below.

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDERS : places
    DIM_CUSTOMER ||--o{ FACT_ORDER_ITEMS : purchases
    DIM_CUSTOMER ||--o{ FACT_PAYMENTS : makes
    DIM_DATE ||--o{ FACT_ORDERS : dates
    DIM_DATE ||--o{ FACT_ORDER_ITEMS : dates
    DIM_PRODUCT ||--o{ FACT_ORDER_ITEMS : contains
    DIM_CATEGORY ||--o{ DIM_PRODUCT : classifies
    FACT_ORDERS ||--o{ FACT_ORDER_ITEMS : contains
    FACT_ORDERS ||--o{ FACT_PAYMENTS : receives
```

These represent logical relationships in the dbt models and are not necessarily physical PostgreSQL foreign-key constraints.

## dbt Transformations

The dbt project is located at:

`dbt_project/online_retail_dbt`

The project uses:

- Staging models to clean and prepare extracted data.
- Dimension models to organise descriptive information.
- Fact models to represent business transactions.
- A seed file for state and region mapping.
- An incremental materialisation for the applicable fact model.

### dbt Configuration

| Configuration | Value |
|---|---|
| Project name | online_retail_dbt |
| Database | retail_dw |
| Staging schema | staging |
| Analytics schema | analytics |
| Target | dev |
| Adapter | PostgreSQL |

### Running dbt

Navigate to the dbt project directory:

```powershell
cd dbt_project\online_retail_dbt
```

Load the warehouse password into the environment variable expected by the dbt profile:

```powershell
$env:DBT_PASSWORD = "YOUR_WAREHOUSE_PASSWORD"
```

Run the following commands:

```powershell
dbt debug
dbt seed
dbt run
dbt test
dbt docs generate
```

To return to the project root:

```powershell
cd ..\..
```

The generated dbt documentation and lineage information can be accessed through the dbt documentation site.

## Data Quality and Testing

Data quality was assessed at both the extraction and transformation stages.

The project includes:

- Row-count validation.
- Primary-key uniqueness and null checks.
- Relationship tests between fact and dimension tables.
- Accepted-value tests for payment methods and payment statuses.
- Incremental extraction validation.
- Inspection of timestamp anomalies.

### dbt Test Results

The latest successful dbt test execution recorded:

| Result | Count |
|---|---:|
| Passed | 42 |
| Failed | 0 |
| Warnings | 0 |
| Errors | 0 |

### Identified Data Quality Issues

The source data assessment identified:

1. Fifteen future-dated order items.
2. Inconsistent capitalisation in some order status values.
3. `updated_at` timestamps mirroring `created_at` timestamps.

These records were preserved rather than silently removed. The findings and recommended actions are documented in `documentation/data_quality_report.md`.

## SQL Business Analysis

Five analytical SQL queries were developed to answer business questions.

The queries are available in:

`sql/analysis_queries.sql`

The analysis covers:

1. Monthly revenue trends and month-over-month changes using Common Table Expressions and `LAG()`.
2. Top five products by revenue within each category using window functions.
3. Customer lifetime value and customer segmentation into Platinum, Gold, Silver and Bronze tiers.
4. Payment success rates across payment methods.
5. Monthly comparison of new and returning customers.

Interpretations of the analytical findings are documented in:

`documentation/analysis_findings.md`

## Project Documentation and Screenshots

The project includes supporting documentation and screenshots showing the dbt project structure, models, lineage and test results.

The screenshots are stored in the `screenshots` directory.

Key documentation files:

- `docs/warehouse_erd.md` — Warehouse entity relationship diagram.
- `documentation/analysis_findings.md` — SQL analysis findings.
- `documentation/data_quality_report.md` — Data quality assessment.

## Project Setup

### Prerequisites

- Python 3.11 or a compatible Python version.
- PostgreSQL.
- Git.
- Access to the source PostgreSQL database.

### 1. Clone the Repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd online-retail-data-platform
```

### 2. Create and Activate a Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Update `.env` with the appropriate source and local warehouse database credentials.

The dbt profile also requires `DBT_PASSWORD` to be set in the environment before running dbt commands.

**Security:** Database credentials must never be committed to the repository.

### 5. Prepare the Warehouse

Create the local PostgreSQL warehouse database named `retail_dw` and ensure the configured database user has the required permissions.

### 6. Run the Extraction Pipeline

From the project root:

```powershell
python scripts\extract_to_staging.py
```

For subsequent incremental extraction runs:

```powershell
python scripts\incremental_extract.py
```

### 7. Run dbt Transformations

```powershell
cd dbt_project\online_retail_dbt

$env:DBT_PASSWORD = "YOUR_WAREHOUSE_PASSWORD"

dbt debug
dbt seed
dbt run
dbt test
dbt docs generate
```

## Conclusion

This project demonstrates the development of a small-scale data engineering platform, from source extraction and warehouse loading to dimensional modelling, data quality testing and business analysis.

It highlights practical approaches to building a structured and reproducible data pipeline while identifying data quality limitations that should be considered in a production environment.
