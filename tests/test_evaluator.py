"""Offline tests proving per-tenant isolation via the in-memory evaluator.

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from pg_rls.evaluator import Policy, RLSEvaluator, WriteViolation
from pg_rls.evaluator import tenant_policy as _tenant_policy


def test_no_setting_hides_all_rows(documents: RLSEvaluator) -> None:
    assert documents.select() == []


def test_tenant_sees_only_its_rows(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "acme")
    titles = {r["title"] for r in documents.select()}
    assert titles == {"Acme roadmap", "Acme invoices"}


def test_other_tenant_rows_are_invisible(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "acme")
    tenants = {r["tenant_id"] for r in documents.select()}
    assert tenants == {"acme"}


def test_switching_tenant_changes_visibility(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "globex")
    assert [r["title"] for r in documents.select()] == ["Globex strategy"]
    documents.set_setting("app.current_tenant", "initech")
    assert [r["title"] for r in documents.select()] == ["Initech memo"]


def test_unknown_tenant_sees_nothing(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "does-not-exist")
    assert documents.select() == []


def test_len_reflects_visible_rows(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "acme")
    assert len(documents) == 2


def test_iter_yields_only_visible_rows(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "initech")
    assert [r["id"] for r in documents] == [4]


def test_insert_for_current_tenant_succeeds(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "acme")
    documents.insert({"id": 9, "tenant_id": "acme", "title": "New"})
    assert len(documents) == 3


def test_insert_for_other_tenant_is_blocked(documents: RLSEvaluator) -> None:
    documents.set_setting("app.current_tenant", "acme")
    with pytest.raises(WriteViolation):
        documents.insert({"id": 9, "tenant_id": "globex", "title": "Sneaky"})


def test_insert_without_tenant_is_blocked(documents: RLSEvaluator) -> None:
    with pytest.raises(WriteViolation):
        documents.insert({"id": 9, "tenant_id": "acme", "title": "No setting"})


def test_rls_with_no_policy_hides_everything() -> None:
    evaluator = RLSEvaluator().seed([{"id": 1, "tenant_id": "acme"}])
    evaluator.set_setting("app.current_tenant", "acme")
    assert evaluator.select() == []


def test_seed_bypasses_write_policy(documents: RLSEvaluator) -> None:
    # Seeding models a privileged migration: it does not enforce WITH CHECK.
    documents.seed([{"id": 99, "tenant_id": "wayne", "title": "Seeded"}])
    documents.set_setting("app.current_tenant", "wayne")
    assert [r["id"] for r in documents.select()] == [99]


def test_custom_column_and_setting() -> None:
    policy = _tenant_policy(column="org", setting="app.org")
    evaluator = RLSEvaluator().add_policy(policy)
    evaluator.seed([{"id": 1, "org": "a"}, {"id": 2, "org": "b"}])
    evaluator.set_setting("app.org", "b")
    assert [r["id"] for r in evaluator.select()] == [2]


def test_permissive_policies_combine_with_or() -> None:
    evaluator = RLSEvaluator()
    evaluator.add_policy(_tenant_policy())
    evaluator.add_policy(Policy(name="admin", using=lambda row, s: s.get("app.role") == "admin"))
    evaluator.seed([{"id": 1, "tenant_id": "acme"}, {"id": 2, "tenant_id": "globex"}])
    evaluator.set_setting("app.current_tenant", "acme")
    evaluator.set_setting("app.role", "admin")
    # admin policy makes every row visible regardless of tenant.
    assert {r["id"] for r in evaluator.select()} == {1, 2}
