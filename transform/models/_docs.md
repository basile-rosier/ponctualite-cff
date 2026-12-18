{% docs operating_date %}
Operating day of the train (a train running after midnight keeps the day it started).
{% enddocs %}

{% docs journey_id %}
Identifier of the train journey on its operating day.
{% enddocs %}

{% docs stop_id %}
Stop number (BPUIC), the key to join with the DiDok stop reference.
{% enddocs %}

{% docs stop_name %}
Name of the stop, as given in the SBB actual data.
{% enddocs %}

{% docs line_name %}
Name of the line, e.g. IC1 or S30. Trains without a line number repeat their
category here (e.g. EC). Not unique across Switzerland: S30 exists both in
French-speaking Switzerland and in Ticino.
{% enddocs %}

{% docs train_category %}
Category of the train, e.g. IC, IR, RE or S.
{% enddocs %}

{% docs operator_code %}
Abbreviation of the train operator.
{% enddocs %}

{% docs scheduled_arrival_at %}
Scheduled arrival time at the stop. Null at the first stop of a journey.
{% enddocs %}

{% docs actual_arrival_at %}
Actual (or forecast) arrival time at the stop; see actual_arrival_status.
Corrected for the midnight error: when the source records it more than
12 hours before the scheduled time, it was stored one day too early and is
shifted forward by one day.
{% enddocs %}

{% docs actual_arrival_status %}
Quality of actual_arrival_at: REAL (measured), PROGNOSE (forecast) or
UNBEKANNT (unknown). Only REAL values measure punctuality.
{% enddocs %}

{% docs raw_arrival_delay_seconds %}
Arrival delay from the source (an_versp_sek), with the opposite sign
(scheduled minus actual) and still carrying the midnight date error.
Do not use it: use arrival_delay_seconds in int_stop_delays instead.
{% enddocs %}

{% docs scheduled_departure_at %}
Scheduled departure time from the stop. Null at the last stop of a journey.
{% enddocs %}

{% docs actual_departure_at %}
Actual (or forecast) departure time from the stop; see actual_departure_status.
Corrected for the midnight error, like actual_arrival_at.
{% enddocs %}

{% docs actual_departure_status %}
Quality of actual_departure_at: REAL (measured), PROGNOSE (forecast) or
UNBEKANNT (unknown). Only REAL values measure punctuality.
{% enddocs %}

{% docs is_cancelled %}
True if the train does not run at this stop (cancelled stop).
{% enddocs %}

{% docs is_pass_through %}
True if the train passes the stop without stopping.
{% enddocs %}

{% docs is_additional_train %}
True if the train is an additional train, not in the regular timetable.
{% enddocs %}

{% docs source_file %}
Raw Parquet file the row was read from (one file per operating day).
{% enddocs %}
