-- models/staging/stg_attendance.sql

with source as (
    select * from {{ source('employee_productivity_engagement', 'attendance') }}
),

renamed as (
    select
        employee_id,
        cast(date as date) as attendance_date,
        lower(attendance_status) as attendance_status
    from source
)

select * from renamed
