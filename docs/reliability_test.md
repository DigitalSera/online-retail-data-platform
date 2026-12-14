# Reliability and Failure-Recovery Test Report

## Objective
To demonstrate that the incremental extraction pipeline can detect extraction failures, continue processing unaffected tables, and execute successfully on a subsequent run.

## 1. Controlled Failure Test

A temporary copy of the incremental extraction script was modified to reference a deliberately nonexistent source table (`products_recovery_test`).

**Result:**
- Successful tables: 6/7
- Failed tables: 1
- Failure detected and logged: Yes
- Pipeline continued processing unaffected tables: Yes

The failure occurred during source table schema lookup. No source database changes were made.

## 2. Recovery Test

The original incremental extraction script was executed after the controlled failure.

**Result:**
- Successful tables: 7/7
- Failed tables: 0
- Pipeline completed successfully: Yes

The `order_items` table processed 15 records during the run.

## 3. Duplicate-Key Validation

The validation script was executed after the recovery run.

| Staging table | Duplicate primary keys | Result |
|---|---:|---|
| addresses | 0 | PASS |
| categories | 0 | PASS |
| customers | 0 | PASS |
| order_items | 0 | PASS |
| orders | 0 | PASS |
| payments | 0 | PASS |
| products | 0 | PASS |

**Overall result:** No duplicate primary keys were found across the seven staging tables.

## 4. Conclusion

The controlled test demonstrated failure detection, continued processing of unaffected tables, successful subsequent execution, and duplicate-key validation.

The test simulated a missing source table. It did not simulate a network outage or a failure during a partially completed batch transaction.