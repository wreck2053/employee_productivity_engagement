-- models/staging/stg_timesheets.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'timesheets') }}
),

renamed as (
    select
        employee_id,
        cast(date as date) as log_date,
        upper(project_code) as project_code,
        lower(task_type) as task_type,
        cast(hours_logged as float) as hours_logged
    from source
)

select * from renamed
