"""Postgres Row-Level Security — real policies and an offline isolation evaluator.

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from pg_rls.evaluator import Policy, RLSEvaluator, Row
from pg_rls.tenant import TenantContext, set_local_tenant

__all__ = [
    "Policy",
    "RLSEvaluator",
    "Row",
    "TenantContext",
    "__version__",
    "set_local_tenant",
]

__version__ = "0.1.0"
