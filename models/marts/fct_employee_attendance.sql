-- models/marts/fct_employee_attendance.sql

with attendance as (
    select *
    from {{ ref('int_attendance_summary') }}
),

employees as (
    select *
    from {{ ref('stg_employees') }}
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
),

enriched as (
    select
        a.employee_id,
        e.name,
        e.department,
        e.role,
        mra.project_code,
        p.project_name,
        p.client_name,
        a.total_days,
        a.present_days,
        a.absent_days,
        a.presence_rate
    from attendance a
    left join employees e on a.employee_id = e.employee_id
    left join most_recent_assignment mra on a.employee_id = mra.employee_id
    left join projects p on mra.project_code = p.project_code
)

select * from enriched
