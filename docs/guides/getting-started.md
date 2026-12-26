# Getting started

The Living Daylights: SNIPER'S NEST — deterministic PROJECT BOND mission software covering sniper ballistics, countersniper optics, defection protocol, and terrain operations behind the frozen BOND-API protocol.

## Install and run local checks

```bash
uv sync --extra dev
uv run python scripts/00_preflight.py
```

## Verification

```bash
uv run pytest tests/ --cov=src --cov-fail-under=90
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract. See [../README.md](../README.md) for the documentation front door.
