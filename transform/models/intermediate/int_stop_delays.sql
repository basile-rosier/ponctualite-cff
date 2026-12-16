with stops as (
    select * from {{ ref('stg_sbb__ist_daten') }}
    -- A train that does not stop has no delay at the stop.
    -- Cancelled trains are kept: they are counted separately later.
    where not is_pass_through
),

delays as (
    select
        *,
        -- Delays are only computed from measured times (status REAL).
        case when actual_arrival_status = 'REAL'
            then date_diff('second', scheduled_arrival_at, actual_arrival_at)
        end as arrival_delay_seconds,
        case when actual_departure_status = 'REAL'
            then date_diff('second', scheduled_departure_at, actual_departure_at)
        end as departure_delay_seconds
    from stops
)

select
    *,
    arrival_delay_seconds >= 180 as is_late_arrival  -- SBB threshold: 3 minutes
from delays
