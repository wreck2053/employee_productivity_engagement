-- models/intermediate/int_project_hours.sql

with timesheets as (
    select *
    from {{ ref('stg_timesheets') }}
),

project_hours as (
    select
        project_code,
        employee_id,
        log_date,
        sum(hours_logged) as total_hours
    from timesheets
    group by project_code, employee_id, log_date
)

select * from project_hours
