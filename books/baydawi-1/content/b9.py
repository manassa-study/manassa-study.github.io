# -*- coding: utf-8 -*-
# خطوة أخيرة: (١) التحقق من أن نص البيضاوي كله (غير العناوين) مستعمل في الدروس مرة واحدة وبالترتيب،
# (٢) إضافة صناديق حاشية «مقصود الناوي»، (٣) خطة كل درس، (٤) تحويل الأرقام اللاتينية إلى أرقام عربية مشرقية.

def _check_coverage():
    seen = []
    for a, b in _USED:
        seen.extend(i for i in range(a, b + 1) if not U[i][2].startswith("#"))
    want = [i for i in range(1, len(U)) if not U[i][2].startswith("#")]
    assert seen == want, "نص البيضاوي غير مستوفى بالترتيب: %r" % sorted(set(want) ^ set(seen))[:10]
_check_coverage()

_CHS = (CH1, CH2, CH3, CH4, CH5, CH6, CH7)
_add_hashiya(_CHS)

# خطة الدرس: ترقيم قطع النص، وسطر «خطة الدرس» في «المقصود من الدرس».
_ORD = "١٢٣٤٥٦٧٨٩"
for _c in _CHS:
    for _s in _c["sections"]:
        for _t in _s["topics"]:
            _plan = []
            for _b in _t["blocks"]:
                if _b.get("kind") == "matn":
                    _n = len(_plan)
                    _b["label"] = "%s. %s" % (_ORD[_n] if _n < 9 else _n + 1, _b["label"])
                    _plan.append(_b["label"])
            _aim = _t["blocks"][0]
            if len(_plan) > 1 and _aim.get("label") == "المقصود من الدرس":
                _aim["list"] = _aim["list"] + ["خطة الدرس: " + "، ثم ".join(_plan) + "."]

_DIG = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_KEEP = {"id", "topic", "type", "symbol"}

def _ar(x, key=None):
    if isinstance(x, str):
        return x if key in _KEEP else x.translate(_DIG)
    if isinstance(x, list):
        return [_ar(v) for v in x]
    if isinstance(x, tuple):
        return tuple(_ar(v) for v in x)
    if isinstance(x, dict):
        return {k: _ar(v, k) for k, v in x.items()}
    return x

CH1, CH2, CH3, CH4, CH5, CH6, CH7 = (_ar(c) for c in _CHS)
META, EX, TB, MM, CAPS, FC, QRAW = (_ar(v) for v in (META, EX, TB, MM, CAPS, FC, QRAW))
