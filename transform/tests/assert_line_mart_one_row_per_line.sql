-- Grain of mart_line_punctuality: one row per (train_category, line_name) pair.
-- Returns the pairs present more than once.
select
    train_category,
    line_name,
    count(*) as nb_rows
from {{ ref('mart_line_punctuality') }}
group by train_category, line_name
having count(*) > 1
