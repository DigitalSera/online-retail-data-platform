{{ config(
    materialized='incremental',
    unique_key='order_id'
) }}

SELECT
    o.order_id,
    MD5(CAST(o.order_id AS TEXT)) AS order_key,
    c.customer_key,
    d.date_key,
    o.shipping_address_id,
    o.order_date,
    o.status,
    o.total_amount,
    o.created_at,
    o.updated_at

FROM {{ ref('stg_orders') }} o

LEFT JOIN {{ ref('dim_customer') }} c
    ON o.customer_id = c.customer_id

LEFT JOIN {{ ref('dim_date') }} d
    ON o.order_date::DATE = d.full_date

{% if is_incremental() %}
WHERE o.updated_at >= (
    SELECT COALESCE(
        MAX(updated_at),
        '1900-01-01'::TIMESTAMPTZ
    ) - INTERVAL '7 days'
    FROM {{ this }}
)
{% endif %}