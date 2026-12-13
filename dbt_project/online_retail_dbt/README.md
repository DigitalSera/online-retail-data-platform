# Online Retail Data Platform

## 1. Project Overview

The Online Retail Data Platform is an end-to-end data engineering project designed to extract, transform, validate and analyse retail transaction data.

The project uses data from a Supabase PostgreSQL source database and loads it into a locally hosted PostgreSQL data warehouse. Python handles data extraction and loading, while dbt manages data transformation, testing and documentation.

The resulting warehouse supports business analysis relating to sales performance, customer behaviour, products and payment transactions.

## 2. Project Objectives

The main objectives are to:

- Build a reliable data extraction and loading pipeline.
- Implement full and incremental data extraction strategies.
- Organise raw data into a structured staging layer.
- Develop a dimensional data warehouse using a star schema.
- Implement data quality tests.
- Create reusable business analysis queries.
- Generate technical documentation and model lineage.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and loading |
| PostgreSQL | Source database and data warehouse |
| Supabase | Hosted source database |
| dbt Core | Data transformation and modelling |
| dbt-postgres | PostgreSQL adapter for dbt |
| SQL | Data validation and business analysis |
| pgAdmin 4 | Database management |
| Git and GitHub | Version control and project collaboration |

## 4. Data Sources

The project uses seven source tables from the `shop` schema:

1. categories
2. customers
3. addresses
4. products
5. orders
6. order_items
7. payments

The source tables contain 7,565 records in total at the time of the initial extraction.

## 5. Data Architecture

The pipeline follows this process:

Supabase PostgreSQL  
↓  
Python Extraction Pipeline  
↓  
Local PostgreSQL Data Warehouse  
↓  
Staging Layer  
↓  
dbt Transformation  
↓  
Analytics Layer  
↓  
Business Analysis

### Warehouse Schemas

**Staging:** Contains the extracted source data.

**Analytics:** Contains the transformed dimensions, fact tables and analytical datasets.

## 6. Data Extraction

Python was used to connect to the source and warehouse databases.

The extraction pipeline supports:

- Initial full extraction.
- Incremental extraction using updated_at timestamps.
- Seven-day overlap for incremental extraction.
- Upsert operations to avoid duplicate records.
- Batch loading.
- Watermark tracking.
- Extraction logging.

The source database was accessed using read-only credentials.

## 7. Dimensional Modelling

The analytics layer contains four dimension tables:

- dim_customer
- dim_product
- dim_category
- dim_date

It also contains three fact tables:

- fact_orders
- fact_order_items
- fact_payments

The fact tables capture transactions at different levels of detail, while the dimensions provide descriptive information for analysis.

## 8. Data Quality and Testing

Data validation included:

- Primary key uniqueness checks.
- Null-value checks.
- Referential integrity validation.
- Duplicate record checks.
- Timestamp profiling.
- Incremental extraction validation.
- dbt model tests.

dbt tests were implemented using uniqueness and not-null checks, alongside staging model validations.

## 9. dbt Features Implemented

The project includes:

- dbt sources.
- Staging models.
- Dimension models.
- Fact models.
- An incremental fact model.
- A CSV seed for state-to-region mapping.
- Schema tests.
- Model documentation.
- Model lineage generation.

## 10. Business Analysis

Five business questions were investigated using SQL:

1. Monthly revenue compared with the previous month using LAG().
2. Top five products per category using ranking functions.
3. Customer lifetime value and customer segmentation using NTILE() and CASE.
4. Payment success rates by payment method.
5. New versus returning customers by month.

The SQL queries are available in `sql/analysis_queries.sql`.

Business interpretations and recommendations are documented in `documentation/analysis_findings.md`.

## 11. Data Quality Considerations

The source data contains some future-dated order and order-item records. These were retained rather than deleted or modified.

The source timestamps also showed that updated_at values were equal to created_at during profiling. Therefore, the reliability of future incremental detection depends on the source system maintaining updated_at when records change.

These limitations are documented for transparency.

## 12. Project Structure

```text
online-retail-data-platform/
│
├── data/
├── documentation/
├── logs/
├── screenshots/
├── scripts/
├── sql/
│   ├── analysis_queries.sql
│   └── data_quality_checks.sql
│
├── dbt_project/
│   └── online_retail_dbt/
│       ├── models/
│       │   ├── staging/
│       │   └── marts/
│       ├── seeds/
│       ├── macros/
│       └── tests/
│
├── .gitignore
└── README.md
```

## 13. Running the Project

1. Install Python and PostgreSQL.
2. Create and activate a Python virtual environment.
3. Install the required Python packages.
4. Configure database credentials using environment variables.
5. Run the Python extraction scripts.
6. Navigate to the dbt project directory.
7. Configure the dbt PostgreSQL profile.
8. Run `dbt debug` to verify the connection.
9. Run `dbt run` to build the models.
10. Run `dbt test` to execute the tests.
11. Run `dbt seed` to load the seed data.
12. Run `dbt docs generate` to generate documentation.

Database credentials must be configured locally and must not be committed to version control.

## 14. Project Deliverables

- Python extraction scripts.
- PostgreSQL staging and analytics schemas.
- dbt transformation models.
- dbt tests and seed data.
- SQL business analysis queries.
- Data quality documentation.
- dbt documentation and lineage.
- Project demonstration.

## 15. Conclusion

The project demonstrates an end-to-end retail data engineering workflow, from source extraction and warehouse loading to dimensional modelling, data validation and business analysis.

It provides a structured foundation for understanding retail transactions and generating insights that can support business decision-making.