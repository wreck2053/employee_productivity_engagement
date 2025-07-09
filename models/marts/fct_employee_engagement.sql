-- models/marts/fct_employee_engagement.sql

with scores as (
    select *
    from {{ ref('int_engagement_scores') }}
),

employees as (
    select *
    from {{ ref('stg_employees') }}
)

select
    s.employee_id,
    e.name,
    e.department,
    e.role,
    s.survey_date,
    s.survey_month,
    s.engagement_score
from scores s
left join employees e on s.employee_id = e.employee_id
