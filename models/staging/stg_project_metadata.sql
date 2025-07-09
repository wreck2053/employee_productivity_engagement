-- models/staging/project_metadata.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'project_metadata') }}
),

renamed as (
    select
        upper(project_code) as project_code,
        project_name,
        client_name
    from source
)

select * from renamed
