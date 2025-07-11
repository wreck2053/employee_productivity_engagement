-- models/intermediate/int_employee_clustering.sql

with attendance as (
    select employee_id, presence_rate
    from {{ ref('int_attendance') }}
),

engagement as (
    select employee_id, avg(engagement_score) as engagement_score
    from {{ ref('int_surveys') }}
    group by employee_id
),

sentiment_raw as (
    select *
    from {{ source('employee_productivity_engagement', 'int_employee_sentiment') }}
),

scored_sentiment as (
    select
        employee_id,
        review_period,
        performance_score,
        review_notes,
        sentiment_label,
        sentiment_confidence,

        case
            when sentiment_label = 'POSITIVE' then 1
            when sentiment_label = 'NEGATIVE' then -1
            else 0
        end as sentiment_score
    from sentiment_raw
),

ranked_reviews as (
    select *,
        row_number() over (partition by employee_id order by review_period desc) as recency_rank
    from scored_sentiment
),

latest_two_reviews as (
    select *
    from ranked_reviews
    where recency_rank <= 2
),

aggregated_sentiment as (
    select
        employee_id,
        avg(performance_score) as avg_performance_score,
        avg(sentiment_score) as avg_sentiment_score
    from latest_two_reviews
    group by employee_id
),

productivity as (
    select employee_id, avg(total_hours) as avg_total_hours
    from {{ ref('int_timesheets') }}
    group by employee_id
)

select
    s.employee_id,
    s.avg_performance_score,
    s.avg_sentiment_score,
    e.engagement_score,
    a.presence_rate,
    p.avg_total_hours
from aggregated_sentiment s
left join engagement e on s.employee_id = e.employee_id
left join attendance a on s.employee_id = a.employee_id
left join productivity p on s.employee_id = p.employee_id
