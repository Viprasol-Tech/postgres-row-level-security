"""Tests for the SET LOCAL tenant helper using a fake connection (no real DB).

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from typing import Any

import pytest

from pg_rls.tenant import set_local_tenant


class FakeCursor:
    def __init__(self, log: list[tuple[str, Any]]) -> None:
        self._log = log

    def execute(self, query: str, params: Any = None) -> None:
        self._log.append((query, params))

    def __enter__(self) -> FakeCursor:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


class FakeConnection:
    def __init__(self) -> None:
        self.executed: list[tuple[str, Any]] = []

    def cursor(self) -> FakeCursor:
        return FakeCursor(self.executed)


def test_set_local_tenant_binds_setting_and_tenant_as_params() -> None:
    conn = FakeConnection()
    set_local_tenant(conn, "acme")
    assert len(conn.executed) == 1
    query, params = conn.executed[0]
    # SET LOCAL is a utility statement and cannot take bound parameters;
    # set_config(..., is_local => true) is the equivalent that can.
    assert query == "SELECT set_config(%s, %s, true)"
    assert params == ("app.current_tenant", "acme")


def test_set_local_tenant_custom_setting() -> None:
    conn = FakeConnection()
    set_local_tenant(conn, "globex", setting="app.org_id")
    _, params = conn.executed[0]
    assert params == ("app.org_id", "globex")


def test_set_local_tenant_rejects_unsafe_setting() -> None:
    conn = FakeConnection()
    with pytest.raises(ValueError, match="unsafe setting"):
        set_local_tenant(conn, "acme", setting="app.tenant; DROP TABLE documents")
    assert conn.executed == []
