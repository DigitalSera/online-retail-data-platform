SELECT
    p.product_id,

    MD5(CAST(p.product_id AS TEXT)) AS product_key,

    p.category_id,
    p.sku,
    p.product_name,

    p.unit_price,
    p.cost_price,

    CASE
        WHEN p.cost_price IS NOT NULL
        THEN p.unit_price - p.cost_price
        ELSE NULL
    END AS gross_profit_per_unit,

    CASE
        WHEN p.cost_price IS NOT NULL
             AND p.unit_price > 0
        THEN
            ROUND(
                ((p.unit_price - p.cost_price) / p.unit_price) * 100,
                2
            )
        ELSE NULL
    END AS gross_margin_percentage,

    p.is_active,

    p.created_at,
    p.updated_at

FROM {{ ref('stg_products') }} p