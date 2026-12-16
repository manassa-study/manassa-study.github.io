# -*- coding: utf-8 -*-
"""يكتب content/matn.py من النص المصحَّح source/text.txt، ويقيس قربه من ملف الوورد المرفوع.

التشغيل:
  python3 -I books/minhaj-1/source/make_matn.py books/minhaj-1/source/text.txt books/minhaj-1/content/matn.py [book.docx]

صيغة text.txt:
- سطر «== N» يعني أن ما بعده يبدأ في الصفحة N من طبعة دار المنهاج (وقد يقع في وسط فقرة).
- سطر يبدأ بـ # عنوان (وحدة وحده).
- السطر الفارغ يفصل بين الوحدات؛ وكل وحدة (صفحة البداية، صفحة النهاية، النص).

لماذا نص مصحَّح؟ الملف المرفوع مسح ضوئي (OCR) لطبعة دار المنهاج، فيه كلمات من الهامش دخلت في المتن
(مثل «6» و«الدين» و«ونقمته» و«فاته» في غير موضعها)، وآيات مكسورة، وحواشي التخريج ملتصقة بآخر كل صفحة.
فنُقل المتن صفحةً صفحة، وحُذفت الحواشي (يُستفاد منها في الشرح)، وأُعيدت الكلمات المنقولة إلى مواضعها،
وكُتبت الآيات بنصها بين ﴿﴾. وعند الحاجة رُوجعت طبعة مؤسسة الرسالة (المكتبة الشاملة/الجامع) لفهم المواضع
الناقصة فقط، ولم يُؤخذ منها لفظ يخالف طبعة دار المنهاج.

إذا أُعطي مسار الوورد، يقيس السكربت لكل صفحة نسبة كلمات النص المصحَّح الموجودة في نص المسح لتلك الصفحة
(وما يجاورها)، ويفشل إن نزلت عن الحد؛ فلا يدخل المتن كلام غير موجود في الكتاب.
"""
import json, re, sys, zipfile

SRC, OUT = sys.argv[1], sys.argv[2]
DOCX = sys.argv[3] if len(sys.argv) > 3 else None

units, cur, page = [], None, None
for line in open(SRC, encoding="utf-8").read().split("\n"):
    m = re.match(r"^== (\d+)$", line)
    if m:
        page = int(m.group(1))
        if cur: cur["pages"].append(page)
        continue
    if not line.strip():
        if cur: units.append(cur); cur = None
        continue
    if line.startswith("#"):
        if cur: units.append(cur)
        units.append({"p": page, "pages": [page], "t": line.strip()}); cur = None
        continue
    if cur is None:
        cur = {"p": page, "pages": [page], "t": line.strip()}
    else:
        cur["t"] += " " + line.strip()
if cur: units.append(cur)

AD = "٠١٢٣٤٥٦٧٨٩"
def ar(s): return re.sub(r"\d", lambda m: AD[int(m.group())], s)

def lit(s): return json.dumps(s, ensure_ascii=False)
L = ['# -*- coding: utf-8 -*-',
     '# متن «منهاج العابدين إلى جنة رب العالمين» للإمام الغزالي (ص ٣٥ - ٦٤): خطبة الكتاب، والعقبة الأولى (العلم)، والعقبة الثانية (التوبة)،',
     '# بترقيم طبعة دار المنهاج (بيروت ١٤٢٧هـ، عناية بوجمعة عبد القادر مكري) كما في الملف المرفوع.',
     '# هذا الملف مولَّد بالأداة books/minhaj-1/source/make_matn.py من source/text.txt؛ لا يُحرَّر يدوياً.',
     '# كل وحدة: (صفحة البداية، صفحة النهاية، النص). العناوين تبدأ بـ #، وما بين ﴿﴾ قرآن، وما بين «» في الغالب حديث.',
     'U = [None,']
for u in units:
    L.append(' (%d, %d, %s),' % (u["p"], max(u["pages"]), lit(ar(re.sub(r"\s+", " ", u["t"])))))
L.append(']')
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(len(units), "units")

if DOCX:
    x = zipfile.ZipFile(DOCX).read("word/document.xml").decode()
    pages = []
    for pg in re.split(r'<w:br w:type="page"/>', x):
        pages.append(" ".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))
                              for p in re.findall(r"<w:p[ >].*?</w:p>", pg, flags=re.S)))
    DI = re.compile("[ً-ْٰـ]")
    def toks(s):
        s = DI.sub("", s); s = re.sub("[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
        return [t for t in re.sub("[^ء-ي ]", " ", s).split() if len(t) > 1]
    bypage = {}
    page = None
    for line in open(SRC, encoding="utf-8").read().split("\n"):
        m = re.match(r"^== (\d+)$", line)
        if m: page = int(m.group(1)); continue
        bypage.setdefault(page, []).extend(toks(line))
    worst = 1
    for p, ws in sorted(bypage.items()):
        ocr = set()
        for q in (p - 1, p, p + 1):           # الصفحة المطبوعة N هي الصفحة N - 1 في الملف (يبدأ العد من 0)
            if 0 <= q - 1 < len(pages): ocr |= set(toks(pages[q - 1]))
        hit = sum(1 for w in ws if w in ocr) / max(1, len(ws))
        worst = min(worst, hit)
        print("ص %d: %d كلمة، %.1f%% منها في المسح" % (p, len(ws), 100 * hit))
    assert worst >= 0.93, "صفحة بعيدة عن المسح: راجع النص"
