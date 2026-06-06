-- Schema for the multi-tenant RLS demo.
-- Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).

CREATE TABLE IF NOT EXISTS documents (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id   text  NOT NULL,
    title       text  NOT NULL,
    body        text  NOT NULL DEFAULT '',
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- Index the tenant discriminator: RLS predicates filter on it for every query.
CREATE INDEX IF NOT EXISTS documents_tenant_id_idx ON documents (tenant_id);
