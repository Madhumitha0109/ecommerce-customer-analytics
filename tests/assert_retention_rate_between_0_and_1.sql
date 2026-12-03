-- Fails if any retention rate is outside 0..1 (would mean a join or cohort bug).
select *
from {{ ref('cohort_retention') }}
where retention_rate < 0 or retention_rate > 1
