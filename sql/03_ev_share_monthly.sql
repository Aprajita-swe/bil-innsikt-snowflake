-- Monthly number and share of new electric cars

CREATE OR REPLACE TABLE BIL_INNSIKT.MARTS.EV_SHARE_MONTHLY AS
SELECT
  month,
  SUM(IFF(fuel_type = 'Electric', registrations, 0)) AS new_electric,
  SUM(registrations) AS new_total,
  ROUND(100 * SUM(IFF(fuel_type = 'Electric', registrations, 0))
        / NULLIF(SUM(registrations), 0), 1) AS ev_share_pct
FROM BIL_INNSIKT.STAGING.STG_REGISTRATIONS
WHERE registration_type = 'New'
GROUP BY month;