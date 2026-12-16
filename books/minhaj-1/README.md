# منهاج العابدين إلى جنة رب العالمين (الغزالي) — الجزء الأول: الخطبة وعقبة العلم وعقبة التوبة (كتب التراث · التزكية والسلوك)

- **Published page:** `tazkiya/Minhaj1AQU.html` (generated; do not edit by hand)
- **Storage key:** `minhaj-1-v1` (also the Supabase `progress.course` value; never change it)
- **Source:** the uploaded Word file of «منهاج العابدين إلى جنة رب العالمين» لحجة الإسلام أبي حامد الغزالي
  (ت ٥٠٥هـ)، طبعة دار المنهاج (sha256 `62b504feb93daec7cae11af1db780a78f9e4625a4e3b9df9e897a89e3450b26d`).
  The file is an OCR of the printed edition: one Word page per printed page, with the editor's footnotes
  at the end of each page and running heads and stray letters mixed into the text.
- **Scope (part 1):** the editor's introduction (life of al-Ghazali, the book and the edition, ص ٧ - ٢٦),
  the khutba with the seven عقبات (ص ٣٥ - ٤٣), عقبة العلم (ص ٤٤ - ٥٣) and عقبة التوبة (ص ٥٤ - ٦٤).
  The other five عقبات can be added later as new chapters (CH5…) with new IDs.
- **Page numbering:** «ص N» is the printed page of the Dar al-Minhaj edition (Word page index + 1).
  Notes taken from the editor's footnotes are cited «(حاشية ص N)».

## How the text is kept faithful

- `source/text.txt` is the matn of ص ٣٥ - ٦٤ cleaned by hand from the OCR: running heads, page numbers,
  footnotes and stray letters removed, broken words and ayat restored. `== N` lines mark printed pages,
  `#` lines are headings, and a blank line separates units.
- `source/make_matn.py` turns it into `content/matn.py` (67 units, each `(first page, last page, text)`).
  Given the docx it also checks, page by page, that at least 93% of the cleaned words appear in the OCR of
  that page or its neighbours, so nothing is invented while cleaning (all pages pass at 97.9% or more; the
  rest are OCR repairs). Run:
  `python3 -I books/minhaj-1/source/make_matn.py books/minhaj-1/source/text.txt books/minhaj-1/content/matn.py BOOK.docx`.
- Lessons quote the text only through `P(from, to, label)`; `content/m9.py` fails the build unless every
  unit is used exactly once and in order.
- Each `step` block (الشرح) explains the piece above it from what al-Ghazali says there, with its page.
  The introduction lessons (المدخل) summarise the editor's study and quote no matn.

## Content files

`matn.py` (generated text), `m1.py` (helpers, المدخل, الخطبة), `m2.py` (عقبة العلم), `m3.py` (عقبة التوبة),
`m6.py` (META, evidence, tables, maps, capsules), `m7.py` (75 cards), `m8.py` (68 questions),
`m9.py` (coverage check, lesson plan, digits).

**Reviewers:** Bilal approves ID changes and signs off content by approving the PR.
