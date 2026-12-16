-- Contract with the source: an_versp_sek is our arrival delay with the opposite sign.
-- Rows more than 12 hours apart are the midnight date error, fixed in staging only.
-- Warn only: if SBB change how they compute it, we want to know, not to block the build.
{{ config(severity = 'warn') }}

select *
from {{ ref('int_stop_delays') }}
where actual_arrival_status = 'REAL'
  and raw_arrival_delay_seconds <> -arrival_delay_seconds
  and abs(raw_arrival_delay_seconds + arrival_delay_seconds) <= 12 * 60 * 60
