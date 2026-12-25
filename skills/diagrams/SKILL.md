---
name: diagrams
description: Draw architecture, data-flow, sequence/lifecycle, flowchart and data-model figures as small PNGs for documents, READMEs and slides. Use whenever a document needs figures or the user asks for an architecture diagram, flow diagram or ER/data model picture.
---

# diagrams

Shared tooling in `~/claude_utilities`: Graphviz 16 (`dot`), matplotlib,
Pillow, plus `lib/diagram_kit.py`. Save figures next to the document, e.g. `docs/figures/`.

## Pick the tool

| Need | Use |
|---|---|
| Flows, pipelines, dependency graphs, ER-style boxes — auto layout | Graphviz (`dot -Tpng`) or the `graphviz` Python package |
| Precise hand-placed layouts: context diagrams with legends, side-by-side panels, swimlanes | `diagram_kit` (matplotlib) |

### Graphviz

```bash
dot -Tpng -Gdpi=150 flow.dot -o docs/figures/fig4_flow.png
~/claude_utilities/bin/png-shrink docs/figures/fig4_flow.png
```
Use `rankdir=LR`, `node [shape=box, style="rounded,filled", fontname="Helvetica"]`, and the colour
roles below.

### diagram_kit (matplotlib)

```python
import sys; sys.path.insert(0, "~/claude_utilities/lib")
from diagram_kit import canvas, box, arrow, title, save
fig, ax = canvas(10, 5)                      # x 0-100, y 0-50
title(ax, "Figure 3 — Solution architecture")
box(ax, 2, 20, 18, 12, "Source\ndetail", "ext")
box(ax, 30, 20, 18, 12, "Service\nbuilt here", "ours")
arrow(ax, (20.8, 26), (29.2, 26), "data")
save(fig, "docs/figures/fig3_architecture.png")
```
Run with `~/claude_utilities/.venv/bin/python script.py`, or put a project-specific
script in the repo and run it with `uv run --with matplotlib --with pillow`.

## Conventions

- Colour roles: grey `ext` = existing systems, green `store` = storage, blue `ours` = built in this
  project, orange `client` = consumers, red `warn` = errors, white `note` = side notes.
- Title inside the image: "Figure N — Title"; keep labels short (2–3 lines per box).
- Leave at least 3 units between boxes so arrows point the right way.
- **Always open every PNG with the Read tool and check for overlapping or overflowing text** before
  using it; fix the layout and redraw.
- Keep files small (`save()` / `png-shrink` palette-quantise to ~15–25 KB).
