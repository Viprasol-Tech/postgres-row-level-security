"""Shared fixtures for the offline RLS test-suite.

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from pg_rls.evaluator import RLSEvaluator
from pg_rls.evaluator import tenant_policy as _tenant_policy


@pytest.fixture
def documents() -> RLSEvaluator:
    """An evaluator seeded with rows from three tenants under the isolation policy."""
    evaluator = RLSEvaluator().add_policy(_tenant_policy())
    evaluator.seed(
        [
            {"id": 1, "tenant_id": "acme", "title": "Acme roadmap"},
            {"id": 2, "tenant_id": "acme", "title": "Acme invoices"},
            {"id": 3, "tenant_id": "globex", "title": "Globex strategy"},
            {"id": 4, "tenant_id": "initech", "title": "Initech memo"},
        ]
    )
    return evaluator
