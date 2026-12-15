# -*- coding: utf-8 -*-
# خطوة أخيرة: (١) التحقق من أن نص الهداية كله (الوحدات ١ - آخرها) مستعمل في الدروس مرة واحدة وبالترتيب،
# (٢) تحويل الأرقام اللاتينية في نصوص المنصة إلى أرقام عربية مشرقية، دون المعرّفات.

def _check_coverage():
    seen = []
    for a, b in _USED:
        seen.extend(range(a, b + 1))
    want = list(range(1, len(U)))
    assert seen == want, "نص الهداية غير مستوفى بالترتيب: %r" % sorted(set(want) ^ set(seen))[:10]
_check_coverage()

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

CH1, CH2, CH3, CH4, CH5, CH6, CH7, CH8 = (_ar(c) for c in (CH1, CH2, CH3, CH4, CH5, CH6, CH7, CH8))
META, EX, TB, MM, CAPS, FC, QRAW = (_ar(v) for v in (META, EX, TB, MM, CAPS, FC, QRAW))
