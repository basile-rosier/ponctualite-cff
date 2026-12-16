-- Can we use the source's ready-made delay (an_versp_sek, raw_arrival_delay_seconds)
-- instead of our own arrival_delay_seconds? Measured arrivals (REAL) only.
-- Note: a zero delay counts both as equal and as opposite (0 = -0).
select
    count(*) as nb_rows,
    count(*) filter (where raw_arrival_delay_seconds = arrival_delay_seconds)  as nb_equal,
    count(*) filter (where raw_arrival_delay_seconds = -arrival_delay_seconds) as nb_opposite,
    count(*) filter (
        where raw_arrival_delay_seconds <> arrival_delay_seconds
          and raw_arrival_delay_seconds <> -arrival_delay_seconds
    ) as nb_other,
    avg(abs(raw_arrival_delay_seconds - arrival_delay_seconds)) filter (
        where raw_arrival_delay_seconds <> arrival_delay_seconds
          and raw_arrival_delay_seconds <> -arrival_delay_seconds
    ) as avg_gap_other_seconds,
    max(abs(raw_arrival_delay_seconds - arrival_delay_seconds)) filter (
        where raw_arrival_delay_seconds <> arrival_delay_seconds
          and raw_arrival_delay_seconds <> -arrival_delay_seconds
    ) as max_gap_other_seconds
from {{ ref('int_stop_delays') }}
where actual_arrival_status = 'REAL'
