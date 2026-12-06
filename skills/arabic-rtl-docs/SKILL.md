---
name: arabic-rtl-docs
description: Produce Arabic (and mixed Arabic/French) Word and PDF documents that come out right-to-left in real Microsoft Word and on paper. Use when generating or fixing a .docx or print-to-PDF containing Arabic, Persian-script letters or bidirectional text - contracts, letters, forms, official requests - or when digits, punctuation, table columns, borders or alignment come out reversed. إخراج الوثائق العربية في Word وPDF من اليمين إلى اليسار.
license: MIT
---

# Arabic RTL documents (Word and PDF)

A document can look right in a browser preview and wrong in Word or on paper.
The rules below come from a production desktop app used by a public scribe in
Morocco. Follow them when writing the file, then verify the file itself.

## Workflow

1. Decide the direction of the **whole document** from its text, not from the
   user's interface language. A French letter gets a left-to-right layout, even
   inside an Arabic app.
2. Write the file with the rules below. `scripts/make_docx.py` is a working,
   dependency-free reference.
3. Run `python scripts/check_docx.py FILE.docx`.
4. Render it (Word or LibreOffice to PDF) and **look at the pages**. The checker
   reads XML, it cannot see layout.

## Word (.docx): direction is set at five levels

| Level | Element | Missing it causes |
|---|---|---|
| Section | `<w:bidi/>` in `w:sectPr` | page behaves left-to-right |
| Paragraph | `<w:bidi/>` in `w:pPr` | full stop jumps to the wrong end of the line |
| Run | `<w:rtl/>` in `w:rPr` | Arabic ignores the complex-script settings |
| Table | `<w:bidiVisual/>` in `w:tblPr` | first column appears on the left |
| Language | `<w:lang w:bidi="ar-MA"/>` (or your locale) | wrong spell-checking and digit behaviour |

Arabic text uses the **complex-script** twin of each run property. Set both:

- font: `<w:rFonts w:ascii=".." w:hAnsi=".." w:cs=".."/>`
- size: `w:sz` **and** `w:szCs` (half-points)
- bold and italic: `w:b` + `w:bCs`, `w:i` + `w:iCs`

If only `w:sz` is set, the Arabic keeps the default size and "my font size does
nothing" follows.

## Alignment and borders are mirrored

- Inside a `bidi` paragraph, `w:jc` values are logical: `left` means *start*,
  which is the **right** side of the page. To align to the physical right write
  `left`; for the physical left write `right`. `center` and `both` are unchanged.
- Under `bidiVisual` tables and `bidi` paragraphs, `w:left` and `w:right`
  borders are swapped too. If you convert from CSS, map CSS `border-right` to
  Word `w:left`.

## Numbers and codes

- **Digit groups separated by spaces are reordered** in a right-to-left
  paragraph: each group is a separate run of digits, laid out right to left, so
  `5 323,01` reads as `323,01 5`. Write amounts, bank account numbers, phone
  numbers and file numbers joined: `5323,01`. Dots and commas between digits
  are safe.
- **Dates and file numbers with `/` or `-` are reversed by Word when they sit in
  an `rtl` run**: `06/12/2026` is shown as `2026/12/06`. Put each such number in
  its own run **without** `<w:rtl/>`. Direction marks (LRO) do not fix slashes. The
  punctuation that follows the number stays in an `rtl` run.
- Never remove spaces blindly: `10 11 2026` or a list of article numbers must
  stay separate. Join only what you know is one number.
- A code that mixes digits and one Arabic letter, such as a licence plate
  `12345-ب-40`, must keep its order. In Word wrap it in LRO/PDF
  (`U+202D` ... `U+202C`) and **keep `<w:rtl/>` on that run**: without it the
  override leaks and the rest of the sentence is drawn backwards. In HTML use
  `<span dir="ltr" style="unicode-bidi:isolate">`.
- Isolate Latin names, ID numbers and e-mail addresses inside Arabic HTML the
  same way.

## Page border (decorative frame)

- With `w:pgBorders w:offsetFrom="page"`, keep `w:space` near 28 pt (the
  maximum is 31). At 18 pt some office printers clip it and Word warns that the
  border is outside the printable area.

## PDF from HTML (Chromium / Electron printing)

- Put `dir` and `lang` on `<html>`, not only on a wrapper.
- A CSS `border` on the content wrapper ends under the last line. For a frame
  around **every page**, draw a `position: fixed` box; it repeats on each page.
- Anything drawn outside that box can be clipped by the `@page` margin. Use a
  negative `outline-offset` and `inset` shadows for double frames.
- To keep page-2 text off the frame, place the body in a table whose `thead` and
  `tfoot` hold empty spacer rows; they repeat on every page.
- When rendering HTML written by a model or a user, disable JavaScript in the
  print window.

## Layout that survives printing

- Give headings `w:keepNext` and table rows `w:cantSplit`.
- A signature alone on page 2 is a defect. If the overflow is only a few lines,
  tighten line spacing and then font size step by step; if it is a real second
  page, leave it. Measure the whole page box, including the blank signing space.

## Mixed French and Arabic

- A mostly-Latin document gets **no** `bidi` anywhere, physical alignment and
  unswapped borders. Count letters line by line, so that a short Arabic note
  does not turn a French letter right-to-left.
- Isolate any remaining Arabic words with `dir="rtl"`.

## Text handling traps

- JavaScript `\b` is ASCII-only: `/\bإلى\b/` never matches. Use
  `(?:^|\s)إلى(?:\s|$)`.
- Strip diacritics (`U+064B`-`U+065F`) and tatweel (`U+0640`) before matching
  words such as `حُرّر`. Keep hamza forms: changing `أ إ آ` to `ا` alters names.

## Names of real people

Do not transliterate a name between Latin and Arabic script on your own. Copy
each script from a source that shows it (ID document, what the user typed). If
only one exists, write that one and tell the user.
