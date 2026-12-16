with source as (
    select * from {{ source('didok', 'stops') }}
),

renamed as (
    select
        number                as stop_id,
        designationofficial   as stop_name,
        cantonabbreviation    as canton_code,
        cantonname            as canton_name,
        municipalityname      as municipality_name
        -- geopos (GPS coordinates) left out for now

    from source
)

select * from renamed
