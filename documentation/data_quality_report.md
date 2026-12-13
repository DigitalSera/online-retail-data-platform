# Data Quality Report
## Online Retail Data Platform

### 1. Data Extraction and Loading
- Seven source tables were successfully extracted.
- A total of 7,565 records were loaded during the initial extraction.
- All seven staging tables passed row-count validation.
- Incremental extraction completed successfully.
- No eligible records were found during the first incremental run.
- The extraction process uses upsert logic to prevent duplicate records during repeated loads.

### 2. Data Integrity and Validation
- Fifteen future-dated order items were identified and preserved for investigation.
- `updated_at` values currently match `created_at`, limiting our ability to verify update tracking for modified records.
- Unique and not-null tests were implemented across staging and analytical models.
- Relationship tests were implemented to validate connections between fact and dimension tables.
- Accepted-values tests were implemented for payment methods and payment statuses.

### 3. dbt Testing Results
A total of 42 dbt data tests were executed successfully.

| Test category | Result |
|---|---:|
| Total tests | 42 |
| Passed | 42 |
| Failed | 0 |
| Warnings | 0 |
| Errors | 0 |

The tests covered:
- Uniqueness
- Not-null constraints
- Referential integrity through relationship tests
- Accepted values for payment methods and payment statuses

### 4. Identified Data Quality Issues
- Order statuses contain inconsistent capitalisation, including `COMPLETE`, `completed`, and `Completed`.
- Fifteen order items contain future-dated timestamps.
- The source `updated_at` fields currently mirror `created_at`, limiting confidence in detecting subsequent source-record updates.

### 5. Recommendations
- Standardise order-status values to a consistent format.
- Investigate the future-dated order items against the source records.
- Review the source system's `updated_at` behaviour to ensure reliable incremental extraction.
- Perform periodic full-load reconciliation to identify records that incremental extraction may miss.

### 6. Conclusion
The data platform successfully extracted and loaded all seven source tables, implemented incremental loading, and transformed the data into analytical models using dbt.

All 42 dbt data tests passed, providing validation of uniqueness, completeness, accepted categorical values, and relationships across the analytical models.