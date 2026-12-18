# -*- coding: utf-8 -*-
"""يوسّع رموز الآيات في النص المصحَّح إلى لفظ المصحف المضبوط.

الرمز: {س:آ|أول الكلمات|آخر الكلمات} أو {س:آ-آ|...|...}، ويُكتب داخل ﴿﴾.
يؤخذ اللفظ من ملف القرآن (ara-quransimple.json من fawazahmed0/quran-api) من الكلمة التي تبدأ بها
«أول الكلمات» إلى الكلمة التي تنتهي بها «آخر الكلمات»، فلا يُكتب لفظ آية بيد.
"""
import json, re, sys
DI = re.compile("[\u064B-\u0652\u0670\u0640\u06E1\u06DF\u06E5\u06E6]")
def norm(w):
    w = DI.sub("", w)
    w = re.sub("[إأآٱ]", "ا", w).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub("[^ء-ي]", "", w)
def load(path):
    Q = {}
    for v in json.load(open(path, encoding="utf-8"))["quran"]:
        Q[(v["chapter"], v["verse"])] = v["text"]
    return Q
def piece(Q, ref, a, b):
    s, vs = ref.split(":")
    v1, v2 = (vs.split("-") + [vs])[:2]
    words = []
    for v in range(int(v1), int(v2) + 1):
        words += Q[(int(s), v)].split()
    N = [norm(w) for w in words]
    def find(ph, start=0, last=False):
        p = [norm(x) for x in ph.split()]
        hits = [i for i in range(start, len(N) - len(p) + 1) if all(N[i + k] == p[k] for k in range(len(p)))]
        assert hits, "لم توجد %r في %s" % (ph, ref)
        return hits[0] + len(p) - 1 if last else hits[0]
    i = find(a) if a else 0
    j = find(b, i, last=True) if b else len(words) - 1
    return " ".join(words[i:j + 1])
def expand(text, Q):
    return re.sub(r"\{(\d+:[\d-]+)\|([^|}]*)\|([^|}]*)\}", lambda m: piece(Q, m.group(1), m.group(2).strip(), m.group(3).strip()), text)
if __name__ == "__main__":
    Q = load(sys.argv[1])
    src = open(sys.argv[2], encoding="utf-8").read()
    open(sys.argv[3], "w", encoding="utf-8").write(expand(src, Q))
