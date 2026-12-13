# Online Retail Data Warehouse ERD

## Entity Relationship Diagram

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

## Fact Table Grain

- `fact_orders`: One row per order.
- `fact_order_items`: One row per individual order item.
- `fact_payments`: One row per payment transaction.

## Modelling Decisions

- Customer and product surrogate keys are generated using MD5 hashes.
- The date dimension uses an integer YYYYMMDD key.
- The order key connects orders to their order items and payments.
- The product dimension retains category_id to link products to categories.
- Customer and date dimensions are shared across relevant fact tables.

### Note

These are logical relationships represented by the dbt models; they are not necessarily physical PostgreSQL foreign-key constraints.
