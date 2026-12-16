with stop_delays as (
    select * from {{ ref('int_stop_delays') }}
    -- French-speaking Switzerland, bilingual cantons FR and VS included.
    -- No filter on REAL here: cancelled stops have no actual time but must be counted.
    where canton_code in ('VD', 'NE', 'GE', 'JU', 'FR', 'VS')
),

line_counts as (
    select
        train_category,
        line_name,
        -- Only the line's stations in French-speaking Switzerland.
        count(distinct stop_id)                                   as served_stations,
        -- arrival_delay_seconds is only filled for measured (REAL) arrivals.
        count(*) filter (where arrival_delay_seconds is not null) as measured_arrivals,
        count(*) filter (where is_late_arrival)                  as late_arrivals,
        -- avg and quantile_cont ignore nulls, so only measured arrivals count.
        avg(arrival_delay_seconds)                               as avg_delay_seconds,
        quantile_cont(arrival_delay_seconds, 0.9)                as p90_delay_seconds,
        count(*) filter (where is_cancelled)                     as cancelled_stops,
        count(*)                                                 as all_stops
    from stop_delays
    group by train_category, line_name
)

select
    train_category,
    line_name,
    served_stations,
    measured_arrivals,
    late_arrivals,
    -- nullif avoids a division by zero for lines with no measured arrival.
    late_arrivals / nullif(measured_arrivals, 0) as late_share,
    avg_delay_seconds,
    p90_delay_seconds,
    cancelled_stops,
    all_stops,
    -- Share of all stops (measured or not) that were cancelled.
    cancelled_stops / all_stops as cancelled_share,
    -- Same rule as mart_station_punctuality: lines with few measured arrivals
    -- are kept in the table but not ranked by the dashboard.
    measured_arrivals >= 50 as has_enough_data,
    -- Trains without a line number repeat their category as line_name (e.g. EC / EC):
    -- such a "line" mixes unrelated trains, so the dashboard does not rank it.
    line_name <> train_category as has_line_number
from line_counts
