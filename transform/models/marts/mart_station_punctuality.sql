with stop_delays as (
    select * from {{ ref('int_stop_delays') }}
    -- French-speaking Switzerland, bilingual cantons FR and VS included.
    -- No filter on REAL here: cancelled stops have no actual time but must be counted.
    where canton_code in ('VD', 'NE', 'GE', 'JU', 'FR', 'VS')
),

station_counts as (
    select
        stop_id,
        stop_name,
        canton_code,
        -- arrival_delay_seconds is only filled for measured (REAL) arrivals.
        count(*) filter (where arrival_delay_seconds is not null) as measured_arrivals,
        count(*) filter (where is_late_arrival)                  as late_arrivals,
        -- avg and quantile_cont ignore nulls, so only measured arrivals count.
        avg(arrival_delay_seconds)                               as avg_delay_seconds,
        quantile_cont(arrival_delay_seconds, 0.9)                as p90_delay_seconds,
        count(*) filter (where is_cancelled)                     as cancelled_stops,
        count(*)                                                 as all_stops,
        -- Period covered by the station's data: the dashboard reads it from here,
        -- so the period shown always matches the figures.
        min(operating_date)                                      as first_operating_date,
        max(operating_date)                                      as last_operating_date
    from stop_delays
    group by stop_id, stop_name, canton_code
)

select
    stop_id,
    stop_name,
    canton_code,
    measured_arrivals,
    late_arrivals,
    -- nullif avoids a division by zero for stations with no measured arrival.
    late_arrivals / nullif(measured_arrivals, 0) as late_share,
    avg_delay_seconds,
    p90_delay_seconds,
    cancelled_stops,
    all_stops,
    -- Share of all stops (measured or not) that were cancelled.
    cancelled_stops / all_stops as cancelled_share,
    first_operating_date,
    last_operating_date,
    -- With few measured arrivals, one late train swings late_share a lot, so the
    -- dashboard only ranks stations with enough data. Small stations are kept,
    -- not deleted: the table stays complete (a station missing from it would look
    -- like an error), they can still be shown on a map or in a search, and they
    -- will cross the threshold as more days are collected.
    measured_arrivals >= 50 as has_enough_data
from station_counts
