-- A train cannot arrive more than 10 minutes early.
-- Such a row is always a data error (e.g. an actual time recorded on the wrong day).
select *
from {{ ref('int_stop_delays') }}
where arrival_delay_seconds < -10 * 60
