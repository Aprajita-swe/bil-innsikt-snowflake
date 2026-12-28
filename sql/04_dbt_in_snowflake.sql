-- Runs the dbt project inside Snowflake, with the files from GitHub.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE COMPUTE_WH;

-- 1. Allow Snowflake to read from my GitHub account
CREATE API INTEGRATION IF NOT EXISTS GITHUB_API
  API_PROVIDER = git_https_api
  API_ALLOWED_PREFIXES = ('https://github.com/Aprajita-swe')
  ENABLED = TRUE;

-- 2. Connect the repository and get the newest files
CREATE GIT REPOSITORY IF NOT EXISTS BIL_INNSIKT.DBT_DEV.BIL_INNSIKT_REPO
  API_INTEGRATION = GITHUB_API
  ORIGIN = 'https://github.com/Aprajita-swe/bil-innsikt-snowflake.git';

ALTER GIT REPOSITORY BIL_INNSIKT.DBT_DEV.BIL_INNSIKT_REPO FETCH;

-- 3. Create the dbt project. The version is pinned, because the
--    default version did not understand "arguments:" in schema.yml
CREATE OR REPLACE DBT PROJECT BIL_INNSIKT.DBT_DEV.BIL_INNSIKT_DBT
  FROM '@BIL_INNSIKT.DBT_DEV.BIL_INNSIKT_REPO/branches/dev/dbt'
  DBT_VERSION = '1.12.3'
  DEFAULT_TARGET = 'dev';

-- 4. Build the models and run the tests
EXECUTE DBT PROJECT BIL_INNSIKT.DBT_DEV.BIL_INNSIKT_DBT
  ARGS = 'build';
