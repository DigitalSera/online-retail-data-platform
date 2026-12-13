SELECT
    oi.order_item_id,
    oi.order_id,
    MD5(CAST(oi.order_id AS TEXT)) AS order_key,
    p.product_key,
    c.customer_key,
    d.date_key,

    oi.quantity,
    oi.unit_price,
    oi.discount_pct,

    oi.quantity * oi.unit_price AS gross_amount,

    CASE
        WHEN oi.discount_pct BETWEEN 0 AND 100
        THEN oi.quantity * oi.unit_price
             * (1 - oi.discount_pct / 100.0)
        ELSE oi.quantity * oi.unit_price
    END AS net_amount,

    oi.created_at,
    oi.updated_at

FROM {{ ref('stg_order_items') }} oi

LEFT JOIN {{ ref('dim_product') }} p
    ON oi.product_id = p.product_id

LEFT JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id

LEFT JOIN {{ ref('dim_customer') }} c
    ON o.customer_id = c.customer_id

LEFT JOIN {{ ref('dim_date') }} d
    ON o.order_date::DATE = d.full_date