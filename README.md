# arabic-rtl-docs

An Agent Skill for Claude Code that produces Arabic Word and PDF documents which
stay right-to-left in real Microsoft Word and on paper.

مهارة لـClaude Code تُخرج الوثائق العربية في Word وPDF سليمةَ الاتجاه من اليمين
إلى اليسار، في Word الحقيقي وعلى الورق.

![Dates and file numbers in Microsoft Word, before and after](before-after.png)

```bash
npx skills add atlashub2026-ux/arabic-rtl-docs-skill
```

## What it covers

- the five places where Word needs a direction setting
- mirrored alignment and borders
- amounts and account numbers that get reordered
- licence plates and mixed codes
- page frames in Word and in printed PDF
- French documents inside an Arabic workflow

It includes two scripts that need only Python 3: `make_docx.py` (reference
generator) and `check_docx.py` (direction checker).

## Install / التثبيت

Use the command above, or copy the folder `skills/arabic-rtl-docs` into `~/.claude/skills/`
(Windows: `%USERPROFILE%\.claude\skills\`).

انسخ المجلد `skills/arabic-rtl-docs` إلى مجلد المهارات أعلاه.

## Try it / جرّبها

```bash
python skills/arabic-rtl-docs/scripts/make_docx.py examples/request.txt request.docx
python skills/arabic-rtl-docs/scripts/check_docx.py request.docx
```

## Author / المؤلف

Faouzi Akrim — فوزي أكريم. MIT licence.
