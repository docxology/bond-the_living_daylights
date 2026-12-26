# Testing

CI runs `uv run pytest tests/ --cov=src --cov-fail-under=90`, ruff lint/format checks, mypy, and the vendor provenance check.

Run the local test checks with:

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
```

Keep tests deterministic, offline, and based on real files or crafted temporary fixtures.
