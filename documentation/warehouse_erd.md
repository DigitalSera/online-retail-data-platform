\# Online Retail Data Warehouse ERD



\## Entity Relationship Diagram



```mermaid

erDiagram

&#x20;   DIM\_CUSTOMER ||--o{ FACT\_ORDERS : places

&#x20;   DIM\_CUSTOMER ||--o{ FACT\_ORDER\_ITEMS : purchases

&#x20;   DIM\_CUSTOMER ||--o{ FACT\_PAYMENTS : makes



&#x20;   DIM\_DATE ||--o{ FACT\_ORDERS : dates

&#x20;   DIM\_DATE ||--o{ FACT\_ORDER\_ITEMS : dates



&#x20;   DIM\_PRODUCT ||--o{ FACT\_ORDER\_ITEMS : contains

&#x20;   DIM\_CATEGORY ||--o{ DIM\_PRODUCT : classifies



&#x20;   FACT\_ORDERS ||--o{ FACT\_ORDER\_ITEMS : contains

&#x20;   FACT\_ORDERS ||--o{ FACT\_PAYMENTS : receives

