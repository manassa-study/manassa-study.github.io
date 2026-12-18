# النور المبين في قواعد عقائد الدين (ابن جزي) — الجزء الثاني: القاعدة الثانية في النبوات (كتب التراث · العقيدة)

- **Published page:** `aqeedah/NurMubin2AQU.html` (generated; do not edit by hand)
- **Storage key:** `nur-mubin-2-v1` (also the Supabase `progress.course` value; never change it)
- **Source:** the same uploaded Word file as part 1 (`books/nur-mubin-1`), sha256
  `76bdf1c3c7ff7eea6f02d85386d65648b6e33d7a7396955ee49e18313077cea5`: an OCR of the printed edition
  (دار الإمام ابن عرفة والمركز العربي للكتاب، ١٤٣٦هـ، عناية نزار حمادي), one Word page per printed page.
- **Scope (part 2):** القاعدة الثانية «في الكلام في الأنبياء والملائكة والأئمة والصحابة» (ص ٦١ - ٨٦):
  الفصل الأول في إثبات النبوات، الفصل الثاني في نبوة محمد صلى الله عليه وسلم (five kinds of proof, then the
  مسألة in reply to the Jews), الفصل الثالث (الملائكة), الفصل الرابع (الأئمة والصحابة). القاعدة الثالثة
  (ص ٨٧ - ١٠٦) and الخاتمة (ص ١٠٧ - ١١٣) can follow as part 3.
- **Page numbering:** «ص N» is the printed page of the edition (Word page index + 1).

## How the text is kept faithful

Same method as part 1:

- `source/text.src.txt` is the matn of ص ٦١ - ٨٦ cleaned by hand from the OCR, without harakat. `== N` lines
  mark printed pages, `#` lines are headings, a blank line separates units, and `[ ]` marks words the scan does
  not show (the subjects of الفصل الثالث and الفصل الرابع, which the scan gives only as «الفصل الثالث» /
  «الفصل الرابع»). Ayat are tokens `{sura:ayah[-ayah]|first words|last words}` filled in, vocalised, from the
  Mushaf text by `source/ayat.py`.
- `source/make_matn.py` writes `content/matn.py` (87 units) and, given the docx, checks every page: at least
  95% of the cleaned words (ayat left out) must appear in the OCR of that page or its neighbours (lowest page
  ص ٨٢ at 95.7%). Run:
  `python3 -I books/nur-mubin-2/source/make_matn.py books/nur-mubin-2/source/text.src.txt books/nur-mubin-2/content/matn.py QURAN.json BOOK.docx`
  with `QURAN.json` = `https://raw.githubusercontent.com/fawazahmed0/quran-api/1/editions/ara-quransimple.json`.
- Repairs where the scan is clearly wrong: «في مرضه» (scan: في موضعه), «عن أحواله» (scan: على أحواله),
  «وإن صح» (scan: وإن صد), «أهل الشورى» (scan: السورى), «أقبلت إليه الشجر» (scan: أقلبت), «التؤدة» (scan:
  التودة), the chapter heading of الفصل الثاني (garbled in the scan), and the
  ﷺ / رضي الله عنه formulas that the OCR breaks.
- Lessons quote the text only through `P(from, to, label)`; `content/n9.py` fails the build unless every
  unit is used exactly once and in order. Each `step` block (الشرح) explains the piece above it; notes taken
  from the editor's footnotes (mostly Ibn Juzayy's own «التسهيل» and «القوانين الفقهية», and hadith
  takhrij) are cited «(حاشية ص N)».

## Content files

`matn.py` (generated text), `n1.py` (helpers, الفصل الأول، القرآن), `n2.py` (المعجزات وبقية الأنواع),
`n3.py` (الرد على اليهود), `n4.py` (الملائكة، الأئمة والصحابة), `n6.py` (META, 40 shawahid, tables, maps,
capsules), `n7.py` (76 cards), `n8.py` (61 questions), `n9.py` (coverage check, lesson plan, digits).

**Reviewers:** Bilal approves ID changes and signs off content by approving the PR.
