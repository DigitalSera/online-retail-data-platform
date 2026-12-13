WITH date_bounds AS (
    SELECT
        MIN(order_date::DATE) AS min_date,
        MAX(order_date::DATE) AS max_date

    FROM {{ ref('stg_orders') }}
),

date_series AS (
    SELECT
        GENERATE_SERIES(
            min_date,
            max_date,
            INTERVAL '1 day'
        )::DATE AS date_day

    FROM date_bounds
)

SELECT
    TO_CHAR(date_day, 'YYYYMMDD')::INTEGER AS date_key,

    date_day AS full_date,

    EXTRACT(YEAR FROM date_day)::INTEGER AS year,

    EXTRACT(QUARTER FROM date_day)::INTEGER AS quarter,

    EXTRACT(MONTH FROM date_day)::INTEGER AS month,

    TO_CHAR(date_day, 'Month') AS month_name,

    EXTRACT(WEEK FROM date_day)::INTEGER AS week_of_year,

    EXTRACT(DAY FROM date_day)::INTEGER AS day_of_month,

    EXTRACT(ISODOW FROM date_day)::INTEGER AS day_of_week,

    TO_CHAR(date_day, 'Day') AS day_name,

    CASE
        WHEN EXTRACT(ISODOW FROM date_day) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend,

    DATE_TRUNC('month', date_day)::DATE AS month_start_date

FROM date_series