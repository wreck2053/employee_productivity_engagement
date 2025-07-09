-- models/intermediate/int_attendance_summary.sql

with attendance as (
    select *
    from {{ ref('stg_attendance') }}
),

attendance_counts as (
    select
        employee_id,
        count(*) as total_days,
        count_if(attendance_status = 'present') as present_days,
        count_if(attendance_status = 'absent') as absent_days
    from attendance
    group by employee_id
),

attendance_rates as (
    select
        *,
        present_days * 1.0 / nullif(total_days, 0) as presence_rate
    from attendance_counts
)

select * from attendance_rates
