-- Delays over 3 hours are rare but real (e.g. international night trains),
-- so this only warns: worth a look, but it must not block the build.
{{ config(severity = 'warn') }}

select *
from {{ ref('int_stop_delays') }}
where arrival_delay_seconds > 3 * 60 * 60
