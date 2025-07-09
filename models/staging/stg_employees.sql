-- models/staging/stg_employees.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'employees') }}
),

renamed as (
    select
        employee_id,
        initcap(name) as name,
        department,
        role
    from source
)

select * from renamed
