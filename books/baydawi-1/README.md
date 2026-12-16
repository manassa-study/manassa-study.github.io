# أنوار التنزيل وأسرار التأويل (تفسير البيضاوي) — الفاتحة والبقرة ١ - ٣٠ (كتب التراث · التفسير)

- **Published page:** `Tafseer/Baydawi1AQU.html` (generated; do not edit by hand)
- **Storage key:** `baydawi-1-v1` (also the Supabase `progress.course` value; never change it)
- **Source:** the uploaded file «001.docx» (sha256 `2351701efc7d0f0780339abd8ab2866399e14743fc212b59c279c65902c48a02`),
  a Shamela export of «أنوار التنزيل وأسرار التأويل» للقاضي ناصر الدين البيضاوي (ت ٦٨٥هـ)، طبعة دار إحياء التراث
  العربي، بيروت ١٤١٨هـ، تحقيق محمد عبد الرحمن المرعشلي. It holds the editor's introduction (ص ٥ - ٢٠), the khutba
  (ص ٢٣), al-Fatiha (ص ٢٥ - ٣٢) and al-Baqarah 1 - 30 (ص ٣٣ - ٦٩). The file ends inside the commentary on
  ayah 30; the last lesson says so.
- **Scope:** "until ayah 30", as requested. Later ayahs can be added as new chapters (CH8…) with new IDs.
- **Page numbering:** «ص N» follows the Shamela page headers of the Dar Ihya edition. Pages of the
  hashiya edition are written «م ص N» so the two are never confused.

## How the text is kept faithful

- `source/extract_text.py` converts the docx with pandoc and writes `content/matn.py`: a list of 291
  units, each `(first page, last page, text)`. Headings (khutba, sura names, «[سورة … : آية N]») start
  with `#`, the full ayah text with `@`, and the commentary is split at each lemma. Run:
  `python3 -I books/baydawi-1/source/extract_text.py 001.docx books/baydawi-1/content/matn.py`.
- The script lists every manual split. A line that opens a new page continues the previous unit when
  that unit ends mid-sentence, so a page break never creates a false lemma.
- Lessons quote the text only through `P(from, to, label)`; `content/b9.py` fails the build unless every
  unit is used exactly once and in order, so nothing is skipped or written by hand.
- Each `step` block (الشرح) explains the piece above it, from what Baydawi says in that place, and
  carries that piece's page.

## The hashiya edition

A second upload, the Madina edition with the hashiya «مقصود الناوي على تفسير البيضاوي» by أبو أمجد أحمد
رضا العطاري (المدينة العلمية، مكتبة المدينة، كراتشي ١٤٣٩هـ; sha256
`f4a220cc0936ac91411914318639bafe2e9716c593cfe2c9b70a9681c7691601`, an OCR that reaches ayah 82), is used
for two things only, both in `content/bh.py` as `hashiya` blocks:

- **«خريطة الدرس في الحاشية»** right after the lesson aim: the hashiya's sub-headings for that lesson, cleaned
  by hand from the OCR, each with its «م ص» page. They organise the lesson; they are not quoted text.
- **«من الحاشية»** at the end of the lesson, at important places only: short notes in our words from the
  hashiya (its hadith grading, the commentators it cites, where it corrects or completes Baydawi), each
  with its «م ص» page and the source the hashiya names.

The box tag reads «حاشية مقصود الناوي» through the new `labels.hashiya_tag` (the Hidaya keeps its
default «حاشية اللكنوي»).

## Content files

`matn.py` (generated text), `b1.py` (helpers, المدخل، الفاتحة), `b2.py` – `b4.py` (البقرة ١ - ٢٠),
`b5.py` (البقرة ٢١ - ٣٠), `bh.py` (hashiya headings and notes), `b6.py` (META, evidence, tables, maps,
capsules), `b7.py` (103 cards), `b8.py` (84 questions), `b9.py` (coverage check, hashiya, digits).

Each lesson: «المقصود من الدرس», the hashiya map, then the Baydawi text piece by piece (`matn`), each
followed by a plain explanation (`step`), then tables, notes from the hashiya and a short summary.
**Reviewers:** Bilal approves ID changes and signs off content by approving the PR.
