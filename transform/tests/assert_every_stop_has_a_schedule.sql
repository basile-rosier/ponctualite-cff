-- A stop must have a scheduled arrival, a scheduled departure, or both.
select *
from {{ ref('stg_sbb__ist_daten') }}
where scheduled_arrival_at is null
  and scheduled_departure_at is null