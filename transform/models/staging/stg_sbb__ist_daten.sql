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
),

-- Some actual times are recorded one day too early: on 2026-12-13, a night IC2
-- running around midnight had actual times on the 12th or 13th while scheduled
-- times were on the 13th or 14th, giving delays of about -24 hours.
-- No train arrives 12 hours early, so an actual time more than 12 hours before
-- the scheduled time is shifted forward by one day.
fixed_dates as (
    select
        * replace (
            case when date_diff('second', scheduled_arrival_at, actual_arrival_at) < -12 * 60 * 60
                then actual_arrival_at + interval 1 day
                else actual_arrival_at
            end as actual_arrival_at,
            case when date_diff('second', scheduled_departure_at, actual_departure_at) < -12 * 60 * 60
                then actual_departure_at + interval 1 day
                else actual_departure_at
            end as actual_departure_at
        )
    from renamed
)

select * from fixed_dates