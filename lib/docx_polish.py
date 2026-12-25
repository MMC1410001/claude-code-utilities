"""Post-process a pandoc .docx: grid borders and a shaded header row on every table,
Title / Subtitle styles for the title block, a check that every internal link (the Index)
points to a bookmark that exists, and ask Word to refresh fields when the file is opened.

Title block convention (markdown): the first line is `# Title`, optionally followed by
`### Subtitle` (the document type); they become Word's Title and Subtitle styles."""
import sys

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def set_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "BFC5CD")
        borders.append(el)
    tbl_pr.append(borders)


def shade_header(table):
    if not table.rows:
        return
    for cell in table.rows[0].cells:
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "E8F0FE")
        cell._tc.get_or_add_tcPr().append(shd)
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True


def title_block(doc):
    paras = [p for p in doc.paragraphs if p.text.strip()]
    if not paras or paras[0].style.name != "Heading 1":
        return
    paras[0].style = doc.styles["Title"]
    if len(paras) > 1 and paras[1].style.name == "Heading 3":
        paras[1].style = doc.styles["Subtitle"]


def check_links(doc):
    body = doc.element.body
    marks = {b.get(qn("w:name")) for b in body.iter(qn("w:bookmarkStart"))}
    links = [h.get(qn("w:anchor")) for h in body.iter(qn("w:hyperlink")) if h.get(qn("w:anchor"))]
    broken = [a for a in links if a not in marks]
    if broken:
        sys.exit(f"broken internal links (no heading with that anchor): {broken}")
    if links:
        print(f"internal links: {len(links)}, all resolve")


def _field(paragraph, instr, shown=""):
    """Append a Word field (PAGE, PAGEREF ...) to a paragraph; Word fills it on open."""
    def el(tag, **attrs):
        e = OxmlElement(tag)
        for k, v in attrs.items():
            e.set(qn(k), v)
        return e
    run = paragraph.add_run()._r
    run.append(el("w:fldChar", **{"w:fldCharType": "begin"}))
    run = paragraph.add_run()._r
    t = el("w:instrText", **{"xml:space": "preserve"}); t.text = f" {instr} "
    run.append(t)
    run = paragraph.add_run()._r
    run.append(el("w:fldChar", **{"w:fldCharType": "separate"}))
    r = paragraph.add_run(shown)
    run = paragraph.add_run()._r
    run.append(el("w:fldChar", **{"w:fldCharType": "end"}))
    return r


def page_numbers(doc):
    """Footer page number on every page, and real page numbers in the Index tables.

    An Index table is a table whose header row is "Section | Page" or "Figure | Page" and whose
    first column holds links to headings; its Page cells get a PAGEREF field to that heading."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    for section in doc.sections:
        p = section.footer.paragraphs[0] if section.footer.paragraphs else section.footer.add_paragraph()
        if "PAGE" not in p._p.xml:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _field(p, "PAGE", "1")
    for table in doc.tables:
        head = [c.text.strip() for c in table.rows[0].cells]
        if len(head) != 2 or head[1] != "Page" or head[0] not in ("Section", "Figure"):
            continue
        for row in table.rows[1:]:
            link = next(row.cells[0]._tc.iter(qn("w:hyperlink")), None)
            anchor = link.get(qn("w:anchor")) if link is not None else None
            if not anchor:
                continue
            cell = row.cells[1]
            para = cell.paragraphs[0]
            for r in list(para.runs):
                r._r.getparent().remove(r._r)
            para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            _field(para, f"PAGEREF {anchor} \\h", "")


def main(path):
    doc = Document(path)
    title_block(doc)
    check_links(doc)
    page_numbers(doc)
    for table in doc.tables:
        set_borders(table)
        shade_header(table)
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)
    doc.save(path)


if __name__ == "__main__":
    main(sys.argv[1])
