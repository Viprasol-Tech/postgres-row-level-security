"""Per-request tenant scoping via ``SET LOCAL app.current_tenant``.

The helper here issues ``SET LOCAL`` *inside a transaction* so the tenant scope
is automatically reset when the transaction ends — the safe pattern for
connection-pooled web apps. ``psycopg`` is imported lazily so the package (and
its offline tests) work with no database driver installed.

Part of Postgres Row Level Security by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from psycopg import Connection

# Custom Postgres GUC names are dotted identifiers; reject anything else so a
# caller cannot change a built-in setting (e.g. ``role``) by mistake.
_SETTING_RE = re.compile(r"^[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*$")


class _Cursor(Protocol):
    def execute(self, query: str, params: Any = ...) -> Any: ...

    def __enter__(self) -> _Cursor: ...

    def __exit__(self, *exc: object) -> Any: ...


class _Connection(Protocol):
    def cursor(self) -> _Cursor: ...


def set_local_tenant(
    conn: _Connection,
    tenant_id: str,
    *,
    setting: str = "app.current_tenant",
) -> None:
    """Set the current tenant for the active transaction on ``conn``.

    Emits ``SELECT set_config(<setting>, <tenant>, true)``, the function form of
    ``SET LOCAL``: Postgres rejects bound parameters in ``SET`` itself. The value is
    cleared automatically at transaction end.

    Args:
        conn: An open DB-API / psycopg connection inside a transaction.
        tenant_id: The tenant identifier to scope queries to.
        setting: The Postgres GUC to set (validated as a dotted identifier).

    Raises:
        ValueError: If ``setting`` is not a safe dotted identifier.
    """
    if not _SETTING_RE.match(setting):
        raise ValueError(f"unsafe setting name: {setting!r}")
    with conn.cursor() as cur:
        cur.execute("SELECT set_config(%s, %s, true)", (setting, tenant_id))


@contextmanager
def TenantContext(  # noqa: N802 - context-manager factory reads as a type
    conn: Connection,
    tenant_id: str,
    *,
    setting: str = "app.current_tenant",
) -> Iterator[Connection]:
    """Open a transaction scoped to ``tenant_id`` and reset it on exit.

    Usage::

        with TenantContext(conn, "acme") as tx:
            tx.execute("SELECT * FROM documents")  # only acme's rows
    """
    with conn.transaction():
        set_local_tenant(conn, tenant_id, setting=setting)
        yield conn
