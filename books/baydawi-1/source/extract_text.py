# -*- coding: utf-8 -*-
"""استخراج نص «أنوار التنزيل وأسرار التأويل» (تفسير البيضاوي) من الملف المرفوع إلى content/matn.py.

التشغيل:  python3 books/baydawi-1/source/extract_text.py 001.docx books/baydawi-1/content/matn.py
يحتاج pandoc (جُرّب بالإصدار 3.1.3).

الخطوات:
1. pandoc يحول الملف إلى نص، ويُقسم على رؤوس صفحات الشاملة «تفسير البيضاوي = ... - جـ 1(ص: N)»؛ والرأس يسبق
   محتوى الصفحة N. يبدأ النص من «خطبة الكتاب» (ص ٢٣)، وما قبلها مقدمة المحقق (ص ٥ - ٢٠)، وينتهي بتفسير
   الآية ٣٠ من سورة البقرة (ص ٦٩) حيث ينتهي الملف.
2. السطر الذي يلي رأس الصفحة يُوصل بما قبله، لأن الشاملة تقطع الفقرة عند الصفحة.
3. الوحدات: كل عنوان (خطبة الكتاب، اسم السورة، [سورة ... : آية N]) وحدة تبدأ بـ #، ونص الآية الكامل بعد
   العنوان وحدة تبدأ بـ @، وكل فقرة تبدأ بلفظ من الآية نفسها (قول البيضاوي: «لفظ الآية ثم تفسيره») تبدأ
   وحدة جديدة، وكذلك كل فقرة طويلة تبدأ بعد تمام جملة. الشعر والفقرات القصيرة تلحق بما قبلها.
4. الزيادة الوحيدة على النص: لفظ الآية المفسَّر في أول الوحدة، ونص الآية الكامل، يوضعان بين ﴿﴾ ليظهرا بخط
   المصحف؛ ويُعرف لفظ الآية بأنه مشكول ومطابق لنص الآية التي في العنوان، بترتيبه. والأرقام تصير مشرقية.
   وتُحذف نقطة منفردة بعد نص الآية ٦ من البقرة (أثر من الشاملة)، ويُفصل «الم (1)» عن تفسيره في سطر واحد.
لا يُغيَّر حرف من كلام المصنف سوى ذلك.
"""
import re, json, subprocess, sys
src, OUT = sys.argv[1], sys.argv[2]
txt = subprocess.run(["pandoc", src, "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout
txt = txt.replace("‌", "")
parts = re.split(r'تفسير البيضاوي = أنوار التنزيل وأسرار التأويل - جـ 1\(ص: (\d+)\)', txt)
segs = [(int(parts[i]), [l.strip() for l in parts[i + 1].split("\n") if l.strip()]) for i in range(1, len(parts), 2)]
lines = []
for p, l in segs:
    if p < 23: continue
    for j, x in enumerate(l):
        lines.append((p, x, j == 0))
k = [i for i, (p, x, f) in enumerate(lines) if x == "خطبة الكتاب"][0]
lines = lines[k:]

DI = re.compile('[ً-ْٰ]')
def norm(s):
    s = DI.sub('', s); s = re.sub('[إأآٱ]', 'ا', s); s = s.replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub('[^ء-ي ]', '', s); return re.sub(' +', ' ', s).strip()
HDR = re.compile(r'^\[سورة (.+?) \((\d)\) : (?:آية (\d+)|الآيات (\d+) الى (\d+))\]$')
SUR = re.compile(r'^\((\d)\) سورة (.+)$')
AD = "٠١٢٣٤٥٦٧٨٩"
def ar(s): return re.sub(r'\d', lambda m: AD[int(m.group())], s)

units = []
def start(kind, p, text): units.append({"kind": kind, "p": p, "pe": p, "t": text, "pg": [(0, p)]})
def add(p, x):
    u = units[-1]; sep = "" if x[:1] in ".،,:؛" else " "
    u["t"] += sep
    if p != u["pg"][-1][1]: u["pg"].append((len(u["t"]), p))
    u["t"] += x; u["pe"] = p

def lemma_len(x, ayah, lastpos, first):
    toks = x.split(" "); best = 0
    for n in range(1, min(len(toks), 25) + 1):
        cand = norm(" ".join(toks[:n]))
        if not cand: break
        c2 = cand[1:] if cand.startswith("و") and cand[1:] else cand
        if cand in ayah or c2 in ayah: best = n
        else: break
    if not best: return 0
    run = " ".join(toks[:best])
    cand = norm(run); c2 = cand[1:] if cand.startswith("و") else cand
    pos = ayah.find(cand) if cand in ayah else ayah.find(c2)
    if not DI.search(run) or len(cand.replace(" ", "")) < 5 or "…" in " ".join(toks[:best + 3]): return 0
    if not (pos > lastpos or (first and pos >= lastpos)): return 0
    return best, pos

ayah = None; lastpos = -1; first = False
for p, x, pagefirst in lines:
    if HDR.match(x) or SUR.match(x) or x == "خطبة الكتاب":
        start("head", p, x); ayah = "AWAIT" if HDR.match(x) else None; continue
    if ayah == "AWAIT":
        if x == "بسم الله الرحمن الرحيم":          # البقرة: البسملة قبل «الم»
            start("text", p, x); continue
        m = re.match(r'^(الم \(1\)) (.*)$', x)        # «الم (1)» وتفسيره في سطر واحد في الملف
        if m:
            start("ayah", p, m.group(1)); ayah = norm("الم"); lastpos = -1; first = True
            start("text", p, m.group(2)); first = False; lastpos = 0; continue
        start("ayah", p, x); ayah = norm(re.sub(r'\(\d+\)', '', x)); lastpos = -1; first = True; continue
    if x == "." and units[-1]["kind"] == "ayah":      # نقطة منفردة بعد نص الآية ٦
        continue
    midsent = pagefirst and units[-1]["kind"] not in ("head", "ayah") and not units[-1]["t"].rstrip().endswith((".", "؟", "!", ":"))
    if ayah and not midsent:                           # سطر أول الصفحة المكمل لجملة سابقة لا يبدأ وحدة
        r = lemma_len(x, ayah, lastpos, first)
        if r:
            n, lastpos = r; first = False
            toks = x.split(" ")
            start("lemma", p, "﴿" + " ".join(toks[:n]) + "﴾" + (" " + " ".join(toks[n:]) if toks[n:] else ""))
            continue
    prev = units[-1]
    cont = (pagefirst or x[:1] in ".،,:؛" or "…" in x or len(x) < 150 or "…" in prev["t"][-200:]
            or not prev["t"].rstrip().endswith((".", "؟", "!")) or prev["kind"] in ("head", "ayah"))
    if prev["kind"] in ("head", "ayah"):
        start("text", p, x)
    elif cont:
        add(p, x)
    else:
        start("text", p, x)

# تقسيم الفقرات الطويلة عند بداية مسألة جديدة (العبارة تبدأ بها الوحدة الجديدة، ولا يتغير شيء من النص):
SPLIT = [
    # الفاتحة
    "والباء متعلقة بمحذوف", "والاسم عند أصحابنا البصريين", "وإنما قال بسم الله ولم يقل بالله",
    "وقيل علم لذاته المخصوصة", "وإيا ضمير منصوب منفصل", "- آمين- اسم الفعل",
    # الم
    "ثم إن مسمياتها لما كانت عنصر الكلام",
    # البقرة ٢٤ - ٣٠
    "وتَفْعَلُوا جزم ب لَمْ", "والوَقود بالفتح ما توقد به النار", "وضرب المثل اعتماله",
    "والحياة حقيقة في القوة الحساسة", "والملائكة جمع ملأك", "وجاعل: من جعل الذي له مفعولان",
    "وفائدة قوله تعالى هذا للملائكة", "والتسبيح تبعيد الله",
]
for ph in SPLIT:
    hits = [(i, u["t"].find(ph)) for i, u in enumerate(units) if ph in u["t"]]
    assert len(hits) == 1 and units[hits[0][0]]["t"].count(ph) == 1, ph
    i, k = hits[0]; u = units[i]; assert k > 0, ph
    pg1 = [(o, q) for o, q in u["pg"] if o < k]; pg2 = [(0, pg1[-1][1])] + [(o - k, q) for o, q in u["pg"] if o > k]
    a = dict(u, t=u["t"][:k], pg=pg1, pe=pg1[-1][1]); b = dict(u, kind="text", t=u["t"][k:], pg=pg2, p=pg2[0][1])
    units[i:i + 1] = [a, b]

def lit(s): return json.dumps(s, ensure_ascii=False)
L = ['# -*- coding: utf-8 -*-',
     '# نص «أنوار التنزيل وأسرار التأويل» للبيضاوي (جـ ١، ص ٢٣ - ٦٩): خطبة الكتاب، والفاتحة، والبقرة إلى الآية ٣٠،',
     '# كما في الملف المرفوع (طبعة دار إحياء التراث العربي، بيروت ١٤١٨هـ، تحقيق المرعشلي، بترقيم المطبوع).',
     '# هذا الملف مولَّد آلياً بالأداة books/baydawi-1/source/extract_text.py؛ لا يُحرَّر يدوياً.',
     '# كل وحدة: (صفحة البداية، صفحة النهاية، النص). العناوين تبدأ بـ #، ونص الآية الكامل يبدأ بـ @،',
     '# وما بين ﴿﴾ لفظ القرآن الذي يفسّره المصنف؛ وما بين «» في الغالب حديث.',
     'U = [None,']
for u in units:
    t = re.sub(r"\s+", " ", u["t"]).strip()
    if u["kind"] == "head": t = "#" + t
    elif u["kind"] == "ayah":
        m = re.match(r'^(.*?)\s*\((\d+)\)\s*(.*)$', t)
        # آيات ٣ - ٤ من الفاتحة في سطر واحد: ﴿...﴾ (٣) ﴿...﴾ (٤)
        t = "@" + re.sub(r'([^()]+?)\s*\((\d+)\)', lambda mm: "﴿" + mm.group(1).strip() + "﴾ (" + mm.group(2) + ") ", t).strip()
    L.append(' (%d, %d, %s),' % (u["p"], u["pe"], lit(ar(t))))
L.append(']')
open(OUT, "w").write("\n".join(L) + "\n")
print(len(units), "units")
