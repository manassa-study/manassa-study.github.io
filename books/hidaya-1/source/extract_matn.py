# -*- coding: utf-8 -*-
"""استخراج نص «الهداية» من الملف المرفوع (HIDAYA PART 1.docx) إلى content/matn.py.

التشغيل:  python3 books/hidaya-1/source/extract_matn.py "HIDAYA PART 1.docx" books/hidaya-1/content/matn.py
يحتاج pandoc (جُرّب بالإصدار 3.1.3).

الخطوات:
1. pandoc يحول الملف إلى نص، ويُقسم على رؤوس صفحات الشاملة «الهداية في شرح بداية المبتدي - جـ 1(ص: N)»؛
   والرأس يسبق محتوى الصفحة N. يبدأ النص من ص 14 (الخطبة)؛ وما قبلها مقدمة الطبعة وترجمة المؤلف.
2. تصنيف علامات التنصيص "": المفتوحة والمغلقة بحسب ما حولها، مع تصحيحات يدوية مثبتة أدناه (FIX، seq، stray).
   ما سبقه ذكر النبي ﷺ أو صحابي فهو حديث أو أثر ويبقى بين ""، والباقي عبارة متن «بداية المبتدي» فتصير «».
   HFIX_H و HFIX_M تصحيحات يدوية لهذا التصنيف بعد المراجعة.
3. {} تصير ﴿﴾، والأرقام تصير مشرقية.
4. التقسيم إلى وحدات: عند بداية كل عبارة متن (مع «قال:» قبلها)، وعند العناوين، وعند عبارات مثبتة في القائمة.
لا يُغيَّر حرف من النص سوى ما سبق، وما في FIXUPS (مراجع الآيات التي أضافها محقق الطبعة، وثلاثة أخطاء مطبعية
صُحّحت بقراءة طبعة كراتشي مع حاشية اللكنوي).
"""
import re, json, subprocess, sys
src, OUT = sys.argv[1], sys.argv[2]
txt = subprocess.run(["pandoc", src, "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout
txt = txt.replace("‌", "")
parts = re.split(r'الهداية في شرح بداية المبتدي - جـ 1\(ص: (\d+)\)', txt)
segs = []
for i in range(1, len(parts), 2):
    page = int(parts[i]); body = parts[i+1]
    lines = [l.strip() for l in body.split("\n") if l.strip()]
    segs.append([page, lines])

# ── تصنيف علامات التنصيص
import json,re
body=""
for p,lines in segs:
    if p<14: continue
    body+=" ".join(lines)+" "
FIX={11738:"o",24873:"c",25190:"c"}
pos=[m.start() for m in re.finditer('"',body)]
kinds=[]
for i in pos:
    a=body[i-1]; b=body[i+1]
    o=(a in " :(،{[") and not b.isspace(); c=(not a.isspace()) and (b in ' .،:)]}"')
    kinds.append(FIX.get(i, "o" if o and not c else "c" if c and not o else "?"))
seq=kinds
# manual: index 518 -> c ; 462,725 stray
seq[518]="c"; seq[708]="c"
stray={462,725}
pairs=[];st=None
for k,i in enumerate(pos):
    if k in stray: continue
    if seq[k]=="o":
        assert st is None,(k,body[i-40:i+20]); st=i
    else:
        assert st is not None,(k,body[i-40:i+20]); pairs.append((st,i)); st=None
SPEECH=re.compile(r'(عليه الصلاة والسلام|صلى الله عليه وسلم|عليه السلام|رضي الله عن\w*|رضي الله تعالى عن\w*|الصلا والسلام)\s*(?:قال|فقال|لبلال|لعائشة|لأم سلمة|لابني أبي مليكة|لأنس|في الوتر|في البحر|فيه|في حديث الأعرابي|لابن مسعود)?[^"]{0,25}:?\s*$')
res=[]
for a,b in pairs:
    pre=body[max(0,a-60):a]
    kind="h" if SPEECH.search(pre) else "m"
    res.append((a,b,kind))

# ── توليد الوحدات
HEAD=re.compile(r'^(كتاب الطهارات|كتاب الصلاة|باب .*|فصل( في .*)?)$')
# build body from p14 with page offsets and heading positions
body="";pages=[];heads=[]
for p,lines in segs:
    if p<14: continue
    pages.append((len(body),p))
    for l in lines:
        if HEAD.match(l) and len(l)<60:
            heads.append((len(body),l)); body+="\u0001"+l+"\u0001 "
        else:
            body+=l+" "
d={"pairs":res,"stray":[pos[k] for k in stray]}
# recompute pairs on this body: quote positions shift because of heading markers; redo via text search order
qpos=[m.start() for m in re.finditer('"',body)]
old=[m.start() for m in re.finditer('"',"".join(" ".join(l) +" " for p,l in segs if p>=14))]
assert len(qpos)==len(old)
mp=dict(zip(old,qpos))
pairs=[(mp[a],mp[b],k) for a,b,k in d["pairs"]]; stray={mp[x] for x in d["stray"]}
HFIX_H=["ما دون سرته","فإن الإمام يقولها","وأبد","المضمضة والاستنشاق","هذا وضوء من يضاعف","هذا وضوئي ووضوء","ما بين هذين الوقتين","وما نقصت من هذا","قل التحيات لله","من يرد الله به خيرا"]
HFIX_M=["ومسح الأذنين","فإن توضئوا حين تطلع","ويجوز فيه الحجر","ولا بأس بأن يصلي في هذين","فإن لم يفعل فحسن","فإن صلى قائما أجزأه","ويحذف التكبير","ولا يرفع رأسه ولا ينكسه","وسجد على أنفه","فإن اقتصر على أحدهما","وإذا رفع رأسه من السجدة","ووضع يديه على فخذيه","ولا يدعو بما يشبه"]
P=[]
for a,b,k in pairs:
    inner=body[a+1:b].strip()
    if any(inner.startswith(x) for x in HFIX_H): k="h"
    if any(inner.startswith(x) for x in HFIX_M): k="m"
    P.append((a,b,k))
# transform text
out=[];last=0;rep={}
for a,b,k in P:
    if k=="m": rep[a]="«"; rep[b]="»"
for s in stray: rep[s]=""
chars=list(body)
for i,c in rep.items(): chars[i]=c
t="".join(chars)
t=t.replace(" »","» ").replace("{","﴿").replace("}","﴾")
AD="٠١٢٣٤٥٦٧٨٩"
t=re.sub(r'\d',lambda m:AD[int(m.group())],t)
# t has same length except stray removal ("" ) -> fix offsets: map by building index
# rebuild with offsets: simpler compute new index map
idx=[];n=0
for i,c in enumerate(chars):
    idx.append(n); n+=len(c)
idx.append(n)
pages2=[(idx[o],p) for o,p in pages]
heads2=[(idx[o],h) for o,h in heads]
# units: boundaries at matn opens
bounds=set()
for a,b,k in P:
    if k!="m": continue
    s=idx[a]
    pre=t[max(0,s-6):s]
    m=re.search(r'قال:?\s*$',pre)
    if m: s=s-(len(pre)-m.start())
    bounds.add(s)
for o,h in heads2:
    bounds.add(o); bounds.add(o+len(h)+3)
for o,p in pages2[:1]: bounds.add(o)
for ph in ["بسم الله الرحمن الرحيم الحمد لله الذي أعلى","وقد جرى علي الوعد","ولو قاء متفرقا","ومتى يصير الماء مستعملا","وحاصله: أن طهارة المعذور","ثم ما يطهر جلده بالدباغ","وأماالكلام في القراءة فوجه"]:
    k=t.find(ph); assert k>0 and t.find(ph,k+1)<0, ph; bounds.add(k)
B=sorted(bounds)
# merge too-close boundaries
B2=[]
for x in B:
    if B2 and x-B2[-1]<14 and t[B2[-1]]!="\u0001": continue
    B2.append(x)
B2.append(len(t))
units=[]
for i in range(len(B2)-1):
    s,e=B2[i],B2[i+1]
    seg=t[s:e]
    pg=[p for o,p in pages2 if o<=s][-1]; pe=[p for o,p in pages2 if o<e][-1]
    units.append({"s":s,"e":e,"p":pg,"pe":pe,"head":seg.startswith("\u0001")})
# تصحيح مراجع الآيات التي بين [] (من عمل محقق الطبعة لا من كلام المصنف)،
# وأخطاء مطبعية في الملف صُحّحت بقراءة طبعة إدارة القرآن (كراتشي ١٤١٧هـ، مع حاشية اللكنوي)، والصفحة منها:
FIXUPS = [("[لأعراف:", "[الأعراف:"),
          ("«إلى ما لأن من الأنف", "«إلى ما لان من الأنف"),            # كراتشي ص ١١٣
          ("«ولا يجوز المسح على الجبائر", "«ويجوز المسح على الجبائر"),   # كراتشي ص ٢٠٣، والتعليل بعده للجواز
          ("وبطنهاه وظهرها", "وبطنها وظهرها")]                          # كراتشي ص ٢٩٢
def lit(s): return json.dumps(s, ensure_ascii=False)
L=['# -*- coding: utf-8 -*-',
   '# نص «الهداية» (جـ ١، ص ١٤ - ٥٩) كما في الملف المرفوع (طبعة دار إحياء التراث العربي، ١٤٢٥هـ، بترقيم المطبوع).',
   '# هذا الملف مولَّد آلياً من الملف المرفوع بالأداة books/hidaya-1/source/extract_matn.py؛ لا يُحرَّر يدوياً.',
   '# كل وحدة: (صفحة البداية، صفحة النهاية، النص). الوحدة تبدأ عند مسألة من متن «بداية المبتدي».',
   '# ما بين «» متن «بداية المبتدي»، وما بين "" حديث أو أثر، و﴿﴾ آية؛ والباقي شرح صاحب الهداية.',
   '# العناوين (كتاب/باب/فصل) وحدات مستقلة تبدأ بـ #.',
   'U = [None,']
for u in units:
    seg=t[u["s"]:u["e"]]
    if u["head"]:
        seg="#"+seg.replace("\u0001","").strip()
    else:
        seg=seg.replace("\u0001","").strip()
    seg=re.sub(r"\s+"," ",seg)
    for x, y in FIXUPS: seg=seg.replace(x, y)
    L.append(f' ({u["p"]}, {u["pe"]}, {lit(seg)}),')
L.append(']')
open(OUT,"w").write("\n".join(L)+"\n")
