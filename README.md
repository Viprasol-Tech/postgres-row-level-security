<p align="center"><img src="docs/assets/logo.png" width="120"></p>

# Postgres Row-Level Security

> Prove per-tenant data isolation with **real** Postgres policies — and an offline evaluator that lets you test it without a database.

*Built and maintained by [Viprasol Tech](https://viprasol.com) — Fintech Experts. Full-Stack Builders.*

[![CI](https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/postgres-row-level-security/ci.yml?branch=main&style=flat-square)](https://github.com/Viprasol-Tech/postgres-row-level-security/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg?style=flat-square)](https://www.python.org/)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230.svg?style=flat-square)](https://github.com/astral-sh/ruff)
[![Telegram](https://img.shields.io/badge/Telegram-help-26A5E4.svg?style=flat-square)](https://t.me/viprasol_help)
[![Stars](https://img.shields.io/github/stars/Viprasol-Tech/postgres-row-level-security?style=flat-square)](https://github.com/Viprasol-Tech/postgres-row-level-security/stargazers)

A focused, copy-pasteable example of multi-tenant isolation in PostgreSQL using Row-Level Security (RLS), with a Python helper for per-request tenant scoping and a database-free test harness.

## ✨ Features

- 🔒 **Real RLS policies** — `CREATE POLICY`, `ENABLE` and `FORCE ROW LEVEL SECURITY` in [`sql/`](sql/).
- 🏢 **True multi-tenant isolation** — every tenant sees only its own rows, enforced by the database.
- 🧭 **`SET LOCAL` tenant helper** — scope each request safely inside a transaction.
- 🧪 **Offline evaluator** — an in-memory simulator mirroring the SQL semantics, so isolation is provable with no DB.
- ✅ **12+ tests** — isolation, write-checks (`WITH CHECK`), and the helper, all running fully offline.
- 🛡️ **Injection-safe** — tenant values are bound as parameters; setting names are validated.
- 🦥 **Lazy `psycopg`** — the driver is optional and imported only when you actually hit a database.
- 🐳 **Docker-ready** — `docker-compose.yml` spins up Postgres and applies the schema + policies.
- 🧰 **Strict tooling** — ruff, mypy `strict`, pytest, and CI across Linux/macOS/Windows × Py 3.11–3.13.
- 📦 **Typed package** — ships `py.typed`; clean public API from `pg_rls`.

## 🚀 Quickstart

```bash
git clone https://github.com/Viprasol-Tech/postgres-row-level-security
cd postgres-row-level-security
python -m pip install -e ".[dev]"

python examples/demo.py   # offline demo — no database needed
python -m pytest          # 12+ offline isolation tests
```

## 🧑‍💻 Usage

Offline, with the in-memory evaluator:

```python
from pg_rls import RLSEvaluator
from pg_rls.evaluator import tenant_policy

docs = RLSEvaluator().add_policy(tenant_policy())
docs.seed([
    {"id": 1, "tenant_id": "acme", "title": "Acme roadmap"},
    {"id": 2, "tenant_id": "globex", "title": "Globex strategy"},
])

docs.set_setting("app.current_tenant", "acme")
print([r["title"] for r in docs.select()])  # ['Acme roadmap'] — globex is invisible
```

Against a real database (optional `psycopg`):

```python
import psycopg
from pg_rls import TenantContext

with psycopg.connect("postgresql://app_user@localhost/rls_demo") as conn:
    with TenantContext(conn, "acme"):              # SET LOCAL app.current_tenant = 'acme'
        rows = conn.execute("SELECT * FROM documents").fetchall()  # only acme's rows
```

## 🗺️ Roadmap

- [x] Real RLS policies with `FORCE ROW LEVEL SECURITY`
- [x] Offline in-memory evaluator mirroring SQL semantics
- [x] `SET LOCAL` per-request tenant helper
- [ ] Restrictive policy combination (`AS RESTRICTIVE`) examples
- [ ] Column-level masking demo
- [ ] Async (`psycopg` async) helper variant

## 🤝 Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and our [Code of Conduct](CODE_OF_CONDUCT.md). Found a security issue? Read [SECURITY.md](SECURITY.md).

## 📬 Contact — Viprasol Tech Private Limited

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

> *Viprasol Tech — fintech software, algorithmic trading systems, MT4/MT5 bots, AI voice agents, and B2B SaaS. Need a custom build? [Get in touch](mailto:support@viprasol.com).*

## 📄 License

MIT © 2025 Viprasol Tech Private Limited — see [LICENSE](LICENSE).
