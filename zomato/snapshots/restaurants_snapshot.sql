{% snapshot restaurants_snapshot %}

{{ config(
    target_schema='SNAPSHOTS',
    unique_key='restaurant_id',
    strategy='check',
    check_cols=[
        'restaurant_name',
        'city',
        'cuisine',
        'rating',
        'rating_count',
        'cost_for_two'
    ]
) }}

SELECT *

FROM {{ ref('stg_restaurants') }}

{% endsnapshot %}