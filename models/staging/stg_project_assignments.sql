-- models/staging/stg_project_assignments.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'project_assignments') }}
),

renamed as (
    select
        employee_id,
        upper(project_code) as project_code,
        cast(start_date as date) as start_date,
        cast(end_date as date) as end_date
    from source
)

select * from renamed
