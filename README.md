# claude_utilities

> Public copy of my personal Claude Code tooling. Paths are shown as `~/claude_utilities`; put the folder wherever you like and adjust them.

Shared tools for Claude Code sessions on this machine, so every repo can use them without adding
dependencies to the project.

| Path | What |
|---|---|
| `bin/md2docx` | Markdown → Word with real TOC, embedded images, styled tables (pandoc) |
| `bin/md4gdoc` | Prepare Markdown for Google Docs import (image placeholders) |
| `bin/png-shrink` | Palette-quantise PNGs (diagrams shrink 60–80%) |
| `bin/postman-sync` | Create/update a repo's Postman collection + environments in your workspace (Postman API) |
| `bin/postman-hook` | Install an untracked post-commit hook in a repo that runs postman-sync (and optionally postman-mirror) when a collection changes; takes one or more collections |
| `bin/postman-mirror` | Copy a repo's Postman files into the QA repo folder and commit just that folder |
| `lib/diagram_kit.py` | matplotlib box-and-arrow diagram helpers |
| `lib/docx_polish.py` | Table borders/header shading, TOC refresh for pandoc output |
| `lib/make_reference_docx.py` | Rebuild `templates/reference.docx` styles |
| `skills/doc-export`, `skills/diagrams`, `skills/postman-sync` | Claude skills; symlinked into `~/.claude/skills/` |
| `.env` | Personal secrets (`POSTMAN_API_KEY`), chmod 600 |
| `state/` | Per-tool state, e.g. Postman UIDs of synced collections |

## Installed

- System (Homebrew): `pandoc`, `graphviz`
- Python env (`uv sync` here → `.venv`): python-docx, matplotlib, pillow, graphviz, openpyxl

## Setup / repair

```bash
cd ~/claude_utilities
brew install pandoc graphviz
uv sync
pandoc -o templates/reference.docx --print-default-data-file reference.docx && .venv/bin/python lib/make_reference_docx.py
ln -sfn "$PWD/skills/doc-export" ~/.claude/skills/doc-export
ln -sfn "$PWD/skills/diagrams" ~/.claude/skills/diagrams
ln -sfn "$PWD/skills/postman-sync" ~/.claude/skills/postman-sync
```

Add new shared tools here (not in project repos) and describe them in a skill so Claude finds them.

