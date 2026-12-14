-- monthly revenue comparison
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date)::DATE AS month,
        SUM(total_amount) AS revenue
    FROM analytics.fact_orders
    WHERE LOWER(status) NOT IN ('cancelled', 'canceled')
    GROUP BY 1
)

SELECT
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS previous_month_revenue,
    revenue - LAG(revenue) OVER (ORDER BY month) AS revenue_difference
FROM monthly_revenue
ORDER BY month;

-- Interpretation: Monthly revenue generally increased from January to October 2026, with October recording the highest revenue before a decline in November.

-- top 5 products per category
WITH product_revenue AS (
    SELECT
        c.category_name,
        p.product_name,
        SUM(oi.net_amount) AS total_revenue
    FROM analytics.fact_order_items oi
    JOIN analytics.dim_product p
        ON oi.product_key = p.product_key
    JOIN analytics.dim_category c
        ON p.category_id = c.category_id
    GROUP BY
        c.category_name,
        p.product_name
),

ranked_products AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY category_name
            ORDER BY total_revenue DESC
        ) AS product_rank
    FROM product_revenue
)

SELECT *
FROM ranked_products
WHERE product_rank <= 5
ORDER BY category_name, product_rank;

-- Interpretation: Smart Watch generated the highest revenue among the leading products across categories, followed by Blender.

-- customer lifetime value and segmentation
WITH customer_value AS (
    SELECT
        c.customer_id,
        c.full_name,
        COUNT(o.order_id) AS total_orders,
        SUM(o.total_amount) AS lifetime_value
    FROM analytics.dim_customer c
    JOIN analytics.fact_orders o
        ON c.customer_key = o.customer_key
    WHERE LOWER(o.status) NOT IN ('cancelled', 'canceled')
    GROUP BY
        c.customer_id,
        c.full_name
),

customer_tiers AS (
    SELECT
        *,
        NTILE(4) OVER (
            ORDER BY lifetime_value DESC
        ) AS customer_tier
    FROM customer_value
)

SELECT
    *,
    CASE customer_tier
        WHEN 1 THEN 'Platinum'
        WHEN 2 THEN 'Gold'
        WHEN 3 THEN 'Silver'
        ELSE 'Bronze'
    END AS tier_name
FROM customer_tiers
ORDER BY lifetime_value DESC;

-- Interpretation: Platinum customers recorded the highest average lifetime value (₦381,353.08), while Bronze customers recorded the lowest (₦77,949.48).

-- new versus returning customers by month
WITH customer_first_purchase AS (
    SELECT
        customer_key,
        MIN(DATE_TRUNC('month', order_date)) AS first_purchase_month
    FROM analytics.fact_orders
    WHERE LOWER(status) NOT IN ('cancelled', 'canceled')
    GROUP BY customer_key
),

monthly_customer_activity AS (
    SELECT DISTINCT
        DATE_TRUNC('month', o.order_date)::DATE AS month,
        o.customer_key,
        f.first_purchase_month
    FROM analytics.fact_orders o
    JOIN customer_first_purchase f
        ON o.customer_key = f.customer_key
    WHERE LOWER(o.status) NOT IN ('cancelled', 'canceled')
)

SELECT
    month,
    COUNT(*) FILTER (
        WHERE month = first_purchase_month
    ) AS new_customers,
    COUNT(*) FILTER (
        WHERE month > first_purchase_month
    ) AS returning_customers
FROM monthly_customer_activity
GROUP BY month
ORDER BY month;

-- Interpretation: Returning customer activity exceeded new customer activity from April onward, reaching its highest level in October with 101 returning customers.

-- payment success rate by payment method

SELECT
    payment_method,

    COUNT(*) AS total_payments,

    COUNT(*) FILTER (
        WHERE LOWER(payment_status) = 'successful'
    ) AS successful_payments,

    COUNT(*) FILTER (
        WHERE LOWER(payment_status) = 'failed'
    ) AS failed_payments,

    COUNT(*) FILTER (
        WHERE LOWER(payment_status) = 'pending'
    ) AS pending_payments,

    COUNT(*) FILTER (
        WHERE LOWER(payment_status) = 'refunded'
    ) AS refunded_payments,

    ROUND(
        COUNT(*) FILTER (
            WHERE LOWER(payment_status) = 'successful'
        ) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_percentage

FROM analytics.fact_payments

GROUP BY payment_method

ORDER BY success_rate_percentage DESC;

-- Interpretation: Pay on delivery recorded the highest payment success rate (79.55%), while card payments recorded the lowest (75.26%).