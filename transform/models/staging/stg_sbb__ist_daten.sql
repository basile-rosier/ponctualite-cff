with source as (
    select * from {{ source('sbb', 'ist_daten') }}
),

renamed as (
    select
        betriebstag                       as operating_date,
        fahrt_bezeichner                  as journey_id,
        cast(ankunftszeit as timestamp)   as scheduled_arrival_at,
        haltestellen_name                 as stop_name,
        linien_text                       as line_name,
        cast(an_prognose as timestamp)    as actual_arrival_at,
        an_prognose_status                as actual_arrival_status,
        cast(an_versp_sek as integer)     as raw_arrival_delay_seconds,
        cast(abfahrtszeit as timestamp)   as scheduled_departure_at,
        cast(ab_prognose as timestamp)    as actual_departure_at,
        ab_prognose_status                as actual_departure_status,
        cast(bpuic as bigint)             as stop_id,
        betreiber_abk                     as operator_code,
        verkehrsmittel_text               as train_category,
        faellt_aus_tf                     as is_cancelled,
        durchfahrt_tf                     as is_pass_through,
        zusatzfahrt_tf                    as is_additional_train,
        filename                          as source_file

    from source
)

select * from renamed