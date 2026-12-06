#!/usr/bin/env python3
"""Check the direction settings of a .docx body (word/document.xml).

Usage: python check_docx.py file.docx
Exit code 1 when there is an error. Direction set only through styles is not
followed, so a file made by Word itself can report errors that do not show.
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
ARABIC = re.compile("[؀-ۿݐ-ݿ]")
LATIN = re.compile("[A-Za-zÀ-ɏ]")
SPACED_DIGITS = re.compile("\\d[   ]+\\d")
JOINED_DIGITS = re.compile("\\d[/-]\\d")


def has(el, path):
    return el is not None and el.find("/".join(W + p for p in path.split("/"))) is not None


def text_of(el):
    return "".join(t.text or "" for t in el.iter(W + "t"))


def check(path):
    errors, warnings = [], []
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    everything = text_of(root)
    arabic_doc = len(ARABIC.findall(everything)) > len(LATIN.findall(everything))

    if arabic_doc:
        for sect in root.iter(W + "sectPr"):
            if not has(sect, "bidi"):
                errors.append("section without <w:bidi/>")
        for n, tbl in enumerate(root.iter(W + "tbl"), 1):
            if ARABIC.search(text_of(tbl)) and not has(tbl, "tblPr/bidiVisual"):
                errors.append(f"table {n}: without <w:bidiVisual/>")

    for n, p in enumerate(root.iter(W + "p"), 1):
        text = text_of(p)
        rtl_para = has(p, "pPr/bidi")
        if arabic_doc and ARABIC.search(text) and not rtl_para:
            errors.append(f"paragraph {n}: Arabic without <w:bidi/>")
        if rtl_para and SPACED_DIGITS.search(text):
            warnings.append(f"paragraph {n}: digits separated by spaces may be reordered")
        for r in p.findall(".//" + W + "r"):
            props = r.find(W + "rPr")
            if has(props, "rtl") and JOINED_DIGITS.search(text_of(r)):
                errors.append(f"paragraph {n}: date or number with / or - inside an rtl run")
            if not ARABIC.search(text_of(r)):
                continue
            if not has(props, "rtl"):
                errors.append(f"paragraph {n}: Arabic run without <w:rtl/>")
            if has(props, "sz") and not has(props, "szCs"):
                errors.append(f"paragraph {n}: w:sz without w:szCs")
            if has(props, "b") and not has(props, "bCs"):
                errors.append(f"paragraph {n}: w:b without w:bCs")
    return errors, warnings


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    errors, warnings = check(sys.argv[1])
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARNING", w)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
