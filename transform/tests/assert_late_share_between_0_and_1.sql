-- late_share is a share of arrivals: it must stay between 0 and 1.
select *
from {{ ref('mart_station_punctuality') }}
where late_share < 0
   or late_share > 1
