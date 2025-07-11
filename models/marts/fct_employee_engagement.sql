-- models/marts/fct_employee_engagement.sql

with scores as (
    select *
    from {{ ref('int_surveys') }}
),

employees as (
    select *
    from {{ ref('stg_employees') }}
),

attendance as (
    select *
    from {{ ref('int_attendance') }}
),

latest_assignment as (
    select
        pa.employee_id,
        pa.project_code,
        row_number() over (
            partition by pa.employee_id
            order by to_date(pa.end_date) desc
        ) as rn
    from {{ ref('stg_project_assignments') }} pa
),

most_recent_assignment as (
    select *
    from latest_assignment
    where rn = 1
),

projects as (
    select *
    from {{ ref('stg_project_metadata') }}
)

select
    s.employee_id,
    e.name,
    e.department,
    e.role,

    -- Engagement data
    s.survey_date,
    s.survey_month,
    s.engagement_score,

    -- Attendance data
    a.total_days,
    a.present_days,
    a.absent_days,
    a.presence_rate,

    -- Project/Client info from most recent assignment
    mra.project_code,
    p.project_name,
    p.client_name

from scores s
left join employees e on s.employee_id = e.employee_id
left join attendance a on s.employee_id = a.employee_id
left join most_recent_assignment mra on s.employee_id = mra.employee_id
left join projects p on mra.project_code = p.project_code
