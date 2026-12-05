-- OPTIONAL DBA starter: run as a privileged PostgreSQL role, not via the API.
-- Replace password / provisioning with secrets managed by your organization.
-- Demo example creates a read-only analytics role without a user credential.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'retail_analyst') THEN
        CREATE ROLE retail_analyst NOLOGIN;
    END IF;
END $$;
GRANT CONNECT ON DATABASE retail TO retail_analyst;
GRANT USAGE ON SCHEMA public TO retail_analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO retail_analyst;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO retail_analyst;
-- In production create individual LOGIN roles and GRANT retail_analyst accordingly.
