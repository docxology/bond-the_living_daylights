# Verification — bond-the_living_daylights

Run these checks from a clean checkout:

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
```

| Surface | Verified by |
| --- | --- |
| Tests | CI runs `uv run pytest tests/ --cov=src --cov-fail-under=90`, ruff lint/format checks, mypy, and the vendor provenance check. |
| Repository standard | `scripts/check_compliance.py --root .` from the docxology public repository standard tooling |
| Manuscript sources | every section listed in `docs/manuscript/config.yaml` exists, is non-empty, and contains no unresolved placeholders |
| Versioning | version `0.1.0` is aligned across `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and package metadata where present |

## Expected results

All commands above pass from a clean checkout. Record exact command output when
changing results, figures, or manuscript claims.
