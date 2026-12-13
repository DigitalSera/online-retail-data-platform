SELECT
    category_id,

    MD5(CAST(category_id AS TEXT)) AS category_key,

    category_name,
    description,

    created_at,
    updated_at

FROM {{ ref('stg_categories') }}