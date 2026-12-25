"""Restyle pandoc's default reference.docx (fonts, heading colours, code blocks).
Run once after installing/upgrading pandoc:
    pandoc -o templates/reference.docx --print-default-data-file reference.docx
    .venv/bin/python lib/make_reference_docx.py
"""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

PATH = Path(__file__).resolve().parent.parent / "templates" / "reference.docx"
BLUE, INK = RGBColor(0x1F, 0x3A, 0x8A), RGBColor(0x1F, 0x29, 0x37)

doc = Document(PATH)
styles = {s.name: s for s in doc.styles}

for name in ("Normal", "Body Text", "First Paragraph", "Compact"):
    if name in styles:
        st = styles[name]
        st.font.name, st.font.size, st.font.color.rgb = "Calibri", Pt(10.5), INK
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        st.paragraph_format.line_spacing = 1.15

for name, size in (("Title", 22), ("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
    if name in styles:
        st = styles[name]
        st.font.name, st.font.size, st.font.bold, st.font.color.rgb = "Calibri", Pt(size), True, BLUE
        st.paragraph_format.space_before = Pt(14 if name != "Heading 3" else 10)
        st.paragraph_format.space_after = Pt(6)

for name in ("Source Code", "Verbatim Char"):
    if name in styles:
        st = styles[name]
        st.font.name, st.font.size = "Consolas", Pt(8.5)
if "Source Code" in styles:
    ppr = styles["Source Code"].element.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F3F4F6")
    ppr.append(shd)

if "Image Caption" in styles:
    styles["Image Caption"].font.size = Pt(9)
    styles["Image Caption"].font.italic = True

doc.save(PATH)
print("restyled", PATH)
