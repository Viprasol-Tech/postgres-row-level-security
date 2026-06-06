"""In-memory RLS policy evaluator that mirrors Postgres row-level-security semantics.

This lets per-tenant isolation be proven in tests without a live database. The
evaluator models the two policy directions Postgres enforces:

* ``USING``      — controls which existing rows are *visible* (SELECT / UPDATE / DELETE).
* ``WITH CHECK`` — controls which rows may be *written* (INSERT / UPDATE).

A policy is permissive by default: a row passes when *any* applicable policy
allows it, which matches Postgres' default ``PERMISSIVE`` combination rule.

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping
from dataclasses import dataclass, field
from typing import Any

Row = Mapping[str, Any]
"""A table row, modelled as a column-name to value mapping."""

Predicate = Callable[[Row, Mapping[str, Any]], bool]
"""A boolean check evaluated against a row and the current session settings."""


@dataclass(frozen=True, slots=True)
class Policy:
    """A single row-level-security policy mirroring ``CREATE POLICY``.

    Args:
        name: Human-readable policy name (matches the SQL policy name).
        using: Predicate gating row *visibility*. ``None`` means "always visible".
        with_check: Predicate gating row *writes*. When ``None``, the ``using``
            predicate is reused, exactly as Postgres does for ``WITH CHECK``.
    """

    name: str
    using: Predicate | None = None
    with_check: Predicate | None = None

    def visible(self, row: Row, settings: Mapping[str, Any]) -> bool:
        """Return whether ``row`` is readable under the current ``settings``."""
        return True if self.using is None else self.using(row, settings)

    def writable(self, row: Row, settings: Mapping[str, Any]) -> bool:
        """Return whether ``row`` may be written under the current ``settings``."""
        check = self.with_check if self.with_check is not None else self.using
        return True if check is None else check(row, settings)


class WriteViolation(RuntimeError):  # noqa: N818 - public name kept terse and intentional
    """Raised when a write is rejected by every applicable ``WITH CHECK`` policy."""


@dataclass(slots=True)
class RLSEvaluator:
    """An in-memory table guarded by row-level-security policies.

    The evaluator stores rows and applies the configured policies against the
    current session settings (e.g. ``app.current_tenant``) so that reads and
    writes behave the way a ``FORCE ROW LEVEL SECURITY`` table would in Postgres.
    """

    policies: list[Policy] = field(default_factory=list)
    settings: dict[str, Any] = field(default_factory=dict)
    _rows: list[dict[str, Any]] = field(default_factory=list)

    def add_policy(self, policy: Policy) -> RLSEvaluator:
        """Register ``policy`` and return ``self`` for chaining."""
        self.policies.append(policy)
        return self

    def set_setting(self, key: str, value: Any) -> RLSEvaluator:
        """Set a session setting (mirrors ``SET LOCAL <key> = <value>``)."""
        self.settings[key] = value
        return self

    def _read_allowed(self, row: Row) -> bool:
        if not self.policies:
            return False  # RLS enabled with no policy hides everything, like Postgres.
        return any(p.visible(row, self.settings) for p in self.policies)

    def _write_allowed(self, row: Row) -> bool:
        if not self.policies:
            return False
        return any(p.writable(row, self.settings) for p in self.policies)

    def seed(self, rows: Iterable[Row]) -> RLSEvaluator:
        """Insert rows *bypassing* policies — models a privileged setup/seed step."""
        self._rows.extend(dict(r) for r in rows)
        return self

    def insert(self, row: Row) -> dict[str, Any]:
        """Insert ``row`` if it satisfies a ``WITH CHECK`` policy, else raise."""
        if not self._write_allowed(row):
            raise WriteViolation(f"row {dict(row)!r} violates row-level-security WITH CHECK policy")
        stored = dict(row)
        self._rows.append(stored)
        return stored

    def select(self) -> list[dict[str, Any]]:
        """Return only the rows visible under the current settings."""
        return [dict(r) for r in self._rows if self._read_allowed(r)]

    def __iter__(self) -> Iterator[dict[str, Any]]:
        return iter(self.select())

    def __len__(self) -> int:
        return len(self.select())


def tenant_policy(
    name: str = "tenant_isolation",
    *,
    column: str = "tenant_id",
    setting: str = "app.current_tenant",
) -> Policy:
    """Build the canonical per-tenant isolation policy.

    Equivalent SQL::

        CREATE POLICY tenant_isolation ON <table>
            USING (tenant_id = current_setting('app.current_tenant'))
            WITH CHECK (tenant_id = current_setting('app.current_tenant'));
    """

    def matches(row: Row, settings: Mapping[str, Any]) -> bool:
        current = settings.get(setting)
        return current is not None and str(row.get(column)) == str(current)

    return Policy(name=name, using=matches, with_check=matches)
