"""Dark is the site default (browser behaviour is in tests/browser/test_dark_default.py).

Every page sets data-theme before the body is painted, from the visitor's saved choice or
"dark"; no page follows the operating system's colour scheme any more; the public pages
load the shared toggle and first-visit note (site-theme.js), and the book pages carry the
same note from the template."""
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
HEAD = ('<script>(function(){var t;try{t=localStorage.getItem("mudhakarah-theme")}catch(e){}'
        'document.documentElement.setAttribute("data-theme",t==="light"?"light":"dark")})()</script>')
PUBLIC = ("index.html", "fiqh.html", "hadith.html", "mantiq.html", "tazkiya.html", "aqeedah.html", "about.html", "team.html", "privacy.html",
          "portal.html", "Tafseer/index.html", "Tafseer/privacy.html", "Tafseer/summary.html")
STUBS = ("404.html", "Tafseer/hadith.html", "Tafseer/admin.html", "aqeedah/NurMubin2AQU.html")
CSS = ("public-pages.css", "portal.css")
NOTE = ("المنصة الآن بالوضع الليلي",
        "هل تفضّل الوضع النهاري؟ يمكنك تغيير الوضع في أي وقت من زر القمر أعلى الصفحة.",
        "التبديل إلى النهاري", "البقاء على الليلي")
BOOK_PAGES = sorted(json.loads(p.read_text(encoding="utf-8"))["output"] for p in (REPO / "books").glob("*/book.json"))


@pytest.mark.parametrize("name", PUBLIC + STUBS)
def test_page_sets_the_theme_in_its_head_and_ignores_the_system_scheme(name):
    text = (REPO / name).read_text(encoding="utf-8")
    head = text.split("</head>", 1)[0]
    assert HEAD in head
    assert head.index(HEAD) < head.find("<style") or "<style" not in head
    assert "prefers-color-scheme" not in text


@pytest.mark.parametrize("name", PUBLIC)
def test_public_page_loads_the_toggle_and_note(name):
    assert '<script src="/site-theme.js" defer></script>' in (REPO / name).read_text(encoding="utf-8")


@pytest.mark.parametrize("name", CSS)
def test_shared_styles_ignore_the_system_scheme(name):
    text = (REPO / name).read_text(encoding="utf-8")
    assert "prefers-color-scheme" not in text
    assert ':root[data-theme="dark"]' in text


@pytest.mark.parametrize("name", BOOK_PAGES)
def test_book_page_defaults_to_dark_and_carries_the_note(name):
    text = (REPO / name).read_text(encoding="utf-8")
    assert len(re.findall(r"/\* dark-default:start", text)) == len(re.findall(r"/\* dark-default:end \*/", text)) == 4
    assert '_t=_t==="light"?"light":"dark";' in text
    for words in NOTE:
        assert words in text


def test_public_note_matches_the_book_pages():
    script = (REPO / "site-theme.js").read_text(encoding="utf-8")
    app = (REPO / "platform" / "templates" / "partials" / "app.js.j2").read_text(encoding="utf-8")
    for words in NOTE:
        assert words in script and words in app
    for key in ('"mudhakarah-theme"', '"mudhakarah-theme-intro"'):
        assert key in script and key in app
