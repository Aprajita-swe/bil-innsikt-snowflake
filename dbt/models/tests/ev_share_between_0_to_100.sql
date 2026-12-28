-- Finds months where the EV share is impossible. No rows = test passed.
SELECT *
FROM {{ ref('ev_share_monthly') }}
WHERE ev_share_pct < 0 OR ev_share_pct > 100


