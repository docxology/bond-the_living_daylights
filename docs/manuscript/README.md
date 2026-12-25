# Manuscript — SNIPER'S NEST (The Living Daylights, 1987)

Sources for *The Living Daylights: SNIPER'S NEST — Special-Agent Mission
Software*: the paper's prose, its identity, and its bibliography.

## Sections

| File | Title |
| --- | --- |
| [`00_abstract.md`](00_abstract.md) | Abstract |
| [`01_introduction.md`](01_introduction.md) | Introduction |
| [`02_methodology.md`](02_methodology.md) | Methodology |
| [`03_results.md`](03_results.md) | Results |
| [`04_conclusion.md`](04_conclusion.md) | Conclusion |
| [`05_experimental_setup.md`](05_experimental_setup.md) | Experimental setup |
| [`06_reproducibility.md`](06_reproducibility.md) | Reproducibility |
| [`07_scope_and_related_work.md`](07_scope_and_related_work.md) | Scope and related work |
| [`99_references.md`](99_references.md) | References |

## File roles

| File | Role |
| --- | --- |
| `00_abstract.md` … `07_scope_and_related_work.md` | The numbered prose sections, in render order. |
| `99_references.md` | Annotated reference list, grouped by what each source backs. |
| `references.bib` | BibTeX records. Real, checkable publications only. |
| `config.yaml` | Paper identity (title, subtitle, authors, keywords) plus a reader-facing `mission:` echo of `settings.py`. |
| `preamble.md` | LaTeX packages injected at PDF render time. |
| `SYNTAX.md` | Pandoc citation / figure / token syntax, with the live registries. |
| `layer_contract.yaml` | Declarative layer contract — which module may import what. |
| `AGENTS.md` | Agent directives for editing this directory. |

Only `[0-9][0-9]_*.md` files are hydrated and rendered; everything else is a
sidecar.

## Token protocol

Every metric flows through
[`../../src/the_living_daylights/manuscript_variables.py`](../../src/the_living_daylights/manuscript_variables.py)'s
`generate_variables()`, which reads `config.yaml` plus the deterministic
mission solution. **Never hand-author a number in prose.** The live
cross-reference test (`tests/test_manuscript_variables.py`) fails if any
placeholder in a numbered section is not generated, and strict resolution fails
the build if any placeholder survives substitution.

Two related rules:

* Test counts and coverage percentages appear only in
  [`../_generated/COUNTS.md`](../_generated/COUNTS.md). Prose
  describes the *gate*, never a snapshot.
* Parameters are authoritative in `settings.py`; `config.yaml`'s `mission:`
  block echoes them for readers and is pinned to the code by a test.

## Hydration

```bash
uv run python scripts/z_generate_manuscript_variables.py
```

Writes the resolved sections to `output/manuscript/`, the token map to
`output/data/manuscript_variables.json`, and renders four figures to
`output/figures/` (ballistics trajectory, exfil route, glint-vs-range,
overwatch nests). All of `output/` is regenerable and git-ignored, so a rerun
must leave `git status` clean — that is a live determinism check.

## Render

The numbered sources under `docs/manuscript/` keep their raw tokens; render the
hydrated copies in `output/manuscript/` instead. First hydrate from the
repository root, then run Pandoc from `output/manuscript/` so the figure links
(`../../output/figures/*.png`) resolve:

```bash
uv run python scripts/z_generate_manuscript_variables.py

cd output/manuscript
pandoc --standalone --pdf-engine=xelatex \
  --metadata-file=../../docs/manuscript/config.yaml \
  --citeproc --bibliography=../../docs/manuscript/references.bib \
  [0-9][0-9]_*.md -o working-draft.pdf
```

The tracked sidecars stay in `docs/manuscript/` and are addressed through the
`../../docs/manuscript/` paths above. Hydration is strict: any unresolved
token fails the generator before Pandoc runs. As a separate check, the resolved
tree must contain no literal double-brace placeholders.

Prerequisites: a completed hydration run, Pandoc with `--citeproc`, and a
XeLaTeX installation. Output: `output/manuscript/working-draft.pdf` (git-ignored
along with the rest of `output/`).

## Generated output and fixture roles

`output/manuscript/` is the generated render target: the token-hydrated copies
written by `scripts/z_generate_manuscript_variables.py`. It is git-ignored,
regenerable output and never a source copy — edit the sections here, not there.
This repository carries no `_template_resources/` or other fixture manuscript
tree.
