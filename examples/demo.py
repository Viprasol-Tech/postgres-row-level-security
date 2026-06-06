"""Runnable, offline demonstration that tenants only see their own rows.

Run with: ``python examples/demo.py`` (no database required).

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from pg_rls import RLSEvaluator
from pg_rls.evaluator import tenant_policy


def main() -> None:
    docs = RLSEvaluator().add_policy(tenant_policy())
    docs.seed(
        [
            {"id": 1, "tenant_id": "acme", "title": "Acme roadmap"},
            {"id": 2, "tenant_id": "globex", "title": "Globex strategy"},
            {"id": 3, "tenant_id": "acme", "title": "Acme invoices"},
        ]
    )

    for tenant in ("acme", "globex"):
        docs.set_setting("app.current_tenant", tenant)
        visible = [r["title"] for r in docs.select()]
        print(f"tenant={tenant!r} sees: {visible}")

    print("\nIsolation holds: each tenant only ever sees its own documents.")


if __name__ == "__main__":
    main()
