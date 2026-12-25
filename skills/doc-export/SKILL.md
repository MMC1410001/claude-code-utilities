---
name: doc-export
description: Turn a Markdown document into a Word .docx (title block, document control, clickable index, embedded figures, styled tables) and/or a native Google Doc in the user's Drive. Use when the user wants a requirements/solution/design document, a report or a guide delivered as Word or Google Docs, or asks to "make a doc", "export to docx", "put it in my Google Drive".
model: sonnet
---

# doc-export

Shared tooling in `~/claude_utilities` (pandoc 3 + python-docx). Works from any repo.

## Every document starts the same way (user's rule, 16 Nov 2026)

Every document gets this front matter, in this order:

```markdown
# <Product or module name>

### <Document type, e.g. Technical Solution Document>

Version 1.0 · For review · DD-MM-YYYY

## Document control

| Item | Value |
| --- | --- |
| Document | <Product>: <Document type> |
| Version | 1.0 |
| Date | DD-MM-YYYY |
| Prepared by | Your Name, Your Company |
| Status | For review |
| ... | (client, audience, related documents, as relevant) |

## Index

| Section | Page |
| --- | ---: |
| [1. First section](#1-first-section) | 3 |
| ... | |

**List of figures**

| Figure | Page |
| --- | ---: |
| [Figure 1: Title](#anchor-of-the-section-holding-it) | 5 |
```

- **Writing style (user's rule, 16 Nov 2026):** human readable (plain sentences, explain terms,
  no dump of code identifiers); avoid "-" wherever possible (no dash separators such as
  "Figure 1 – X" or "Product – Document", no hyphenated compounds where plain words work);
  a branch is written by name only ("dev"), never with a commit id.
- Date format DD-MM-YYYY. Bump Version and Date on each revision; ask for Status if unclear.
- **The Index always shows page numbers** (user's rule, 16 Nov 2026) as a Section | Page table
  (and Figure | Page for figures). Word: `md2docx` puts a PAGEREF field in each Page cell, and a
  page number in every footer, so Word fills both on open. Google Docs keeps the footer page
  number but empties the PAGEREF cells: fill them from the rendered PDF (step 4 below). In the
  Markdown, write the Google Doc's page numbers.
- **The Index must always link to its headings** ("proper page redirection"): every entry is a
  link to the GitHub-style anchor of the heading (`## 7. Request processing, state and caching` →
  `#7-request-processing-state-and-caching`; `### 4.1 Deployment view` → `#41-deployment-view`).
  Figures link to the section that holds them. `md2docx` fails the build if a link has no target.
- **Do not use `--toc`** for documents that go to Google Docs: Google does not fill in a Word TOC
  field, so it shows as an empty "Table of Contents". The linked `## Index` works in Word,
  Google Docs and on GitHub.

## Write the source once, in Markdown

Keep the document as `docs/<Name>.md` in the repo so it is versioned and renders on GitHub.
- `#` only for the title; `##` numbered sections, `###` subsections; GitHub pipe tables.
- Figures: `![Figure N: Title](figures/figN_name.png)` relative to the markdown file
  (make them with the `diagrams` skill).
- Include an **Assumptions** section whenever decisions were inferred rather than confirmed.

## Word (.docx)

```bash
~/claude_utilities/bin/md2docx docs/Name.md        # -> docs/Name.docx
```
- The first `#` becomes Word's Title style, a `###` right after it the Subtitle (`lib/docx_polish.py`).
- Index links become internal links to heading bookmarks; the build checks they all resolve.
- Images are embedded; tables get borders and a shaded header row.
- Styles come from `templates/reference.docx` (rebuild with `lib/make_reference_docx.py`).
- Verify: count headings/tables/images with python-docx (`.venv/bin/python`) after building.

## Google Doc in the user's Drive (figures included)

1. Build the .docx (above) and compute its SHA-256 (`shasum -a 256`).
2. Drive `create_file` with `title`, `contentMimeType:
   application/vnd.openxmlformats-officedocument.wordprocessingml.document` and
   `base64Content: "sha256:<hex>:<absolute path to the .docx>"` (a file reference, no base64 typed).
   Drive converts it to a native Google Doc with figures, tables and the Index links.
3. Drive turns the Index links into bookmark links, whose targets the API cannot show. Read the
   doc (`read_doc`, saved to a file; parse with python), then in one guarded `update_doc` batch set
   each Index link to `{"headingId": <id of the heading with the same text>}` (figures: the heading
   of their section). Read again and check every link (`link.heading.id`) points to that heading,
   and check the Title/Subtitle styles, tables and images.
4. Page numbers: export the doc as PDF (Drive `download_file_content`, `exportMimeType:
   application/pdf`), run `bin/pdf-heading-pages <pdf> "<heading>" ...` (last page where each
   heading appears; image pages for figures), insert the numbers into the empty Page cells (one
   guarded batch, highest index first, link the first column to `headingId`), export again and
   check every number. Fill page numbers once, as the last step before handing the doc over, not after each edit.
5. Later changes go into the **same** Google Doc with the Docs connector (link stays the same);
   read the `google-workspace` skill first. Never recreate or trash it without asking.

Fallback without figures: `bin/md4gdoc docs/Name.md > for_gdoc.md` and `create_file` with
`contentMimeType: text/markdown` (images become placeholders for the user to insert).
Never publish figures to a public host just to embed them without the user's explicit consent.
