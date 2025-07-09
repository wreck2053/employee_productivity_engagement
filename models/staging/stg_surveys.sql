-- models/staging/stg_surveys.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'surveys') }}
),

renamed as (
    select
        employee_id,
        cast(survey_date as date) as survey_date,
        cast(engagement_score as integer) as engagement_score,
        feedback_text
    from source
)

select * from renamed
