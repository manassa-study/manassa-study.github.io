"""Dark is the site default: a visitor with no saved theme sees dark (from the first paint),
gets a one-time note offering light, and keeps any theme already saved."""
import contextlib
import functools
import http.server
import threading
from pathlib import Path

import pytest

from pagekit import STORAGE_KEY, block_outside, seed_script

REPO = Path(__file__).resolve().parents[2]
PUBLIC = ("index.html", "about.html", "portal.html", "Tafseer/index.html")


@contextlib.contextmanager
def _serve_repo():
    handler = functools.partial(_Quiet, directory=str(REPO))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}/"
    finally:
        httpd.shutdown()


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def site_url():
    with _serve_repo() as url:
        yield url


@pytest.fixture
def context(browser):
    ctxs = []

    def _new(color_scheme="light", init=None):
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, color_scheme=color_scheme)
        block_outside(ctx, [])
        if init:
            ctx.add_init_script(init)
        ctxs.append(ctx)
        return ctx
    yield _new
    for c in ctxs:
        c.close()


def _theme(page):
    return page.evaluate("document.documentElement.getAttribute('data-theme')")


# --- book pages (built from platform/templates) ---------------------------------------

# the theme when the first visible element of the body is parsed (the theme script sits
# in the head of the public pages and at the very top of the body of the book pages)
BODY_THEME = ("new MutationObserver(function(m,o){var b=document.body;"
              "if(b&&b.querySelector(':scope > :not(script):not(style):not(link):not(meta):not(template)')){"
              "window.__bodyTheme=document.documentElement.getAttribute('data-theme');o.disconnect()}})"
              ".observe(document,{childList:true,subtree:true});")


def test_book_page_is_dark_before_the_body_is_parsed(context, page_url):
    page = context(init=seed_script(welcome_seen=True) + BODY_THEME).new_page()
    page.goto(page_url)
    assert page.evaluate("window.__bodyTheme") == "dark"
    assert _theme(page) == "dark"


def test_book_page_shows_the_note_once_and_switches_to_light(context, page_url):
    ctx = context(init=seed_script(welcome_seen=True, theme_intro_seen=False))
    page = ctx.new_page()
    page.goto(page_url)
    note = page.locator("#thIntro")
    note.wait_for()
    assert "الوضع الليلي" in note.inner_text()
    assert "في أي وقت" in note.inner_text()
    note.locator("[data-v=light]").click()
    assert _theme(page) == "light"
    assert page.locator("#thIntro").count() == 0
    assert page.evaluate("localStorage.getItem('mudhakarah-theme')") == "light"
    assert page.evaluate(f"JSON.parse(localStorage.getItem('{STORAGE_KEY}')).theme") == "light"
    page.reload()
    page.wait_for_timeout(1000)
    assert _theme(page) == "light"
    assert page.locator("#thIntro").count() == 0


def test_book_page_note_is_not_shown_again_when_ignored(context, page_url):
    ctx = context(init=seed_script(welcome_seen=True, theme_intro_seen=False))
    page = ctx.new_page()
    page.goto(page_url)
    page.locator("#thIntro").wait_for()
    page.reload()
    page.wait_for_timeout(1000)
    assert page.locator("#thIntro").count() == 0
    assert _theme(page) == "dark"


def test_book_page_keeps_a_saved_light_theme_and_shows_no_note(context, page_url):
    ctx = context(init=seed_script({"theme": "light"}, welcome_seen=True, theme_intro_seen=False))
    page = ctx.new_page()
    page.goto(page_url)
    page.wait_for_timeout(1000)
    assert _theme(page) == "light"
    assert page.locator("#thIntro").count() == 0


def test_book_page_toggle_flips_from_the_dark_default(context, page_url):
    page = context(init=seed_script(welcome_seen=True)).new_page()
    page.goto(page_url)
    assert _theme(page) == "dark"
    page.click("#themeBtn")
    assert _theme(page) == "light"
    page.click("#themeBtn")
    assert _theme(page) == "dark"


# --- public pages (site-theme.js) -----------------------------------------------------

@pytest.mark.parametrize("path", PUBLIC)
def test_public_page_defaults_to_dark_and_has_a_toggle(context, site_url, path):
    page = context(init="localStorage.setItem('mudhakarah-theme-intro','1')").new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(site_url + path)
    assert _theme(page) == "dark"
    page.click(".site-theme-toggle")
    assert _theme(page) == "light"
    page.reload()
    assert _theme(page) == "light"
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors


def test_public_page_note_offers_light_once(context, site_url):
    page = context(color_scheme="light").new_page()
    page.goto(site_url + "index.html")
    note = page.locator("#thIntro")
    note.wait_for()
    note.locator("[data-v=dark]").click()
    assert _theme(page) == "dark"
    assert page.evaluate("localStorage.getItem('mudhakarah-theme')") == "dark"
    page.goto(site_url + "about.html")
    page.wait_for_timeout(1000)
    assert page.locator("#thIntro").count() == 0


def test_a_book_with_no_saved_theme_follows_the_site_choice(context, page_url):
    book = context(init=seed_script(welcome_seen=True) + "localStorage.setItem('mudhakarah-theme','light');").new_page()
    book.goto(page_url)
    assert _theme(book) == "light"
    book.click("#themeBtn")
    assert _theme(book) == "dark"
    assert book.evaluate("localStorage.getItem('mudhakarah-theme')") == "dark"


def test_public_page_is_dark_before_the_body_is_parsed(context, site_url):
    page = context(init="localStorage.setItem('mudhakarah-theme-intro','1');" + BODY_THEME).new_page()
    page.goto(site_url + "index.html")
    assert page.evaluate("window.__bodyTheme") == "dark"
