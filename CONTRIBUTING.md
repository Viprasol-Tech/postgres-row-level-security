# Contributing

Thanks for your interest in improving **Postgres Row-Level Security**!

## Getting started

```bash
python -m pip install -e ".[dev]"
```

## Before you open a PR

Everything must pass, fully offline (no database required):

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m pytest
```

## Guidelines

- Keep the offline evaluator and the real SQL in [`sql/`](sql/) semantically in sync — if you change one, change the other and add a test.
- New behaviour needs a test. We aim to keep isolation provable without a live DB.
- Use clear commit messages (Conventional Commits style appreciated).
- Be kind — see our [Code of Conduct](CODE_OF_CONDUCT.md).

## Reporting bugs

Open an issue using the templates in [`.github/ISSUE_TEMPLATE`](.github/ISSUE_TEMPLATE). For security issues, follow [SECURITY.md](SECURITY.md) instead.
