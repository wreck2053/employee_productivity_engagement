-- models/intermediate/int_engagement_scores.sql

with surveys as (
    select *
    from {{ ref('stg_surveys') }}
),

engagement as (
    select
        employee_id,
        survey_date,
        date_trunc('month', survey_date) as survey_month,
        engagement_score
    from surveys
)

select * from engagement
