# النور المبين في قواعد عقائد الدين (ابن جزي) — القاعدتان الأولى والثانية (كتب التراث · العقيدة)

- **Published page:** `aqeedah/NurMubin1AQU.html` (generated; do not edit by hand)
- **Storage key:** `nur-mubin-1-v1` (also the Supabase `progress.course` value; never change it)
- **Source:** the uploaded Word file of «النور المبين في قواعد عقائد الدين» لأبي القاسم محمد بن أحمد بن جزي
  الكلبي الغرناطي (ت ٧٤١هـ)، with the editor's introduction and biography
  (sha256 `76bdf1c3c7ff7eea6f02d85386d65648b6e33d7a7396955ee49e18313077cea5`).
  The file is an OCR of the printed edition: one Word page per printed page, with footnotes, running heads
  and stray letters mixed into the text, and unreliable harakat.
- **Scope:** المدخل from the editor's introduction and ترجمة المصنف (ص ٥ - ١٣), مقدمة المصنف
  (ص ٢١ - ٢٢), القاعدة الأولى في الإلهيات (ص ٢٣ - ٦٠): إثبات وجود الله، التوحيد، الصفات والتنزيه, and القاعدة
  الثانية في الأنبياء والملائكة والأئمة والصحابة (ص ٦١ - ٨٦), all on one page. القاعدة الثالثة (ص ٨٧ - ١٠٦) and
  الخاتمة (ص ١٠٧ - ١١٣) can be added later as new chapters (CH10…) with new IDs. القاعدة الثانية was first
  published as a separate page (`aqeedah/NurMubin2AQU.html`, key `nur-mubin-2-v1`); that address now
  redirects here (to lesson t20).
- **Page numbering:** «ص N» is the printed page of the edition (Word page index + 1).

## How the text is kept faithful

- `source/text.src.txt` is the matn of ص ٢١ - ٨٦ cleaned by hand from the OCR: running heads, page numbers,
  footnotes and stray letters removed, broken words restored. It is written without harakat because the
  OCR's harakat cannot be trusted. `== N` lines mark printed pages, `#` lines are headings, a blank line
  separates units, and `[ ]` marks a word the scan dropped. Ayat are written as tokens
  `{sura:ayah[-ayah]|first words|last words}` and filled in, vocalised, from the Mushaf text
  (fawazahmed0/quran-api, `ara-quransimple`) by `source/ayat.py`, so no ayah is typed by hand.
- `source/make_matn.py` turns it into `content/matn.py` (179 units, each `(first page, last page, text)`).
  Given the docx it also checks, page by page, that at least 95% of the cleaned words (ayat left out, since
  they come from the Mushaf) appear in the OCR of that page or its neighbours, so nothing is invented while
  cleaning (lowest page ص ٨٢ at 95.7%; the rest are OCR repairs). Run:
  `python3 -I books/nur-mubin-1/source/make_matn.py books/nur-mubin-1/source/text.src.txt books/nur-mubin-1/content/matn.py QURAN.json BOOK.docx`
  where `QURAN.json` is `https://raw.githubusercontent.com/fawazahmed0/quran-api/1/editions/ara-quransimple.json`.
- Repairs where the scan is clearly wrong: «فهو عبده» (scan: غيره), «كمالك» (scan: كذلك), «شريك خالقه»,
  «لعلمهم أنه على الحق», «واستحالة وجود [إلهين]», «ويعطش», «يناقض», «مؤثرة», «إتقانه», «الرخاء»; and in
  القاعدة الثانية «في مرضه» (scan: في موضعه), «عن أحواله» (scan: على أحواله), «وإن صح» (scan: وإن صد),
  «أهل الشورى» (scan: السورى), «أقبلت إليه الشجر» (scan: أقلبت), «التؤدة» (scan: التودة), the heading of
  الفصل الثاني (garbled in the scan), and the صلى الله عليه وسلم / رضي الله عنه formulas the OCR breaks.
  The subjects of الفصل الثالث and الفصل الرابع of القاعدة الثانية are in [ ] because the scan shows only
  «الفصل الثالث» / «الفصل الرابع».
- Lessons quote the text only through `P(from, to, label)`; `content/n9.py` fails the build unless every
  unit is used exactly once and in order.
- Each `step` block (الشرح) explains the piece above it from what Ibn Juzayy says there, with its page.
  The introduction lessons (المدخل) summarise the editor's introduction and quote no matn.

## Content files

`matn.py` (generated text), `n1.py` (helpers, المدخل, مقدمة المصنف), `n2.py` (الفصل الأول: إثبات وجود الله),
`n3.py` (التوحيد), `n4.py` (الصفات والتنزيه), `n5.py` (القاعدة الثانية: إثبات النبوات، القرآن),
`n6a.py` (المعجزات وبقية أدلة النبوة), `n6b.py` (الرد على اليهود), `n6c.py` (الملائكة، الأئمة والصحابة),
`n6.py` (META, 79 shawahid, 12 tables, 8 maps, capsules), `n7.py` (145 cards), `n8.py` (119 questions),
`n9.py` (coverage check, lesson plan, digits).

**Reviewers:** Bilal approves ID changes and signs off content by approving the PR.
