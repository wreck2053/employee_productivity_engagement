-- models/marts/fct_employee_productivity.sql

with project_hours as (
    select *
    from {{ ref('int_timesheets') }}
),

employees as (
    select *
    from {{ ref('stg_employees') }}
),

projects as (
    select *
    from {{ ref('stg_project_metadata') }}
),

sentiment_raw as (
    select *
    from {{ source('employee_productivity_engagement', 'int_employee_sentiment') }}
),

ranked_sentiment as (
    select
        employee_id,
        review_period,
        performance_score,
        sentiment_label,
        row_number() over (partition by employee_id order by review_period desc) as recency_rank
    from sentiment_raw
),

latest_sentiment as (
    select *
    from ranked_sentiment
    where recency_rank = 1
),

enriched as (
    select
        ph.project_code,
        pm.project_name,
        pm.client_name,
        ph.employee_id,
        e.department,
        e.role,
        ph.log_date,
        ph.total_hours,

        -- Sentiment enrichment
        ls.performance_score,
        ls.sentiment_label,

        -- Score fields for Power BI
        case
            when ls.performance_score >= 4 then 'Excellent'
            when ls.performance_score >= 3 then 'Good'
            when ls.performance_score >= 2 then 'Fair'
            else 'Poor'
        end as performance_band
    from project_hours ph
    left join employees e on ph.employee_id = e.employee_id
    left join projects pm on ph.project_code = pm.project_code
    left join latest_sentiment ls on ph.employee_id = ls.employee_id
)

select * from enriched
