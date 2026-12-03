# هداية الحكمة (الفن الأول من الطبعيات)

- **Published page:** `mantiq/HidayatHikmaAQU.html` (generated; do not edit by hand)
- **Storage key:** `hidayat-hikma-v1` (also the Supabase `progress.course` value; never change it)
- **Source:** «هداية الحكمة» لأثير الدين الأبهري (ت ٦٦٣هـ) مع حاشية «دراية الحكمة» و«المقدمة المفيدة»،
  مكتبة المدينة، ١٤٤٠هـ/٢٠١٩م (١١٧ صفحة). The set part is the first فن of الطبعيات (ten chapters).
  The rebuttals come from the Urdu teachers' guide «ردّ فلسفه», translated into Arabic for this
  page, and from the حاشية's own notes, with their «الفتاوى الرضوية» references.
- **Page numbering:** «ص» references follow the printed pages of this edition (ص ٤ to ١١٧). The
  clean متن is on ص ٩٠ - ٩٤. Points taken only from «ردّ فلسفه» cite it by name next to the
  nearest book page.
- **Lesson layout (`features.block_kinds`):** each lesson shows the متن first (`matn`, teal),
  then one organised explanation for the student built from the حاشية, the مقدمة and the
  platform's own notes, with no separate sections for each, then «الرد على الفلاسفة» (`radd`,
  purple). The source files still mark where each point came from (`hashiya`, `muq`, `sharh`);
  the step at the end of `h2.py` merges them, orders the lesson and leaves out the detailed
  objections of the محشّون, as Bilal asked. The feature is off for every other book.
- **متن in short pieces:** `content/steps.py` splits each chapter's متن (t9 to t20) where the book
  itself pauses, and puts a short explanation (`step`) right after each piece. It replaces the long
  متن blocks and drops the explanation blocks that became repeats. `figs.py` then places each
  diagram and each الرد right after the piece it answers.
- **Diagrams:** `content/figs.py` draws 12 inline SVG diagrams (الجزء، الهيولى، البرهان السلّمي،
  المكان، الحيز، الحركة، الآن، برهان التطبيق، السبب المنفصل، السلسلة). Each one only pictures a proof
  or example the book or «ردّ فلسفه» already gives, with its page under the drawing. Colours come
  from the page's variables, so they follow light and dark mode.
- **Content files:** `content/h1.py` (المدخل and ماهية الجسم), `h2.py` (عوارض الجسم and the
  closing lessons), `steps.py` (متن pieces), `figs.py` (diagrams and placement), `h3.py` (META, examples, tables, maps, capsules), `h4.py` (cards),
  `h5.py` (questions).
- **Reviewers:** Bilal approves ID changes and signs off content by approving the pull request.

- **Parts (`features.book_parts`):** each chapter carries `part` (and the first chapter of a part
  `part_sub` and `part_pages`). The home page shows one card per part, and the sidebar, progress
  panel and course plan show a heading where the part changes: 1) المقدمة المفيدة, 2) كتاب «هداية الحكمة».
- **Reference رموز (`features.ref_symbols`):** `figs.py` ends by prefixing each «(ص N)» in a lesson
  (not in the متن itself) with its source by page: «مق» المقدمة (ص ٤–٥٥), «ح» الحاشية (ص ٥٦–٨٩), «م» المتن (ص ٩٠+).
  The page shows each رمز as a small chip with a tooltip; the key is in t1 and on the about page.
