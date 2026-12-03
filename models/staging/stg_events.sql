select
    id              as event_id,
    user_id,
    session_id,
    sequence_number,
    event_type,
    traffic_source,
    browser,
    created_at      as event_at
from {{ source('thelook', 'events') }}
