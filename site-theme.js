/* Site theme for the public pages: dark by default, one choice shared by the whole site.
   Each page's <head> sets data-theme before the first paint (no flash); this file adds the
   moon toggle and, on a first visit with no saved choice, a one-time note that offers
   the light theme. The book pages do the same from platform/templates (dark-default). */
(() => {
  "use strict";
  const KEY = "mudhakarah-theme";
  const INTRO = "mudhakarah-theme-intro";
  const root = document.documentElement;
  const read = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const write = (k, v) => { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } };
  const current = () => (read(KEY) === "light" ? "light" : "dark");

  const MOON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
  let buttons = [];

  function paint() {
    const t = current();
    root.setAttribute("data-theme", t);
    buttons.forEach((b) => {
      b.innerHTML = MOON;
      const label = t === "dark" ? "التبديل إلى الوضع النهاري" : "التبديل إلى الوضع الليلي";
      b.setAttribute("aria-label", label);
      b.title = label;
    });
  }
  function closeIntro() { const d = document.getElementById("thIntro"); if (d) d.remove(); }
  function set(t) { write(KEY, t); paint(); closeIntro(); }

  /* the toggle: a page may place its own [data-theme-toggle]; the shared nav gets one here */
  buttons = Array.from(document.querySelectorAll("[data-theme-toggle]"));
  const nav = document.querySelector("[data-site-nav]");
  if (!buttons.length && nav) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "site-theme-toggle";
    b.setAttribute("data-theme-toggle", "");
    const menu = nav.querySelector(".site-nav-toggle");
    nav.insertBefore(b, menu || null);
    nav.classList.add("has-theme-toggle");
    buttons = [b];
  }
  buttons.forEach((b) => b.addEventListener("click", () => set(current() === "dark" ? "light" : "dark")));
  paint();
  /* another tab or a book page changed the theme */
  window.addEventListener("storage", (e) => { if (e.key === KEY) paint(); });

  /* first visit with no saved theme: say once that the site is dark and offer light */
  if (read(KEY) || read(INTRO) || !write(INTRO, "1")) return;
  const style = document.createElement("style");
  style.textContent =
    '.th-intro{position:fixed;z-index:2147483000;left:50%;bottom:calc(16px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);width:min(420px,calc(100vw - 32px));padding:16px 18px 14px;border-radius:16px;background:#111b2e;color:#e6ebf4;border:1px solid rgba(240,201,107,.45);box-shadow:0 14px 40px rgba(0,0,0,.45);direction:rtl;text-align:right;font-family:"Tajawal","Noto Kufi Arabic",system-ui,sans-serif;animation:th-intro-in .25s ease-out}' +
    '.th-intro-t{margin:0 0 4px;font-family:"Noto Kufi Arabic","Tajawal",sans-serif;font-size:15.5px;font-weight:700;color:#f0c96b}' +
    '.th-intro-p{margin:0 0 12px;font-size:14.5px;line-height:1.75;color:#c9d3e3}' +
    '.th-intro-b{display:flex;flex-wrap:wrap;gap:8px}' +
    '.th-intro-b button{flex:1 1 140px;min-height:42px;padding:8px 12px;border-radius:10px;font:700 14px "Tajawal","Noto Kufi Arabic",system-ui,sans-serif;cursor:pointer}' +
    '.th-intro-light{border:0;background:linear-gradient(180deg,#f3d27e,#c9972b);color:#2a1d02}' +
    '.th-intro-dark{border:1px solid rgba(240,201,107,.45);background:transparent;color:#e6ebf4}' +
    '.th-intro-b button:focus-visible{outline:3px solid #f0c96b;outline-offset:2px}' +
    '@keyframes th-intro-in{from{opacity:0;transform:translate(-50%,12px)}to{opacity:1;transform:translateX(-50%)}}' +
    '@media (prefers-reduced-motion:reduce){.th-intro{animation:none}}';
  document.head.appendChild(style);
  const d = document.createElement("div");
  d.id = "thIntro";
  d.className = "th-intro";
  d.setAttribute("role", "dialog");
  d.setAttribute("aria-labelledby", "thIntroT");
  d.innerHTML = '<p class="th-intro-t" id="thIntroT">المنصة الآن بالوضع الليلي</p><p class="th-intro-p">هل تفضّل الوضع النهاري؟ يمكنك تغيير الوضع في أي وقت من زر القمر أعلى الصفحة.</p><div class="th-intro-b"><button type="button" class="th-intro-light" data-v="light">التبديل إلى النهاري</button><button type="button" class="th-intro-dark" data-v="dark">البقاء على الليلي</button></div>';
  d.addEventListener("click", (e) => { const v = e.target.dataset && e.target.dataset.v; if (v) set(v); });
  setTimeout(() => document.body.appendChild(d), 700);
})();
