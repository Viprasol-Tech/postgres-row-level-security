-- Row-Level Security policies for per-tenant isolation on `documents`.
-- Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).

-- 1. Enable RLS. Without a matching policy, the table returns zero rows.
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;

-- 2. FORCE applies RLS even to the table owner, so a misconfigured app role
--    cannot accidentally read across tenants. Critical for true isolation.
ALTER TABLE documents FORCE ROW LEVEL SECURITY;

-- 3. The isolation policy. `current_setting('app.current_tenant', true)` reads
--    the per-transaction tenant set via `SET LOCAL`; the `true` makes a missing
--    setting return NULL (and thus match no rows) instead of erroring.
DROP POLICY IF EXISTS tenant_isolation ON documents;

CREATE POLICY tenant_isolation ON documents
    USING (tenant_id = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_id = current_setting('app.current_tenant', true));

-- 4. Least-privilege application role. The app connects as `app_user`, never as
--    a superuser or the table owner (both of which can bypass RLS unless FORCEd).
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_user') THEN
        CREATE ROLE app_user LOGIN;
    END IF;
END
$$;

GRANT SELECT, INSERT, UPDATE, DELETE ON documents TO app_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;
