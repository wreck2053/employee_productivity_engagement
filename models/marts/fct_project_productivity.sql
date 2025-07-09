-- models/marts/fct_project_productivity.sql

with project_hours as (
    select *
    from {{ ref('int_project_hours') }}
),

employees as (
    select *
    from {{ ref('stg_employees') }}
),

projects as (
    select *
    from {{ ref('stg_project_metadata') }}
)

select
    ph.project_code,
    pm.project_name,
    pm.client_name,
    ph.employee_id,
    e.department,
    e.role,
    ph.log_date,
    ph.total_hours
from project_hours ph
left join employees e on ph.employee_id = e.employee_id
left join projects pm on ph.project_code = pm.project_code
