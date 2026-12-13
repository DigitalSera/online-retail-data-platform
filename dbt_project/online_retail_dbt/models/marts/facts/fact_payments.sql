SELECT
    p.payment_id,
    p.order_id,
    MD5(CAST(p.order_id AS TEXT)) AS order_key,

    o.customer_id,
    c.customer_key,

    p.payment_method,
    p.payment_status,
    p.amount,
    p.transaction_ref,
    p.paid_at,

    p.created_at,
    p.updated_at

FROM {{ ref('stg_payments') }} p

LEFT JOIN {{ ref('stg_orders') }} o
    ON p.order_id = o.order_id

LEFT JOIN {{ ref('dim_customer') }} c
    ON o.customer_id = c.customer_id