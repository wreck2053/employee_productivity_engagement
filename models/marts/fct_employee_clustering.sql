-- models/marts/fct_employee_clustering.sql

with employees as (
    select 
        employee_id, 
        name, 
        department, 
        role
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
    select project_code, client_name
    from {{ ref('stg_project_metadata') }}
),

metrics as (
    select *
    from {{ ref('int_employee_clustering') }}
),

combined as (
    select
        m.employee_id,
        emp.name as employee_name,
        emp.department,
        emp.role,
        prj.client_name,

        -- Metrics from int_employee_clustering
        m.avg_performance_score,
        m.avg_sentiment_score,
        m.engagement_score,
        m.presence_rate,
        m.avg_total_hours,

        -- Cluster info
        m.cluster,
        m.cluster_name,
        m.pca1,
        m.pca2,

        -- Flags
        case
            when m.avg_performance_score >= 4 and m.engagement_score >= 4 then 'Yes'
            else 'No'
        end as appraisal_flag,

        case
            when m.avg_performance_score < 2 and m.engagement_score < 3 and m.presence_rate < 0.75 then 'Yes'
            else 'No'
        end as firing_risk_flag

    from metrics m
    left join employees emp on m.employee_id = emp.employee_id
    left join most_recent_assignment mra on m.employee_id = mra.employee_id
    left join projects prj on mra.project_code = prj.project_code
)

select * from combined
