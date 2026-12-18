# -*- coding: utf-8 -*-
"""يكتب content/matn.py من النص المصحَّح source/text.src.txt، ويقيس قربه من ملف الوورد المرفوع.

التشغيل:
  python3 -I books/nur-mubin-1/source/make_matn.py books/nur-mubin-1/source/text.src.txt books/nur-mubin-1/content/matn.py QURAN.json [book.docx]

QURAN.json: ara-quransimple.json من https://github.com/fawazahmed0/quran-api (الفرع 1، editions/).
تُوسَّع رموز الآيات {سورة:آية|أول|آخر} بلفظ المصحف المضبوط من هذا الملف (source/ayat.py)، فلا يُكتب لفظ آية بيد.

صيغة text.src.txt:
- سطر «== N» يعني أن ما بعده يبدأ في الصفحة N من طبعة دار الإمام ابن عرفة (وقد يقع في وسط فقرة).
- سطر يبدأ بـ # عنوان (وحدة وحده).
- السطر الفارغ يفصل بين الوحدات؛ وكل وحدة (صفحة البداية، صفحة النهاية، النص).

لماذا نص مصحَّح؟ الملف المرفوع مسح ضوئي (OCR) لطبعة نزار حمادي، فيه رؤوس الصفحات وأرقامها، وحروف شاردة،
وحواشي المحقق (وأكثرها من «التسهيل» لابن جزي) ملتصقة بآخر كل صفحة وأحياناً في وسطها، وآيات مكسورة.
فنُقل المتن صفحةً صفحة بلا تشكيل (الشكل في المسح كثير الخطأ)، وحُذفت الحواشي (يُستفاد منها في الشرح)،
وأُخذت الآيات من المصحف. وما بين [ ] كلمة سقطت من المسح وأُثبتت من السياق.

إذا أُعطي مسار الوورد، يقيس السكربت لكل صفحة نسبة كلمات النص المصحَّح (بلا الآيات، فهي من المصحف) الموجودة في نص المسح لتلك الصفحة
(وما يجاورها)، ويفشل إن نزلت عن الحد؛ فلا يدخل المتن كلام غير موجود في الكتاب.
"""
import json, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ayat

SRC, OUT, QURAN = sys.argv[1], sys.argv[2], sys.argv[3]
DOCX = sys.argv[4] if len(sys.argv) > 4 else None
TEXT = ayat.expand(open(SRC, encoding="utf-8").read(), ayat.load(QURAN))

units, cur, page = [], None, None
for line in TEXT.split("\n"):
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
     '# متن «النور المبين في قواعد عقائد الدين» لابن جزي (ص ٢١ - ٨٦): مقدمة المصنف، والقاعدة الأولى في الإلهيات، والقاعدة الثانية في الأنبياء والملائكة والأئمة والصحابة،',
     '# بترقيم طبعة دار الإمام ابن عرفة (تونس) والمركز العربي للكتاب (الشارقة) ١٤٣٦هـ/٢٠١٥م، عناية نزار حمادي، كما في الملف المرفوع.',
     '# هذا الملف مولَّد بالأداة books/nur-mubin-1/source/make_matn.py من source/text.src.txt؛ لا يُحرَّر يدوياً.',
     '# كل وحدة: (صفحة البداية، صفحة النهاية، النص). العناوين تبدأ بـ #، وما بين ﴿﴾ قرآن من المصحف، وما بين «» في الغالب حديث.',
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
        pg = re.sub(r"<w:br/>|<w:tab/>", "<w:t> </w:t>", pg)      # فواصل الأسطر في المسح تفصل الكلمات
        pages.append(" ".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))
                              for p in re.findall(r"<w:p[ >].*?</w:p>", pg, flags=re.S)))
    DI = re.compile("[ً-ْٰـ]")
    def toks(s):
        s = DI.sub("", s); s = re.sub("[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
        return [t for t in re.sub("[^ء-ي ]", " ", s).split() if len(t) > 1]
    bypage = {}
    page = None
    for line in TEXT.split("\n"):
        m = re.match(r"^== (\d+)$", line)
        if m: page = int(m.group(1)); continue
        bypage.setdefault(page, []).extend(toks(re.sub(r"﴿[^﴾]*﴾", " ", line)))   # الآيات من المصحف لا من المسح
    worst = 1
    for p, ws in sorted(bypage.items()):
        ocr = set()
        for q in (p - 1, p, p + 1):           # الصفحة المطبوعة N هي الصفحة N + 1 في الملف (يبدأ العد من 0)
            if 0 <= q + 1 < len(pages): ocr |= set(toks(pages[q + 1]))
        hit = sum(1 for w in ws if w in ocr) / max(1, len(ws))
        worst = min(worst, hit)
        print("ص %d: %d كلمة، %.1f%% منها في المسح" % (p, len(ws), 100 * hit))
    assert worst >= 0.95, "صفحة بعيدة عن المسح: راجع النص"   # أدنى صفحة ٩٥٫٧٪ (ص ٨٢)
