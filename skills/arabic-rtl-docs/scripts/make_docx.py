#!/usr/bin/env python3
"""Write a right-to-left (or left-to-right) .docx from a plain text file.

Standard library only. Input, UTF-8, one block per line:
    # Title
    | cell | cell |      consecutive lines form a table
    ordinary paragraph

Usage: python make_docx.py input.txt output.docx [--ltr] [--font NAME]
"""
import argparse
import re
import zipfile
from xml.sax.saxutils import escape, quoteattr

ARABIC = re.compile("[؀-ۿݐ-ݿ]")
# digits + one Arabic letter + digits (licence plates and similar codes)
CODE = re.compile("(?<!\\d)(\\d{1,6}-[ء-ي]-\\d{1,6})(?!\\d)")
# parts that need their own run: codes above, or digits joined by / or -
LTR_PART = re.compile("(\\d+-[ء-ي]-\\d+|\\d+(?:[/-]\\d+)+)")
NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
PKG = "http://schemas.openxmlformats.org/package/2006"
DOC_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WML = "application/vnd.openxmlformats-officedocument.wordprocessingml"


def run(text, font, size, bold, rtl):
    f = quoteattr(font)
    props = f"<w:rFonts w:ascii={f} w:hAnsi={f} w:cs={f}/>"
    if bold:
        props += "<w:b/><w:bCs/>"
    props += f'<w:sz w:val="{size * 2}"/><w:szCs w:val="{size * 2}"/>'
    # punctuation left alone after a number must stay rtl, or it changes side
    if rtl and (ARABIC.search(text) or not re.search("[0-9A-Za-z]", text)):
        props += "<w:rtl/>"
    props += '<w:lang w:val="fr-FR" w:bidi="ar-MA"/>'
    return f'<w:r><w:rPr>{props}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def paragraph(text, font, rtl, size=14, bold=False, align="both", keep_next=False):
    ppr = "<w:keepNext/>" if keep_next else ""
    if rtl:
        ppr += "<w:bidi/>"
    ppr += f'<w:spacing w:after="120" w:line="360" w:lineRule="auto"/><w:jc w:val="{align}"/>'
    runs = ""
    # odd indexes are the captured parts: dates leave rtl, codes keep it (with LRO)
    for i, part in enumerate(LTR_PART.split(text) if rtl else [text]):
        if not part:
            continue
        code = bool(i % 2 and CODE.fullmatch(part))
        if code:
            part = "‭" + part + "‬"
        runs += run(part, font, size, bold, rtl and (not i % 2 or code))
    return f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>"


def table(rows, font, rtl):
    cols = max(len(r) for r in rows)
    width = 9600 // cols
    sides = "".join(
        f'<w:{s} w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
        for s in ("top", "left", "bottom", "right", "insideH", "insideV")
    )
    xml = "<w:tbl><w:tblPr>" + ("<w:bidiVisual/>" if rtl else "")
    xml += f'<w:tblW w:w="{width * cols}" w:type="dxa"/><w:jc w:val="center"/>'
    xml += f"<w:tblBorders>{sides}</w:tblBorders></w:tblPr><w:tblGrid>"
    xml += f'<w:gridCol w:w="{width}"/>' * cols + "</w:tblGrid>"
    for row in rows:
        xml += "<w:tr><w:trPr><w:cantSplit/></w:trPr>"
        for cell in row + [""] * (cols - len(row)):
            xml += f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/></w:tcPr>'
            xml += paragraph(cell, font, rtl, size=12, align="center") + "</w:tc>"
        xml += "</w:tr>"
    return xml + "</w:tbl>"


def body(lines, font, rtl):
    out, rows = [], []
    for line in lines + [""]:
        line = line.strip()
        if line.startswith("|") and line.endswith("|") and len(line) > 1:
            rows.append([c.strip() for c in line[1:-1].split("|")])
            continue
        if rows:
            out.append(table(rows, font, rtl))
            out.append("<w:p/>")
            rows = []
        if line.startswith("# "):
            out.append(paragraph(line[2:], font, rtl, size=22, bold=True, align="center", keep_next=True))
        elif line:
            out.append(paragraph(line, font, rtl))
    return "".join(out)


def build(lines, target, rtl=True, font="Calibri"):
    side = "".join(
        f'<w:{s} w:val="double" w:sz="12" w:space="28" w:color="1F4B36"/>'
        for s in ("top", "left", "bottom", "right")
    )
    sect = (
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1040" w:right="1120" w:bottom="1040" w:left="1120" '
        'w:header="400" w:footer="400" w:gutter="0"/>'
        f'<w:pgBorders w:offsetFrom="page">{side}</w:pgBorders>'
        + ("<w:bidi/>" if rtl else "")
        + "</w:sectPr>"
    )
    document = f"{HEAD}<w:document {NS}><w:body>{body(lines, font, rtl)}{sect}</w:body></w:document>"
    types = (
        f'{HEAD}<Types xmlns="{PKG}/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        f'<Override PartName="/word/document.xml" ContentType="{WML}.document.main+xml"/></Types>'
    )
    rels = (
        f'{HEAD}<Relationships xmlns="{PKG}/relationships">'
        f'<Relationship Id="rId1" Type="{DOC_REL}/officeDocument" Target="word/document.xml"/></Relationships>'
    )
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", document)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--ltr", action="store_true", help="left-to-right document (French, English)")
    ap.add_argument("--font", default="Calibri")
    args = ap.parse_args()
    with open(args.input, encoding="utf-8-sig") as fh:
        build(fh.read().splitlines(), args.output, rtl=not args.ltr, font=args.font)
    print("written:", args.output)


if __name__ == "__main__":
    main()
