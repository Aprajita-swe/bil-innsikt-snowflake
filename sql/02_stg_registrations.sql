-- Cleans the raw data: real dates, and names instead of SSB codes
-- Code meanings: https://data.ssb.no/api/pxwebapi/v2/tables/14020/metadata?lang=en

CREATE OR REPLACE VIEW BIL_INNSIKT.STAGING.STG_REGISTRATIONS AS
SELECT
  TO_DATE(REPLACE(month_code, 'M', '-') || '-01', 'YYYY-MM-DD') AS month,
  CASE registration_type
    WHEN 'N' THEN 'New'
    WHEN 'B' THEN 'Used import'
  END AS registration_type,
  CASE fuel_code
    WHEN '19' THEN 'Electric'
    WHEN '20' THEN 'Fossil'
    WHEN '21' THEN 'Hybrid'
    WHEN '6'  THEN 'Other'
  END AS fuel_type,
  value AS registrations
FROM BIL_INNSIKT.RAW.SSB_14020_FIRST_REG;