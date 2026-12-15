# الهداية شرح بداية المبتدي — الجزء الأول (كتب التراث · الفقه)

- **Published page:** `fiqh/Hidaya1AQU.html` (generated; do not edit by hand)
- **Storage key:** `hidaya-1-v1` (also the Supabase `progress.course` value; never change it)
- **Source:** the uploaded file «HIDAYA PART 1.docx» (sha256 `a1d64f9c4a460357bcc452a6bcb68299b452c5acd55205914999fef50313c6d4`),
  a Shamela export of «الهداية في شرح بداية المبتدي» للمرغيناني (ت ٥٩٣هـ)، الجزء الأول، طبعة دار إحياء التراث العربي.
  It holds the edition's introduction and the author's biography (ص ٥ - ١٣), then the khutba (ص ١٤),
  كتاب الطهارات, and كتاب الصلاة up to the end of باب الإمامة (ص ٥٩).
- **Scope:** the request follows the Kanz ul Madaris syllabus, but we found no public page that gives the exact
  part set for this year, so the scope is the uploaded text. Later parts can be added as new chapters or books.
- **Page numbering:** «ص» references follow the Shamela page headers of the printed edition.

## How the text is kept faithful

- `source/extract_matn.py` converts the docx with pandoc and writes `content/matn.py`: a list of units,
  each `(first page, last page, text)`, split where a sentence of «بداية المبتدي» starts. Run:
  `python3 books/hidaya-1/source/extract_matn.py "HIDAYA PART 1.docx" books/hidaya-1/content/matn.py`.
- The only changes to the text: quotation marks that wrap the Bidaya matn become «», those around a
  hadith or athar stay "", {} become ﴿﴾, digits become Arabic-Indic, and one editor's bracket
  reference `[لأعراف: ٣١]` is corrected to `[الأعراف: ٣١]`. The script lists every manual decision.
- Lessons quote the text only through `P(from, to, label)`; `content/h9.py` fails the build unless
  every unit is used exactly once and in order, so nothing is skipped or written by hand.
- **`features.matn_quotes`:** inside a `matn` block, «…» (the Bidaya matn) is shown bold in the accent
  colour; elsewhere matn blocks keep the default. The feature is off for every other book.

## Known gaps in the source, and the second edition

A second upload, «الهداية شرح بداية المبتدي مع شرح العلامة عبد الحي اللكنوي - الجزء 01.docx»
(sha256 `9dbef2b17ed97695f73adc91f04b0ca5274ac1f7d6d6b5d46e7461c56dbc7aca`; إدارة القرآن والعلوم الإسلامية، كراتشي ١٤١٧هـ, an OCR of the printed edition with Laknawi's
introduction and about 2,000 «قوله» glosses), is used for three things only:

- **The missing start of «باب المسح على الخفين»** (between ص ٣٠ and ص ٣١ of the first file). t17 gives
  it as a separate `matn` block, labelled as coming from the Karachi edition, pp. ١٩٠ - ١٩٥. The OCR
  mixes note numbers into the text, so the passage was cleaned by hand and checked word by word. That
  edition does not mark the Bidaya matn, so this block alone has no «».
- **Three typos fixed** in `source/extract_matn.py` FIXUPS, each with its Karachi page:
  «ولا يجوز المسح على الجبائر» → «ويجوز…» (p. ٢٠٣), «ما لأن من الأنف» → «ما لان…» (p. ١١٣),
  «وبطنهاه» → «وبطنها» (p. ٢٩٢).
- **«حاشية اللكنوي» boxes** (`content/hashiya.py`, block kind `hashiya`, behind `features.hashiya`):
  short notes chosen from the glosses at hard places, about 2 to 5 per lesson, each with its page in
  the Karachi edition («الحاشية ص N») and the source the gloss names (العناية، النهاية، فتح القدير…).
  Boxes titled «لماذا…» or «خريطة…» go right after the lesson aim and explain why a chapter comes
  where it does; the rest go at the end of the lesson.

The introduction gives two meanings for «في الكتاب» (ص ٦: القدوري; ص ١١: الجامع الصغير); t2 shows both,
with Laknawi's note that the commentators use it for each.

## Content files

`matn.py` (generated text), `h1.py` (helpers, المدخل, الوضوء والغسل), `h2.py` (المياه، الآبار، الأسآر،
التيمم، المسح), `h3.py` (الحيض، الأنجاس، الاستنجاء), `h4.py` (المواقيت، الأذان، الشروط), `h5.py` (صفة
الصلاة، القراءة، الإمامة), `h6.py` (META, evidence, tables, maps, capsules), `h7.py` (cards),
`h8.py` (questions), `hashiya.py` (Laknawi boxes), `h9.py` (coverage check and digits).

Each lesson: «المقصود من الدرس», then the Hidaya text piece by piece (`matn`), each followed by a
plain explanation (`step`) built only from what the author says in that place, then tables and a
three-line summary. **Reviewers:** Bilal approves ID changes and signs off content by approving the PR.
