-- The canton join must not add or drop rows: both counts must be equal.
select
    (select count(*) from {{ ref('stg_sbb__ist_daten') }} where not is_pass_through) as nb_rows_before_join,
    (select count(*) from {{ ref('int_stop_delays') }})                              as nb_rows_after_join,
    (select count(*) from {{ ref('int_stop_delays') }} where canton_code is null)    as nb_rows_without_canton
