-- models/staging/stg_performance_reviews.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'performance_reviews') }}
),

renamed as (
    select
        employee_id,
        upper(review_period) as review_period,
        cast(performance_score as integer) as performance_score,
        review_notes
    from source
)

select * from renamed
