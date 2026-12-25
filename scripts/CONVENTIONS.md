# Script Conventions

Guidance for `scripts/` in `the_living_daylights` (SNIPER'S NEST). These rules
match [`AGENTS.md`](AGENTS.md), [`../AGENTS.md`](../AGENTS.md) rule 9, and
[`../docs/architecture.md`](../docs/architecture.md): scripts are thin
orchestrators over the pure core and the frozen `MissionProvider` adapter.

## Thin orchestrator rules

Scripts parse, call `src/`, and print. They never compute physics, risk scores,
routes, or manuscript tokens:

- Bootstrap `src/` onto `sys.path` before importing the package.
- Import from `the_living_daylights`, never `src.*` or an infrastructure
  package (none exists in this standalone checkout).
- Use `argparse` for inputs and return an integer exit code from `main()`.
- Print results with `print()`; there is no logging or progress framework here.
- Put reusable math and formatting in `src/the_living_daylights/`.

Example (the pattern used by `scripts/recon.py`):

```python
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from bond_api.protocol import ReconRequest
from the_living_daylights.mission import MissionProvider


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run SNIPER'S NEST reconnaissance")
    parser.add_argument("--goal", default="cover the defection")
    args = parser.parse_args(argv)
    report = MissionProvider().recon(ReconRequest(goal=args.goal))
    print(f"recon goal: {args.goal}")
    for finding in report.findings:
        print(f"  [{finding.label}] {finding.detail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Output layout

The only script that writes artifacts is
`z_generate_manuscript_variables.py`. Everything it writes is under the
git-ignored `output/` tree; `--output-root DIR` redirects the whole tree for
isolated runs:

| Path | Contents |
| --- | --- |
| `output/data/manuscript_variables.json` | Resolved token map |
| `output/manuscript/NN_*.md` | Token-hydrated manuscript sections |
| `output/figures/*.png` | Deterministic rendered figures |

## Error handling

Let domain `ValueError` exceptions propagate (or catch them only to print an
actionable message and return a non-zero status). Do not catch broad exceptions
to hide failures, and do not import a logging or progress framework.

## Verification

Each CLI is exercised as a real subprocess by `tests/test_scripts_smoke.py`.
After changing a script, run `uv run python scripts/<name>.py` and
`uv run pytest tests/test_scripts_smoke.py`.

## See also

- [`AGENTS.md`](AGENTS.md) — per-script role table.
- [`../docs/agent_instructions.md`](../docs/agent_instructions.md) — package rules.
- [`../docs/architecture.md`](../docs/architecture.md) — layer and dependency map.
