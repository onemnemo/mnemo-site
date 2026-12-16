"""Builds roadmap.html and download.html from the landing page's head, navbar and footer,
and points the landing page's Roadmap and Download links at them."""
import re

import os
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/"
REL = "https://github.com/onemnemo/mnemo/releases/latest"
GH = "https://github.com/onemnemo/mnemo"

idx = open(SITE + "index.html", encoding="utf-8").read()

# Landing page: its links now go to the new pages
idx = idx.replace('<a class="nav-link" href="#">Roadmap</a>', '<a class="nav-link" href="roadmap.html">Roadmap</a>')
idx = idx.replace(f'href="{REL}"', 'href="download.html"')
open(SITE + "index.html", "w", encoding="utf-8").write(idx)


def cut(start, end_marker, src=idx):
    i = src.index(start)
    j = src.index(end_marker, i) + len(end_marker)
    return src[i:j]


head_global = cut("<style>\n  *, *::before, *::after", "</style>")          # reset, scrollbar, navbar
font_block = cut("<link rel=\"preload\" href=\"MnemoSans", "</style>")      # Mnemo Sans
header = cut('<header class="nav">', '<div class="nav-scrim" aria-hidden="true"></div>')
footer = cut('<footer class="foot">', "</footer>")
nav_js = cut("<script>\n(() => {\n  const header = document.querySelector('.nav');", "</script>")

# Menu and footer links that point into the landing page
def to_home(html):
    html = html.replace('href="#top"', 'href="index.html"')
    for a in ("notes", "flashcards", "mind-maps"):
        html = html.replace(f'href="#{a}"', f'href="index.html#{a}"')
    return html.replace(' data-jump="0"', "").replace(' data-jump="1"', "").replace(' data-jump="2"', "")

header, footer = to_home(header), to_home(footer)


def page(title, desc, current, body_css, body_html, body_js):
    h = header
    h = h.replace(f'<a class="nav-link" href="{current}.html">', f'<a class="nav-link" href="{current}.html" aria-current="page">')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Mnemo">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://mnemo.one/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fonts/figtree-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{head_global}
{font_block}
<style>
  :root {{ --ease-out: cubic-bezier(.2, .8, .2, 1); --spring: cubic-bezier(.3, 1.35, .5, 1); }}
  .nav-link[aria-current="page"] {{ text-decoration: underline; text-underline-offset: 6px; text-decoration-thickness: 1.5px; }}
  .display {{ font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; letter-spacing: .01em; }}
  /* Reveal once on scroll, nothing pinned */
  .rv-on .rv {{ opacity: 0; transform: translateY(24px); }}
  .rv-on .rv.in {{ opacity: 1; transform: none; transition: opacity .7s ease, transform .9s var(--ease-out); transition-delay: var(--d, 0ms); }}
{body_css}
</style>
</head>
<body>
{h}
<style>
  /* Navbar and menu on smaller screens (same rules as the landing page) */
  @media (max-width: 980px) {{ .nav-group {{ gap: 16px; }} .menu-inner {{ grid-template-columns: repeat(3, 1fr); }} .menu-tile {{ display: none; }} }}
  @media (max-width: 760px) {{
    .nav-box {{ width: calc(100% - 20px); border-radius: 16px; }}
    .nav-inner {{ padding: 0 4px; }}
    .nav-logo svg {{ height: clamp(14px, 4.1vw, 20px); }}
    .nav-group a:not(.nav-download), .nav-group [data-menu=docs] {{ display: none; }}
    .nav-download {{ height: 34px; padding: 0 12px; font-size: 14px; }}
    .nav-download svg {{ display: none; }}
    .menu-inner {{ grid-template-columns: 1fr 1fr; gap: 8px; }}
    .menu-inner > div:nth-child(3) {{ grid-column: 1 / -1; }}
    .menu-inner > div:nth-child(3) ul {{ display: flex; flex-wrap: wrap; }}
    .menu-item {{ font-size: 14px; gap: 6px; padding: 0 5px; }}
    .menu-col-title {{ margin-left: 5px; }}
  }}
  @media (max-width: 370px) {{
    .nav-download {{ padding: 0 8px; font-size: 13px; }}
    .menu-inner {{ grid-template-columns: 1fr; }}
    .menu-inner > div:nth-child(3) ul {{ display: grid; }}
    .nav.is-open .nav-box {{ max-height: 90svh; overflow: auto; }}
  }}
</style>
<main>
{body_html}
</main>
{footer}
{nav_js}
<script>
(() => {{
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  document.documentElement.classList.add('rv-on');
  const io = new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }} }}), {{ threshold: .12 }});
  document.querySelectorAll('.rv').forEach(el => io.observe(el));
}})();
</script>
{body_js}
<script src="overscroll.js" defer></script>
<script>
// Feature switches from content/site.json (see the landing page)
fetch('content/site.json').then(r => r.json()).then(c => Object.entries(c.features || {{}}).forEach(([k, on]) => on && document.documentElement.classList.add('f-' + k))).catch(() => {{}});
</script>
</body>
</html>
"""


# ---------------------------------------------------------------- Roadmap
# Phases stacked on the left like the landing page's modules list. The mascot sits by the open phase
# and branches run from it to that phase's items. Click a phase to switch.
PHASES = [
    ("now", "Now", [
        ("Mnemo 0.10", "In review and testing on macOS, Windows and Linux before release."),
        ("Performance", "Long notes stay smooth. Tested with 50,000 blocks in a single note."),
        ("Databases", "Table, board and list views with spreadsheet-style editing. Import and export CSV, and print to PDF."),
    ]),
    ("next", "Next", [
        ("Google Drive sync", "End-to-end encrypted sync through your own Google Drive. Other providers may follow."),
        ("Hosted sync", "Sync through Mnemo's own servers. Starts as a limited beta, then opens to everyone."),
        ("Backlinks", "Each note lists the notes that link to it."),
        ("Multi-column layouts", "Place blocks side by side in three or four columns."),
        ("Mermaid diagrams", "Diagrams written as Mermaid code, rendered in your notes."),
    ]),
    ("later", "Later", [
        ("Mobile apps", "Native apps for iPhone and Android. These depend on sync."),
        ("Mindmaps rework", "A major update to mindmaps. Details will follow."),
    ]),
    ("shipped", "Shipped", [
        ("Mnemo 0.9", "Public beta on macOS, Windows and Linux."),
        ("Mnemo 0.8", "Rebuilt from the ground up with a new editor and interface."),
        ("Mnemo 0.6", "First public release."),
    ]),
]

rm_words = "".join(
    f'<li><button type="button" class="rm-word{" is-on" if k == 0 else ""}" data-phase="{key}" aria-pressed="{"true" if k == 0 else "false"}">{name}</button>'
    + ('<span class="rm-here" aria-hidden="true"><span class="rm-eyes"><i></i><i></i></span></span>' if k == 0 else '') + '</li>'
    for k, (key, name, items) in enumerate(PHASES))
rm_lists = "".join(
    f'<ul class="rm-items" data-phase="{key}"{"" if k == 0 else " hidden"} aria-label="{name}">' +
    "".join(f'<li class="rm-item" style="--k:{n}"><h3>{t}</h3><p>{d}</p></li>' for n, (t, d) in enumerate(items)) + '</ul>'
    for k, (key, name, items) in enumerate(PHASES))

rm_css = """
  body { background: #fff; }
  .rm-hero { width: min(1560px, calc(100% - 32px)); margin: 0 auto; padding: clamp(48px, 6vw, 88px) clamp(32px, 4vw, 72px) clamp(28px, 3vw, 44px);
    display: flex; justify-content: space-between; align-items: flex-end; gap: 16px 32px; flex-wrap: wrap; }
  .rm-hero h1 { margin: 0; font-size: clamp(64px, 9vw, 150px); line-height: .9; color: #161616; }
  .rm-hero p { margin: 0 0 .6em; font-size: 16px; color: #5f5e5a; }

  .rm { position: relative; width: min(1560px, calc(100% - 32px)); margin: 0 auto clamp(64px, 8vw, 120px); padding: clamp(48px, 6vw, 96px) clamp(32px, 6vw, 104px);
    border-radius: 32px; background: #f5f5f2; display: grid; grid-template-columns: minmax(0, 330px) minmax(0, 1fr); column-gap: clamp(140px, 18vw, 300px); align-items: center; min-height: 620px; box-sizing: border-box; }
  .rm-words { list-style: none; margin: 0; padding: 0; display: grid; gap: clamp(8px, 1.2vw, 18px); position: relative; z-index: 2; }
  .rm-words li { display: flex; align-items: center; gap: 22px; }
  .rm-word { padding: 0; border: 0; background: none; cursor: pointer; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; letter-spacing: .01em;
    font-size: clamp(44px, 5.2vw, 84px); line-height: 1.02; color: #a9a9a7; transition: color .3s ease; }
  .rm-word:hover { color: #6a6a68; }
  .rm-word.is-on { color: #161616; }
  .rm-word:focus-visible { outline: 2px solid #161616; outline-offset: 6px; border-radius: 6px; }
  .rm-here { flex: none; display: inline-grid; place-items: center; width: clamp(54px, 5vw, 74px); height: clamp(54px, 5vw, 74px); border-radius: 22px; background: #161616;
    animation: rm-pop .5s var(--spring); }
  @keyframes rm-pop { from { transform: scale(.4); opacity: 0; } }
  .rm-eyes { display: flex; gap: 6px; align-items: center; transform: translate(var(--x, 2px), var(--y, 0)); transition: transform .5s var(--ease-out); }
  .rm-eyes i { display: block; width: 9px; height: 17px; border-radius: 99px; background: #f7f7ef; transform: rotate(-8deg) scaleY(var(--b, 1)); transition: transform .09s ease; }
  .rm-eyes i + i { margin-top: -5px; }
  .rm-eyes.blink i { --b: .1; }

  .rm-links { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; overflow: visible; z-index: 1; }
  .rm-links path { fill: none; stroke: #161616; stroke-width: 2.2; stroke-linecap: round; stroke-dasharray: 1; stroke-dashoffset: 0; }
  .rm-links circle { fill: #161616; }
  .rm-links.draw path { stroke-dashoffset: 1; animation: rm-draw .8s var(--ease-out) forwards; animation-delay: calc(var(--k) * 90ms); }
  .rm-links.draw circle { opacity: 0; animation: rm-dot .3s ease forwards; animation-delay: calc(var(--k) * 90ms + 600ms); }
  @keyframes rm-draw { to { stroke-dashoffset: 0; } }
  @keyframes rm-dot { to { opacity: 1; } }

  .rm-lists { position: relative; z-index: 2; }
  .rm-items { list-style: none; margin: 0; padding: 0; display: grid; gap: clamp(36px, 4.4vw, 64px); }
  .rm-items[hidden] { display: none; }
  .rm-item h3 { margin: 0; font-size: clamp(24px, 2.2vw, 34px); font-weight: 700; letter-spacing: -.02em; line-height: 1.15; color: #161616; }
  .rm-item p { margin: 6px 0 0; font-size: clamp(16px, 1.3vw, 19px); line-height: 1.45; color: #5f5e5a; }
  .rm-items.show .rm-item { animation: rm-in .6s var(--ease-out) both; animation-delay: calc(var(--k) * 90ms + 150ms); }
  @keyframes rm-in { from { opacity: 0; transform: translateX(-12px); } }

  @media (max-width: 860px) {
    .rm { grid-template-columns: 1fr; row-gap: 36px; min-height: 0; width: calc(100% - 20px); border-radius: 22px; padding: 32px 22px 40px; }
    .rm-words { display: flex; flex-wrap: wrap; gap: 6px 18px; }
    .rm-word { font-size: 34px; }
    .rm-here { display: none; }
    .rm-links { display: none; }
    .rm-items { gap: 26px; padding-left: 22px; border-left: 2px solid #161616; }
  }
  @media (prefers-reduced-motion: reduce) { .rm-links.draw path { stroke-dashoffset: 0; } .rm-links.draw circle { opacity: 1; } }
"""

rm_html = f"""
  <section class="rm-hero">
    <h1 class="display rv">Roadmap</h1>
    <p class="rv" style="--d:120ms">Updated December 2026</p>
  </section>
  <div class="rm rv">
    <svg class="rm-links" aria-hidden="true"></svg>
    <ul class="rm-words" aria-label="Phases">{rm_words}</ul>
    <div class="rm-lists">{rm_lists}</div>
  </div>
"""

rm_js = """<script>
(() => {
  const box = document.querySelector('.rm'), svg = box.querySelector('.rm-links');
  const words = [...box.querySelectorAll('.rm-word')], lists = [...box.querySelectorAll('.rm-items')];
  const here = box.querySelector('.rm-here'), eyes = box.querySelector('.rm-eyes');
  const NS = 'http://www.w3.org/2000/svg';
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Branches from the mascot to a dot in front of each item's title, measured from the real layout
  function draw(animate) {
    const list = lists.find(l => !l.hidden);
    svg.replaceChildren();
    if (!list || getComputedStyle(here).display === 'none') return;
    const b = box.getBoundingClientRect(), h = here.getBoundingClientRect();
    svg.setAttribute('viewBox', `0 0 ${b.width} ${b.height}`);
    const sx = h.right - b.left, sy = h.top + h.height / 2 - b.top;
    [...list.children].forEach((li, k) => {
      const t = li.querySelector('h3').getBoundingClientRect();
      const ex = list.getBoundingClientRect().left - b.left - 32, ey = t.top + t.height / 2 - b.top;
      const mx = (ex - sx) * .5;
      const p = document.createElementNS(NS, 'path');
      p.setAttribute('d', `M${sx} ${sy} C${sx + mx} ${sy} ${ex - mx} ${ey} ${ex} ${ey}`);
      p.setAttribute('pathLength', '1'); p.style.setProperty('--k', k);
      const c = document.createElementNS(NS, 'circle');
      c.setAttribute('cx', ex); c.setAttribute('cy', ey); c.setAttribute('r', 4.5); c.style.setProperty('--k', k);
      svg.append(p, c);
    });
    svg.classList.toggle('draw', !!animate && !calm);
  }

  function open(btn) {
    words.forEach(w => { const on = w === btn; w.classList.toggle('is-on', on); w.setAttribute('aria-pressed', on); });
    btn.after(here);
    here.style.animation = 'none'; here.offsetWidth; here.style.animation = '';
    lists.forEach(l => { const on = l.dataset.phase === btn.dataset.phase; l.hidden = !on; l.classList.toggle('show', on && !calm); });
    draw(true);
  }
  words.forEach(w => w.addEventListener('click', () => open(w)));

  // Draw the first time the panel comes into view, then keep it in place on resize
  draw(false);
  if ('IntersectionObserver' in window && !calm) {
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { io.disconnect(); lists[0].classList.add('show'); draw(true); } }, { threshold: .3 });
    io.observe(box);
  }
  addEventListener('resize', () => draw(false));
  if (document.fonts) document.fonts.ready.then(() => draw(false));

  // The mascot looks toward the cursor and blinks
  if (!calm) {
    addEventListener('pointermove', e => {
      const r = eyes.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
      const d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 300);
      eyes.style.setProperty('--x', (dx / d * 3.5 * k).toFixed(2) + 'px'); eyes.style.setProperty('--y', (dy / d * 2.5 * k).toFixed(2) + 'px');
    }, { passive: true });
    const blink = () => { eyes.classList.add('blink'); setTimeout(() => eyes.classList.remove('blink'), 140); setTimeout(blink, 2400 + Math.random() * 3000); };
    setTimeout(blink, 1500);
  }
})();
</script>"""

open(SITE + "roadmap.html", "w", encoding="utf-8").write(page(
    "Roadmap: Mnemo", "What the Mnemo team is working on now, what comes next and what has shipped.", "roadmap", rm_css, rm_html, rm_js))

# ---------------------------------------------------------------- Download
ICON = {
    "mac": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M16.37 12.67c-.02-2.33 1.9-3.45 1.99-3.5-1.09-1.59-2.78-1.8-3.38-1.83-1.44-.15-2.81.85-3.54.85-.73 0-1.86-.83-3.06-.81-1.57.02-3.02.92-3.83 2.32-1.63 2.83-.42 7.02 1.17 9.32.78 1.12 1.71 2.38 2.93 2.34 1.17-.05 1.62-.76 3.04-.76s1.82.76 3.06.73c1.27-.02 2.07-1.14 2.84-2.27.9-1.3 1.27-2.57 1.29-2.63-.03-.01-2.47-.95-2.5-3.76zM14.04 5.81c.65-.79 1.09-1.88.97-2.97-.94.04-2.07.63-2.74 1.41-.6.7-1.13 1.81-.99 2.88 1.05.08 2.12-.53 2.76-1.32z"/></svg>',
    "win": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M3 5.1 10.4 4v7.1H3zm0 13.8 7.4 1.1v-7H3zm8.3 1.2L21 21.5V13h-9.7zm0-16.2V11H21V2.5z"/></svg>',
    "linux": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12.5 2c-2.2 0-3.4 1.8-3.4 4.2 0 1.3.3 2.2-.5 3.6-.9 1.5-2.6 3.6-2.6 6.4 0 .7.1 1.3.3 1.8-.6.3-1.7.7-1.7 1.6 0 1.1 1.4 1.1 2.7 1.6 1.2.5 1.8 1 2.7.8.7-.2 1-.7 1-1.2.6.1 1.5.1 2.3 0 0 .6.4 1.1 1.1 1.2 1 .2 1.7-.4 2.8-1 1.2-.6 2.5-.8 2.5-1.7 0-.8-.9-1.2-1.4-1.5.4-.8.5-1.6.5-2.3 0-2.7-1.5-4.4-2.3-5.7-.9-1.4-.6-2.4-.6-3.6C16.4 4 14.9 2 12.5 2zm-1.3 3.4c.4 0 .7.5.7 1.1s-.3 1-.6 1c-.4 0-.7-.4-.7-1s.2-1.1.6-1.1zm2.4 0c.5 0 .8.5.8 1.1s-.3 1-.8 1c-.4 0-.7-.4-.7-1s.3-1.1.7-1.1zm-1.2 2.4c.7 0 1.6.4 1.6.8 0 .5-.9 1-1.6 1s-1.6-.5-1.6-1c0-.4.9-.8 1.6-.8z"/></svg>',
}
DL = '<svg class="dl-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11M7.5 10.5 12 15l4.5-4.5M5 20h14"/></svg>'

# The release files keep the same names in every release, so /releases/latest/download/<name>
# always gets the newest one. No API call needed.
DLR = "https://github.com/onemnemo/mnemo/releases/latest/download/"
FILES = {
    "mac": [("Installer", "Mnemo.Desktop.V2-osx-arm64-stable-Setup.pkg"), ("Portable", "Mnemo-Portable-osx-arm64.zip")],
    "win": [("Installer", "Mnemo.Desktop.V2-win-x64-stable-Setup.exe"), ("Portable", "Mnemo-Portable-win-x64.zip")],
    "linux": [("AppImage", "Mnemo.Desktop.V2-linux-x64-stable.AppImage"), ("Portable", "Mnemo-Portable-linux-x64.tar.gz")],
}

ROWS = [("mac", "macOS", "Apple silicon"), ("win", "Windows", "64-bit"), ("linux", "Linux", "64-bit")]
INFO = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.6v.2"/></svg>'
HIST = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7L4 8.7"/><path d="M4 4v4.7h4.7M12 8v4.5l3 2"/></svg>'

def row(os_key, name, arch):
    (l1, f1), (l2, f2) = FILES[os_key]
    ext = ".tar.gz" if f2.endswith(".tar.gz") else ".zip"
    return f"""
      <li class="dlx-row" data-os="{os_key}">
        <span class="dlx-os">{ICON[os_key]}<b>{name}</b></span>
        <span class="dlx-arch">{arch}</span>
        <a class="dlx-get" href="{DLR}{f1}">{DL}<b>{l1}</b><small data-size="{f1}"></small></a>
        <a class="dlx-get dlx-port" href="{DLR}{f2}">{DL}<b>{l2}</b><small data-size="{f2}">{ext}</small></a>
      </li>"""

# The mascot sits in one SVG with the clouds, motion lines and shadow, so it all scales together.
ART = """<svg class="dlx-art" viewBox="0 0 640 720" role="img" aria-label="The Mnemo mascot coming down on a red and white parachute">
      <ellipse cx="320" cy="700" rx="118" ry="8" fill="#161616"/>
      <image href="mascot-parachute.webp" x="0" y="0" width="640" height="626"/>
    </svg>"""

dl_css = """
  body { background: #fff; }
  .dlx { width: min(1228px, calc(100% - 56px)); margin: 0 auto; }
  @media (max-width: 860px) { .dlx { width: calc(100% - 32px); } }
  .dlx-hero { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: center; gap: clamp(24px, 4vw, 64px); padding: clamp(40px, 6vw, 96px) 0 clamp(48px, 6vw, 96px); }
  .dlx-hero h1 { margin: 0; font-size: clamp(56px, 8.4vw, 132px); line-height: .92; color: #161616; }
  .dlx-cta { display: inline-flex; align-items: center; gap: 10px; margin-top: clamp(28px, 3vw, 44px); height: 58px; padding: 0 30px; border-radius: 999px; background: #161616; color: #f7f7ef;
    font-size: 18px; font-weight: 600; text-decoration: none; transition: background-color .15s ease, transform .25s var(--spring); }
  .dlx-cta:hover { background: #2c2c2a; }
  .dlx-cta:active { transform: scale(.97); }
  .dlx-cta .dl-arrow { width: 19px; height: 19px; }
  .dlx-cta:hover .dl-arrow { transform: translateY(2px); }
  .dlx-sub { margin: 14px 0 0 24px; font-size: 15px; color: #6a6964; }
  .dlx-art { display: block; width: min(100%, 420px); height: auto; justify-self: center; }
  .dl-arrow { width: 17px; height: 17px; flex: none; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; transition: transform .25s var(--spring), color .15s ease; }

  .dlx-all { padding-bottom: clamp(64px, 8vw, 120px); scroll-margin-top: 24px; }
  .dlx-head { display: flex; align-items: center; justify-content: space-between; gap: 16px; padding-bottom: 16px; border-bottom: 1px solid #e8e8e5; }
  .dlx-head h2 { margin: 0; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; letter-spacing: .01em; font-size: clamp(26px, 2.4vw, 34px); line-height: 1; color: #161616; }
  .dlx-link { display: inline-flex; align-items: center; gap: 8px; font-size: 15px; color: #161616; text-decoration: none; }
  .dlx-link svg, .dlx-warn svg { width: 17px; height: 17px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
  .dlx-link:hover { text-decoration: underline; text-underline-offset: 4px; }

  .dlx-rows { list-style: none; margin: 0; padding: 0; }
  .dlx-row { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1.15fr) minmax(0, 1fr) auto; align-items: center; gap: 16px;
    padding: 16px 14px; margin: 0 -14px; border-bottom: 1px solid #e8e8e5; border-radius: 0; }
  .dlx-row.is-yours { background: #f5f5f2; border-radius: 12px; border-bottom-color: transparent; }
  .dlx-rows:has(.is-yours) .dlx-row:has(+ .is-yours) { border-bottom-color: transparent; }
  .dlx-os { display: flex; align-items: center; gap: 12px; }
  .dlx-os svg { width: 20px; height: 20px; flex: none; color: #161616; }
  .dlx-os b { font-size: 18px; font-weight: 600; letter-spacing: -.01em; color: #161616; }
  .dlx-arch { font-size: 15px; color: #6a6964; }
  .dlx-get { display: inline-flex; align-items: center; gap: 8px; justify-self: start; padding: 6px 0; color: #161616; text-decoration: none; white-space: nowrap; }
  .dlx-port { justify-self: end; }
  .dlx-get b { font-size: 16px; font-weight: 600; }
  .dlx-get small { font-size: 13px; color: #6a6964; }
  .dlx-get:hover b { text-decoration: underline; text-underline-offset: 4px; text-decoration-thickness: 1.5px; }
  .dlx-get .dl-arrow { width: 17px; height: 17px; }
  .dlx-port .dl-arrow { color: #8a8985; }
  .dlx-get:hover .dl-arrow { transform: translateY(2px); color: #161616; }

  .dlx-foot { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px 24px; padding-top: 16px; }
  .dlx-warn { display: inline-flex; align-items: center; gap: 8px; padding: 6px 0; border: 0; background: none; font: inherit; font-size: 14px; color: #5f5e5a; cursor: pointer; }
  .dlx-warn:hover, .dlx-warn[aria-expanded="true"] { color: #161616; }
  .dlx-nav { display: flex; flex-wrap: wrap; gap: 6px 28px; }
  .dlx-nav a { padding: 6px 0; font-size: 14px; color: #5f5e5a; text-decoration: none; }
  .dlx-nav a:hover { color: #161616; text-decoration: underline; text-underline-offset: 4px; }
  .dlx-warn-text { flex-basis: 100%; max-width: 40em; margin: 0; padding: 16px 18px; border-radius: 14px; background: #f5f5f2; font-size: 15px; line-height: 1.55; color: #3d3c39; }
  .dlx-warn-text[hidden] { display: none; }
  .dlx-warn-text b { color: #161616; }

  @media (max-width: 860px) {
    .dlx-hero { grid-template-columns: 1fr; padding-top: 28px; gap: 8px; }
    .dlx-art { order: -1; width: min(100%, 260px); margin: 0 auto; }
    .dlx-cta { width: 100%; justify-content: center; }
    .dlx-sub { margin-left: 0; text-align: center; }
    .dlx-row { grid-template-columns: minmax(0, 1fr) auto; grid-template-areas: "os arch" "get port"; gap: 14px 16px; }
    .dlx-os { grid-area: os; } .dlx-arch { grid-area: arch; text-align: right; }
    .dlx-get { grid-area: get; } .dlx-port { grid-area: port; }
    .dlx-head .dlx-link span { display: none; }
    .dlx-foot { flex-direction: column; align-items: flex-start; }
  }
"""

dl_html = f"""
  <div class="dlx">
    <section class="dlx-hero">
      <div>
        <h1 class="display rv">Download Mnemo</h1>
        <a class="dlx-cta rv" style="--d:80ms" href="#all">Choose your platform</a>
        <p class="dlx-sub rv" style="--d:140ms"><span class="dlx-ver"></span>Desktop app</p>
      </div>
      {ART}
    </section>

    <section class="dlx-all" id="all">
      <div class="dlx-head">
        <h2>All downloads</h2>
        <a class="dlx-link" href="https://github.com/onemnemo/mnemo/releases">{HIST}<span>Release notes</span></a>
      </div>
      <ul class="dlx-rows">{"".join(row(*r) for r in ROWS)}
      </ul>
      <div class="dlx-foot">
        <button class="dlx-warn" type="button" aria-expanded="false" aria-controls="dlx-warn-text">{INFO}Seeing a Windows warning?</button>
        <nav class="dlx-nav" aria-label="More">
          <a href="docs.html#getting-started/install">Installation guide</a>
          <a href="docs.html#getting-started/install/verify-the-download">SHA256 checksums</a>
          <a href="{GH}">Source code</a>
          <a href="https://www.reddit.com/r/mnemo/">Reddit</a>
        </nav>
        <p class="dlx-warn-text" id="dlx-warn-text" hidden>The Windows version is not code-signed yet, so Windows may say it protected your PC. Select <b>More info</b>, then <b>Run anyway</b>. You only need to do this once.</p>
      </div>
    </section>
  </div>
"""

dl_js = """<script>
(() => {
  // Find the visitor's system. Phones and tablets have none: iPhones say "like Mac OS X",
  // and iPads say "Macintosh" but have touch.
  const ua = navigator.userAgent, plat = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || '';
  const mobile = /iPhone|iPad|iPod|Android/i.test(ua + plat) || (/Mac/i.test(plat + ua) && navigator.maxTouchPoints > 1);
  const os = mobile ? null : /Win/i.test(plat + ua) ? 'win' : /Mac/i.test(plat) || /Mac OS X/.test(ua) ? 'mac' : /Linux|X11/i.test(plat + ua) ? 'linux' : null;
  const names = { mac: 'macOS', win: 'Windows', linux: 'Linux' };
  const cta = document.querySelector('.dlx-cta');
  if (os) {
    // The big button downloads the installer for this system, and its row is marked
    const mine = document.querySelector(`.dlx-row[data-os="${os}"]`);
    mine.classList.add('is-yours');
    cta.href = mine.querySelector('.dlx-get').href;
    cta.innerHTML = `""" + DL + """Download for ${names[os]}`;
  } else {
    cta.addEventListener('click', e => { e.preventDefault(); document.getElementById('all').scrollIntoView({ behavior: 'smooth' }); });
  }

  // Version from content/site.json
  fetch('content/site.json').then(r => r.json()).then(s => { if (s.version) document.querySelector('.dlx-ver').textContent = 'Version ' + s.version + ' \\u00b7 '; }).catch(() => {});

  // File sizes, when GitHub answers. The links work the same without them.
  const size = b => b > 1e9 ? (b / 1e9).toFixed(1) + ' GB' : Math.round(b / 1e6) + ' MB';
  fetch('https://api.github.com/repos/onemnemo/mnemo/releases/latest', { headers: { Accept: 'application/vnd.github+json' } })
    .then(r => r.ok ? r.json() : Promise.reject())
    .then(rel => {
      const bytes = Object.fromEntries((rel.assets || []).map(a => [a.name, a.size]));
      document.querySelectorAll('[data-size]').forEach(el => {
        const b = bytes[el.dataset.size];
        if (b) el.textContent = (el.textContent ? el.textContent + ' \\u00b7 ' : '') + size(b);
      });
    })
    .catch(() => {});

  // Windows warning
  const warn = document.querySelector('.dlx-warn'), text = document.getElementById('dlx-warn-text');
  warn.addEventListener('click', () => { const open = text.hidden; text.hidden = !open; warn.setAttribute('aria-expanded', open); });
})();
</script>"""

open(SITE + "download.html", "w", encoding="utf-8").write(page(
    "Download Mnemo", "Download Mnemo for macOS, Windows and Linux. Free and open source.", "download", dl_css, dl_html, dl_js))
print("ok")


# ---------------------------------------------------------------- Docs and guides
# Both templates read Markdown files from content/. To change a page, edit its .md file.
paper_css = """
  .md a { color: inherit; text-decoration: underline; text-decoration-color: rgba(22,22,22,.35); text-underline-offset: 3px; text-decoration-thickness: 1px; }
  .md a:hover { text-decoration-color: #161616; }
  .md code { font-family: ui-monospace, 'SF Mono', Menlo, monospace; font-size: .88em; padding: .1em .35em; border-radius: 5px; background: rgba(22,22,22,.06); }
  .md pre { margin: 0 0 1.2em; padding: 14px 16px; border-radius: 10px; background: rgba(22,22,22,.05); color: #161616; overflow-x: auto; }
  .md pre code { padding: 0; background: none; font-size: 13.5px; line-height: 1.6; white-space: pre; }
  .md img { max-width: 100%; border-radius: 14px; }
  .missing { color: #71706b; }
"""

docs_css = paper_css + """
  .docs { width: min(1228px, calc(100% - 32px)); margin: 0 auto; padding: clamp(40px, 5vw, 72px) clamp(4px, 1vw, 12px) 0; display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: clamp(40px, 7vw, 120px); }
  .docs-side { position: sticky; top: 24px; align-self: start; max-height: calc(100vh - 48px); overflow: auto; padding-bottom: 24px; }
  .docs-search { display: flex; align-items: center; gap: 10px; border-bottom: 1.5px solid #161616; padding: 6px 2px 10px; }
  .docs-search svg { width: 17px; height: 17px; flex: none; fill: none; stroke: #161616; stroke-width: 2; stroke-linecap: round; }
  .docs-search input { flex: 1; min-width: 0; border: 0; background: none; font: inherit; font-size: 16px; color: #161616; outline: none; }
  .docs-search input::placeholder { color: #71706b; }
  .docs-nav h3 { margin: 30px 0 10px; font-size: 15px; font-weight: 700; }
  .docs-nav ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 2px; }
  .docs-nav a { display: block; padding: 5px 0; font-size: 15px; color: #6a6964; text-decoration: none; transition: color .15s ease; }
  .docs-nav a:hover { color: #161616; }
  .docs-nav a[aria-current="page"] { color: #2a6cc4; font-weight: 600; }
  .docs-ver { margin-top: 36px; font-family: ui-monospace, 'SF Mono', Menlo, monospace; font-size: 12px; color: #71706b; }
  .docs-toggle { display: none; }

  .doc { min-width: 0; max-width: 760px; padding-bottom: clamp(64px, 8vw, 120px); }
  .doc h1 { margin: 0; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; letter-spacing: .01em; font-size: clamp(34px, 3.6vw, 52px); line-height: 1.05; color: #161616; }
  .doc-intro { margin: 22px 0 0; font-size: clamp(18px, 1.6vw, 22px); line-height: 1.5; color: #4a4945; }
  .doc .md { margin-top: clamp(36px, 4vw, 56px); font-size: 17px; line-height: 1.7; color: #2b2a27; }
  .doc .md h2 { margin: 2.2em 0 .5em; font-size: clamp(20px, 1.6vw, 23px); font-weight: 700; letter-spacing: -.02em; line-height: 1.2; color: #161616; }
  .doc .md h2:first-child { margin-top: 0; }
  .doc .md h3 { margin: 1.6em 0 .4em; font-size: 17px; font-weight: 700; color: #161616; }
  .doc .md p { margin: 0 0 1em; }
  .doc .md ol, .doc .md ul { margin: 0 0 1em; padding-left: 1.4em; }
  .doc .md li { margin: .35em 0; padding-left: .2em; }
  .doc .md strong { font-weight: 600; color: #161616; }
  .table-wrap { overflow-x: auto; margin: 1.4em 0 1.2em; }
  .doc table { width: 100%; border-collapse: collapse; font-size: 16px; }
  .doc th { text-align: left; font-weight: 600; color: #161616; padding: 0 16px 14px 0; border-bottom: 1.5px solid #161616; white-space: nowrap; }
  .doc td { padding: 16px 16px 16px 0; border-bottom: 1px solid #e8e8e5; vertical-align: top; }
  .doc td em { font-style: normal; color: #71706b; }
  .callout { margin: 1.8em 0; padding: 18px 0 20px; border-top: 1.5px solid #161616; border-bottom: 1px solid #e8e8e5; }
  .callout p { margin: 0; }
  .doc-end { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 16px 32px; margin-top: clamp(56px, 7vw, 96px); }
  .doc-next { font-size: clamp(19px, 1.7vw, 23px); font-weight: 700; letter-spacing: -.02em; color: #161616; text-decoration: none; }
  .doc-next span { transition: margin .3s var(--spring); }
  .doc-next:hover span { margin-left: 6px; }
  .doc-meta { font-size: 14px; color: #71706b; }
  .doc-meta a { color: inherit; text-underline-offset: 3px; }
  .doc-meta a:hover { color: #161616; }
  .docs ~ .foot { margin-top: 0; }

  /* Sections can be linked to: docs.html#<page>/<section> */
  .doc .md h2, .doc .md h3 { scroll-margin-top: 24px; }
  .h-link { margin-left: .35em; color: #a9a9a7; text-decoration: none; font-weight: 500; opacity: 0; transition: opacity .15s ease; }
  .doc .md h2:hover .h-link, .doc .md h3:hover .h-link, .h-link:focus-visible { opacity: 1; }
  .h-link:hover { color: #161616; }

  /* On this page: only on wide screens, and only on pages with three or more sections */
  .doc-toc { display: none; }
  @media (min-width: 1200px) {
    .docs { grid-template-columns: 230px minmax(0, 1fr) 190px; gap: clamp(32px, 4vw, 64px); }
    .doc-toc:not([hidden]) { display: block; position: sticky; top: 24px; align-self: start; max-height: calc(100vh - 48px); overflow: auto; }
    .doc-toc h3 { margin: 4px 0 10px; font-size: 13px; font-weight: 600; color: #71706b; }
    .doc-toc ul { list-style: none; margin: 0; padding: 0; border-left: 1px solid #e8e8e5; }
    .doc-toc a { display: block; margin-left: -1px; padding: 5px 0 5px 14px; border-left: 1.5px solid transparent; font-size: 14px; line-height: 1.35; color: #6a6964; text-decoration: none; transition: color .15s ease, border-color .15s ease; }
    .doc-toc a:hover { color: #161616; }
    .doc-toc a.on { color: #161616; border-left-color: #161616; }
  }

  @media (max-width: 860px) {
    .docs { grid-template-columns: minmax(0, 1fr); gap: 24px; width: calc(100% - 32px); padding-top: 24px; }
    .docs-side { position: static; max-height: none; overflow: visible; padding: 0; }
    .docs-toggle { display: flex; justify-content: space-between; align-items: center; width: 100%; margin-top: 14px; padding: 12px 0; border: 0; border-bottom: 1px solid #e8e8e5; background: none; font: inherit; font-size: 15px; font-weight: 600; color: #161616; cursor: pointer; }
    .docs-toggle svg { width: 12px; height: 12px; transition: transform .2s ease; }
    .docs-side:not(.open) .docs-nav, .docs-side:not(.open) .docs-ver { display: none; }
    .docs-side.open .docs-toggle svg { transform: rotate(180deg); }
  }
"""

docs_html = """
  <div class="docs">
    <aside class="docs-side" aria-label="Docs">
      <label class="docs-search"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/></svg><input type="search" placeholder="Search" aria-label="Search the docs"></label>
      <button class="docs-toggle" type="button" aria-expanded="false">Contents<svg viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M1.5 3.5 5 7l3.5-3.5"/></svg></button>
      <nav class="docs-nav"></nav>
      <div class="docs-ver"></div>
    </aside>
    <article class="doc" aria-live="polite">
      <h1></h1>
      <p class="doc-intro"></p>
      <div class="md"></div>
      <div class="doc-end"></div>
    </article>
    <nav class="doc-toc" aria-label="On this page" hidden><h3>On this page</h3><ul></ul></nav>
  </div>
"""

docs_js = """<script src="md.js"></script>
<script>
(async () => {
  // Docs: the sidebar comes from content/docs.json, each page from content/docs/<path>.md.
  // The address is docs.html#<path>, so every page has its own link.
  const [site, nav] = await Promise.all([
    fetch('content/site.json').then(r => r.json()),
    fetch('content/docs.json').then(r => r.json())
  ]);
  const flat = nav.flatMap(s => s.pages);
  const side = document.querySelector('.docs-side'), navEl = side.querySelector('.docs-nav');
  side.querySelector('.docs-ver').textContent = 'Mnemo ' + site.version;
  navEl.innerHTML = nav.map(s => `<h3>${s.section}</h3><ul>${s.pages.map(p => `<li><a href="#${p.path}" data-path="${p.path}">${p.title}</a></li>`).join('')}</ul>`).join('');

  // Search: filters the sidebar by title; the full text search comes with the real site
  const q = side.querySelector('input');
  q.addEventListener('input', () => {
    const v = q.value.trim().toLowerCase();
    if (v) side.classList.add('open');
    navEl.querySelectorAll('ul').forEach(ul => {
      let any = false;
      ul.querySelectorAll('li').forEach(li => { const hit = !v || li.textContent.toLowerCase().includes(v); li.hidden = !hit; any = any || hit; });
      ul.hidden = !any; ul.previousElementSibling.hidden = !any;
    });
  });
  const toggle = side.querySelector('.docs-toggle');
  toggle.addEventListener('click', () => { const o = side.classList.toggle('open'); toggle.setAttribute('aria-expanded', o); });

  const doc = document.querySelector('.doc');
  let shown = null, seq = 0;
  async function show() {
    const path = decodeURIComponent(location.hash.slice(1)) || flat[0].path;
    // a link to a heading or footnote inside the page is not a new page
    if (shown && !flat.some(p => p.path === path) && document.getElementById(path)) return;
    // #<page>/<section> opens the page and jumps to that section
    const hit = flat.find(p => p.path === path) || flat.find(p => path.startsWith(p.path + '/'));
    const entry = hit || flat[0];
    const section = hit && path !== hit.path ? path.slice(hit.path.length + 1) : '';
    if (shown === entry) { jump(section); return; }
    const id = ++seq;
    navEl.querySelectorAll('a').forEach(a => a.dataset.path === entry.path ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    toggle.firstChild.textContent = entry.title;
    side.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false');
    const next = flat[flat.indexOf(entry) + 1];
    const file = 'docs/' + entry.path + '.md';
    let page;
    try { page = MnemoMD.parse(await MnemoMD.load('content/' + file)); }
    catch { page = { meta: { title: entry.title }, html: '<p class="missing">This page has not been written yet.</p>' }; }
    if (id !== seq) return;   // a newer page was asked for while this one loaded
    shown = entry;
    document.title = (page.meta.title || entry.title) + ': Mnemo docs';
    doc.querySelector('h1').textContent = page.meta.title || entry.title;
    const intro = doc.querySelector('.doc-intro'); intro.textContent = page.meta.intro || ''; intro.hidden = !page.meta.intro;
    doc.querySelector('.md').innerHTML = page.html;
    doc.querySelector('.doc-end').innerHTML =
      (next ? `<a class="doc-next" href="#${next.path}">Next: ${next.title} <span aria-hidden="true">→</span></a>` : '<span></span>') +
      `<span class="doc-meta">${page.meta.updated ? 'Updated ' + MnemoMD.date(page.meta.updated) + ' · ' : ''}<a href="${site.edit}${file}">Edit on GitHub</a></span>`;
    sections(entry);
    if (section) jump(section); else if (location.hash) scrollTo({ top: 0 });
  }

  // Give each heading an id and a link, and list the h2s under "On this page"
  const toc = document.querySelector('.doc-toc'), tocList = toc.querySelector('ul');
  const slug = t => t.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  let h2s = [];
  function sections(entry) {
    let parent = '';
    const heads = [...doc.querySelectorAll('.md h2, .md h3')];
    heads.forEach(h => {
      const s = slug(h.textContent);
      if (h.tagName === 'H2') parent = s;
      h.id = h.tagName === 'H2' || !parent ? s : parent + '-' + s;   // "Installer" under macOS is macos-installer
      const a = document.createElement('a');
      a.className = 'h-link'; a.href = '#' + entry.path + '/' + h.id; a.textContent = '#';
      a.setAttribute('aria-label', 'Link to this section');
      h.append(a);
    });
    h2s = heads.filter(h => h.tagName === 'H2');
    toc.hidden = h2s.length < 3;
    tocList.innerHTML = h2s.map(h => `<li><a href="#${entry.path}/${h.id}" data-id="${h.id}"></a></li>`).join('');
    tocList.querySelectorAll('a').forEach((a, i) => { a.textContent = h2s[i].firstChild.textContent; });
    mark();
  }
  // mark the section being read
  let ticking = 0;
  function mark() {
    ticking = 0;
    if (toc.hidden) return;
    const cur = h2s.filter(h => h.getBoundingClientRect().top < 120).pop() || h2s[0];
    tocList.querySelectorAll('a').forEach(a => a.classList.toggle('on', !!cur && a.dataset.id === cur.id));
  }
  addEventListener('scroll', () => { if (!ticking) ticking = requestAnimationFrame(mark); }, { passive: true });
  function jump(id) {
    const el = id && document.getElementById(id);
    if (el) el.scrollIntoView({ block: 'start' }); else scrollTo({ top: 0 });
  }
  addEventListener('hashchange', show);
  show();
})();
</script>"""

guide_css = paper_css + """
  .serif, .g-body .md, .g-dek, .keep i { font-family: 'Newsreader', 'Iowan Old Style', Georgia, serif; }
  .g { width: min(1228px, calc(100% - 32px)); margin: 0 auto; padding: clamp(48px, 6vw, 96px) clamp(4px, 1vw, 12px) 0; }
  .g-head { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 24px 48px; align-items: end; }
  .g-head h1 { grid-column: 1 / -1; margin: 0; max-width: 11em; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; letter-spacing: .01em; font-size: clamp(36px, 4.4vw, 66px); line-height: 1.02; color: #161616; }
  .g-dek { margin: 0; max-width: 30em; font-size: clamp(18px, 1.6vw, 22px); font-style: italic; line-height: 1.4; color: #4a4945; }
  .g-meta { font-size: 14px; line-height: 1.6; color: #6a6964; text-align: left; }
  .md-chart { margin: clamp(40px, 5vw, 72px) 0 clamp(36px, 4vw, 56px); padding: clamp(24px, 3vw, 40px) 0 14px; border-top: 1.5px solid #161616; border-bottom: 1px solid #e8e8e5; }
  .md-chart svg { display: block; width: 100%; height: auto; overflow: visible; }
  .md-chart figcaption { margin-top: 14px; font-size: 13px; color: #6a6964; }
  .g-body { display: grid; grid-template-columns: minmax(0, 1fr) 260px; gap: clamp(32px, 5vw, 72px); max-width: 1020px; margin: 0 auto; }
  .g-body .md { font-size: clamp(18px, 1.35vw, 20px); line-height: 1.68; color: #2b2a27; }
  .g-body .md > p:first-of-type::first-letter { float: left; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; font-size: 3.4em; line-height: .78; margin: .08em .12em 0 0; color: #161616; }
  .g-body .md h2 { margin: 2em 0 .5em; font-family: 'Figtree', Arial, sans-serif; font-size: clamp(20px, 1.6vw, 23px); font-weight: 700; letter-spacing: -.02em; line-height: 1.25; color: #161616; }
  .g-body .md p { margin: 0 0 1.05em; }
  .g-body .md ul { list-style: none; padding: 0; margin: 0 0 1em; }
  .g-body .md li { margin: 0 0 .7em; }
  .fn-ref { font-family: 'Figtree', Arial, sans-serif; font-size: .58em; line-height: 0; }
  .fn-ref a { text-decoration: none; color: #2a6cc4; padding: 0 1px; }
  .g-notes { font-family: 'Figtree', Arial, sans-serif; font-size: 13px; line-height: 1.5; color: #6a6964; display: grid; gap: 16px; align-content: start; padding-top: .4em; }
  .g-notes .fn b { color: #2a6cc4; margin-right: 6px; }
  .g-notes .fn:target { color: #161616; }
  .g-notes .aside { padding: 16px 0; border-top: 1px solid #e8e8e5; border-bottom: 1px solid #e8e8e5; color: #2b2a27; }
  .g-notes a { color: inherit; text-underline-offset: 3px; }
  .keep { width: min(1020px, 100%); margin: clamp(64px, 8vw, 120px) auto clamp(64px, 8vw, 120px); }
  .keep h2 { margin: 0; padding-bottom: 10px; border-bottom: 1.5px solid #161616; font-size: 14px; font-weight: 500; color: #6a6964; }
  .keep a { display: flex; justify-content: space-between; align-items: baseline; gap: 24px; padding: 22px 0; border-bottom: 1px solid #e8e8e5; text-decoration: none; color: #161616; }
  .keep b { font-size: clamp(19px, 1.7vw, 24px); font-weight: 700; letter-spacing: -.02em; transition: transform .35s var(--ease-out); }
  .keep a:hover b { transform: translateX(8px); }
  .keep i { font-size: 17px; color: #6a6964; text-align: right; }
  /* chart draw-in */
  .md-chart .curves { clip-path: inset(0 100% 0 0); }
  .md-chart.in .curves { clip-path: inset(0 0 0 0); transition: clip-path 1.8s var(--ease-out); }
  .md-chart .late { opacity: 0; }
  .md-chart.in .late { opacity: 1; transition: opacity .5s ease var(--d, 1s); }
  @media (max-width: 860px) {
    .g { width: calc(100% - 32px); }
    .g-head { grid-template-columns: 1fr; }
    .g-body { grid-template-columns: 1fr; }
    .g-notes { border-top: 1.5px solid #161616; padding-top: 20px; }
    .keep a { flex-direction: column; gap: 4px; }
    .keep i { text-align: left; }
  }
"""

guide_html = """
  <article class="g">
    <header class="g-head">
      <h1></h1>
      <p class="g-dek"></p>
      <div class="g-meta"></div>
    </header>
    <div class="g-chart"></div>
    <div class="g-body">
      <div class="md"></div>
      <aside class="g-notes" aria-label="Notes and sources"></aside>
    </div>
    <nav class="keep" aria-label="More guides"><h2>Keep reading</h2><div class="keep-list"></div></nav>
  </article>
"""

guide_js = """<script src="md.js"></script>
<script>
(async () => {
  // Guides: content/guides.json lists them, each one is content/guides/<path>.md.
  // The address is guide.html#<path>.
  // Guides are switched off in content/site.json for now: send visitors to the docs instead
  const site = await fetch('content/site.json').then(r => r.json()).catch(() => ({}));
  if (!(site.features && site.features.guides)) { location.replace('docs.html'); return; }
  const list = await fetch('content/guides.json').then(r => r.json());
  const g = document.querySelector('.g');
  const NS = 'http://www.w3.org/2000/svg';

  // ::chart forgetting-curve. A simplified, illustrative model with no numbers on it.
  const charts = {
    'forgetting-curve'(fig) {
      const W = 900, H = 300, L = 30, R = 30, T = 60, B = 250, days = 30;
      const x = d => L + (W - L - R) * (d / days) ** .62;   // stretch the first days so the reviews have room
      const y = r => B - (B - T) * r;
      const never = t => .18 + .82 * Math.exp(-t / 1);
      const reviews = [1, 3, 7], hold = [1, 1.4, 3, 40];
      const spaced = t => { let k = 0; while (k < reviews.length && t >= reviews[k]) k++; const t0 = k ? reviews[k - 1] : 0; return .18 + .82 * Math.exp(-(t - t0) / hold[k]); };
      const path = (f, jumps) => {
        let d = '', prev = null;
        for (let i = 0; i <= 600; i++) {
          const t = days * (i / 600);
          if (jumps && prev !== null) { const r = reviews.find(v => prev < v && t >= v); if (r) { d += `L${x(r)} ${y(f(r - 1e-6))} L${x(r)} ${y(1)} `; } }
          d += (d ? 'L' : 'M') + x(t).toFixed(1) + ' ' + y(f(t)).toFixed(1) + ' ';
          prev = t;
        }
        return d;
      };
      fig.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Two curves over 30 days. Without review, memory drops fast and stays low. With reviews on day 1, 3 and 7, it goes back up each time and fades more slowly.">
        ${[1, .5].map(r => `<line x1="${L}" x2="${W - R}" y1="${y(r)}" y2="${y(r)}" stroke="#e8e8e5"/>`).join('')}
        <line x1="${L}" x2="${W - R}" y1="${B}" y2="${B}" stroke="#161616" stroke-width="1.2"/>
        ${[[0, 'DAY 0'], [1, '1'], [3, '3'], [7, '7'], [30, '30']].map(([d, t]) => `<text x="${x(d)}" y="${B + 22}" font-size="11" font-family="ui-monospace, Menlo, monospace" fill="#6a6964" text-anchor="${d ? (d === 30 ? 'end' : 'middle') : 'start'}">${t}</text>`).join('')}
        <g class="curves"><path d="${path(never, false)}" fill="none" stroke="#a9a69e" stroke-width="1.6" stroke-dasharray="3 5" stroke-linecap="round"/>
        <path d="${path(spaced, true)}" fill="none" stroke="#4794ea" stroke-width="2.2" stroke-linejoin="round"/></g>
        ${reviews.map((r, k) => `<circle class="late" style="--d:${.5 + k * .35}s" cx="${x(r)}" cy="${y(1)}" r="5" fill="#d9732f"/>`).join('')}
        <g class="late" style="--d:1.2s" font-family="Figtree, Arial, sans-serif" font-size="13" fill="#161616">
          <line x1="${x(1)}" x2="${x(1)}" y1="${y(1) - 8}" y2="${T - 34}" stroke="#161616"/><text x="${x(1) + 8}" y="${T - 22}">First review</text>
          <line x1="${x(7)}" x2="${x(7)}" y1="${y(1) - 8}" y2="${T - 34}" stroke="#161616"/><text x="${x(7) + 8}" y="${T - 22}">Each gap can be longer than the last</text>
          <text x="${x(16)}" y="${y(spaced(16)) - 14}" fill="#2a6cc4">With spaced reviews</text>
          <text x="${x(16)}" y="${y(never(16)) - 12}" fill="#6a6964">No review</text>
        </g>
      </svg><figcaption>The forgetting curve, simplified. Each review brings recall back up and it fades more slowly afterwards.</figcaption>`;
    }
  };

  let shown = null, seq = 0;
  async function show() {
    const path = decodeURIComponent(location.hash.slice(1)) || list[0].path;
    // footnote links (#fn-1, #ref-1) jump within the guide and don't change the article
    if (shown && !list.some(x => x.path === path) && document.getElementById(path)) return;
    const entry = list.find(x => x.path === path) || list[0];
    const id = ++seq;
    let page;
    try { page = MnemoMD.parse(await MnemoMD.load('content/guides/' + entry.path + '.md')); }
    catch { page = { meta: { title: entry.title, dek: entry.dek }, html: '<p class="missing">This guide is being written.</p>', footnotes: [], asides: [], words: 0 }; }
    if (id !== seq) return;
    shown = entry;
    const m = page.meta;
    document.title = (m.title || entry.title) + ': Mnemo guides';
    g.querySelector('h1').textContent = m.title || entry.title;
    g.querySelector('.g-dek').textContent = m.dek || entry.dek || '';
    g.querySelector('.g-meta').innerHTML = [m.author && 'By ' + m.author, m.date && MnemoMD.date(m.date), page.words > 80 && Math.max(1, Math.round(page.words / 220)) + ' min read'].filter(Boolean).join('<br>');

    // a chart at the very top goes full width above the text
    let html = page.html;
    const top = html.match(/^<figure class="md-chart" data-chart="[\\w-]+"><\\/figure>\\n?/);
    g.querySelector('.g-chart').innerHTML = top ? top[0] : '';
    if (top) html = html.slice(top[0].length);
    g.querySelector('.md').innerHTML = html;
    g.querySelectorAll('.md-chart').forEach(f => charts[f.dataset.chart] && charts[f.dataset.chart](f));

    // side column: footnotes in reading order, with asides placed where they were written
    const notes = [];
    let fnShown = 0;
    const md = g.querySelector('.md');
    md.querySelectorAll('.aside-anchor').forEach(a => {
      const before = [...md.querySelectorAll('.fn-ref')].filter(r => a.compareDocumentPosition(r) & Node.DOCUMENT_POSITION_PRECEDING).length;
      while (fnShown < before && fnShown < page.footnotes.length) notes.push(page.footnotes[fnShown++]);
      notes.push({ aside: page.asides[+a.dataset.aside] });
      a.remove();
    });
    while (fnShown < page.footnotes.length) notes.push(page.footnotes[fnShown++]);
    g.querySelector('.g-notes').innerHTML = notes.map(n => n.aside ? `<p class="aside">${n.aside}</p>` : `<p class="fn" id="fn-${n.id}"><b>${n.n}</b>${n.html}</p>`).join('');

    g.querySelector('.keep-list').innerHTML = list.filter(x => x !== entry).map(x => `<a href="#${x.path}"><b>${x.short}</b><i>${x.dek}</i></a>`).join('');

    const chart = g.querySelector('.md-chart');
    if (chart) {
      if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) chart.classList.add('in');
      else { const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { chart.classList.add('in'); io.disconnect(); } }), { threshold: .35 }); io.observe(chart); }
    }
    if (location.hash) scrollTo({ top: 0 });
  }
  addEventListener('hashchange', show);
  show();
})();
</script>"""

# Newsreader for the guides, hosted here (SIL Open Font License, see fonts/Newsreader-OFL.txt)
serif = '''<style>
  @font-face { font-family: 'Newsreader'; font-style: normal; font-weight: 200 800; font-display: swap; src: url('fonts/newsreader-latin-ext-opsz-normal.woff2') format('woff2'); unicode-range: U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF; }
  @font-face { font-family: 'Newsreader'; font-style: normal; font-weight: 200 800; font-display: swap; src: url('fonts/newsreader-latin-opsz-normal.woff2') format('woff2'); unicode-range: U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD; }
  @font-face { font-family: 'Newsreader'; font-style: italic; font-weight: 200 800; font-display: swap; src: url('fonts/newsreader-latin-ext-opsz-italic.woff2') format('woff2'); unicode-range: U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF; }
  @font-face { font-family: 'Newsreader'; font-style: italic; font-weight: 200 800; font-display: swap; src: url('fonts/newsreader-latin-opsz-italic.woff2') format('woff2'); unicode-range: U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD; }
</style>'''
open(SITE + "docs.html", "w", encoding="utf-8").write(page(
    "Docs: Mnemo", "How to install and use Mnemo: notes, flashcards, mindmaps and sync.", "docs", docs_css, docs_html, docs_js))
open(SITE + "guide.html", "w", encoding="utf-8").write(page(
    "Guides: Mnemo", "Guides on how memory and studying work, and how to use that in Mnemo.", "guide", guide_css, guide_html, guide_js)
    .replace('</head>', serif + '\n</head>', 1))
print("docs ok")


# ---------------------------------------------------------------- Sync
# The sync hub: log in, pick hosted or self-host, and find the setup guides.
GDRIVE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.2 3.5h7.6l6.2 10.7-3.8 6.3H5.8L2 14.2z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M8.2 3.5l6 10.7H22M15.8 3.5 9.8 14.2l-4 6.3M2 14.2h12.2" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>'
ARROW = '<span class="sy-arr" aria-hidden="true">→</span>'
sync_css = """
  body { background: #fff; }
  .sy { width: min(1228px, calc(100% - 32px)); margin: 0 auto; padding: clamp(40px, 5vw, 80px) 0 0; }

  /* Hero, based on Torstein's "For your eyes only" study: one flashcard, on your device or in the cloud */
  .fy { display: grid; grid-template-columns: 46% 54%; align-items: center; }
  .fy-text { padding: 24px 11% 24px 4%; }
  .fy h1 { margin: 0; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; font-size: clamp(60px, 6.75vw, 99px); line-height: .99; letter-spacing: .01em; color: #161616; }
  .fy-lede { margin: 25px 0 0; max-width: 21em; font-size: clamp(17px, 1.46vw, 21px); line-height: 1.52; letter-spacing: -.01em; color: #161616; }
  .fy-aside { margin: 40px 0 0; max-width: 26em; font-size: clamp(14px, 1.15vw, 16px); line-height: 1.5; color: #515151; }
  .fy-aside strong { display: block; font-weight: 600; color: #161616; }
  .fy-fig { margin: 0; position: relative; overflow: hidden; isolation: isolate; container-type: inline-size; aspect-ratio: 1.27; border-radius: clamp(20px, 2vw, 32px); background: #b3cafb; transition: background .5s; }
  .fy-fig.cloud { background: #b1e3c8; }
  .fy-card { position: absolute; z-index: 2; top: 17%; left: 11%; width: 65%; aspect-ratio: 1.52; transform: rotate(-6deg); transition: transform .55s cubic-bezier(.2, .85, .26, 1.3); cursor: pointer; }
  .cloud .fy-card { transform: rotate(4deg) translate(0, -2%); }
  .fy-page { position: absolute; inset: 0; padding: 5.2cqw; background: #fcfcf6; border-radius: 2.5cqw; box-shadow: 0 2cqw 5cqw #16162a16, 0 .6cqw 1.1cqw #16162a09; }
  .fy-back { position: absolute; inset: 0; background: #fee29d; border-radius: 2.5cqw; transform: rotate(9deg) translate(1%, 3%); transition: transform .5s; box-shadow: 0 2cqw 4cqw #16162a10; }
  .cloud .fy-back { transform: rotate(-8deg) translate(-1%, 2%); }
  .fy-meta { display: flex; align-items: center; gap: 1cqw; font-size: 2.25cqw; color: #595952; }
  .fy-meta svg { width: 3.2cqw; height: 3.2cqw; }
  .fy-q { margin-top: 3.6cqw; max-width: 95%; font-weight: 650; letter-spacing: -.042em; font-size: 4.24cqw; line-height: 1.13; }
  .fy-a { margin-top: 3cqw; font-size: 3cqw; letter-spacing: -.025em; }
  .fy-mito { position: absolute; right: 4.3cqw; bottom: 3.5cqw; width: 14cqw; transform: rotate(-26deg); }
  .fy-cipher { position: absolute; inset: 5cqw; overflow: hidden; display: flex; align-items: center; word-break: break-all; font: 500 2.28cqw/1.45 ui-monospace, 'SF Mono', Menlo, monospace; }
  .fy [hidden] { display: none !important; }
  .fy-creature { position: absolute; width: 65%; height: 107%; top: 17%; left: 69%; border-radius: 49% 50% 0 0; background: #161616; transform: rotate(-13deg); transition: transform .55s; }
  .fy-eyes { position: absolute; display: flex; gap: 2.55cqw; top: 26%; left: 24%; transform: rotate(6deg); }
  .fy-eyes i { display: block; width: 5.1cqw; height: 9.6cqw; background: #fcfcf6; border-radius: 6cqw; animation: fy-blink 5.2s infinite; transition: height .24s, width .24s, margin .24s; }
  .cloud .fy-creature { transform: translate(3%, 6%) rotate(-7deg); }
  .cloud .fy-eyes i { animation: none; height: 1.4cqw; width: 6cqw; margin-top: 4cqw; }
  @keyframes fy-blink { 0%, 92%, 97%, 100% { transform: scaleY(1); } 94%, 95% { transform: scaleY(.08); } }
  .fy-controls { position: absolute; z-index: 3; bottom: 7%; left: 50%; transform: translateX(-50%); display: flex; padding: 4px; border-radius: 100px; background: #fcfcf6; white-space: nowrap; box-shadow: 0 3px 10px #1111; }
  .fy-controls button { min-height: 42px; padding: .9em 1.4em; border: 0; border-radius: 100px; background: none; color: #161616; font-family: inherit; font-size: clamp(13px, 2.35cqw, 16px); font-weight: 600; line-height: 1.05; letter-spacing: -.02em; cursor: pointer; transition: color .2s, background .2s; }
  .fy-controls button[aria-pressed="true"] { background: #161616; color: #fcfcf6; }
  .fy-controls button[aria-pressed="false"]:hover { background: #1616160d; }
  @media (max-width: 850px) {
    .fy { grid-template-columns: 100%; max-width: 600px; gap: 25px; margin: 0 auto; }
    .fy-text { display: contents; }
    .fy h1 { font-size: clamp(54px, 11.8vw, 80px); line-height: 1.02; padding: 0 12px; }
    .fy h1 br { display: none; }
    .fy-lede { margin-top: -10px; max-width: 26em; padding: 0 12px; }
    .fy-aside { order: 3; margin: 0; max-width: none; padding: 0 12px; }
    .fy-fig { aspect-ratio: 1.18; }
  }
  @media (max-width: 540px) {
    .fy h1 br { display: block; }
    .fy-fig { aspect-ratio: 1.03; }
    .fy-controls { bottom: 6%; }
    .fy-card { top: 16%; left: 7.7%; width: 68%; }
    .fy-q { font-size: 4.67cqw; } .fy-meta { font-size: 2.9cqw; } .fy-a { font-size: 3.6cqw; } .fy-cipher { font-size: 2.44cqw; }
    .fy-creature { top: 11%; }
    .fy-controls button { padding: 10px 15px; }
  }

  .sy-cards { margin-top: clamp(80px, 9vw, 136px); display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
  .sy-card { display: flex; flex-direction: column; min-height: 460px; padding: clamp(28px, 3vw, 44px); border-radius: 32px; background: #f5f5f2; color: #161616; }
  .sy-card.dark { background: #161616; color: #f7f7ef; }
  .sy-card h2 { margin: 0; font-family: 'Mnemo Sans', 'Figtree', Arial, sans-serif; font-weight: 900; letter-spacing: .01em; font-size: clamp(36px, 3.6vw, 56px); line-height: 1; }
  .sy-card > p { margin: 14px 0 0; max-width: 24em; font-size: 17px; line-height: 1.5; color: #5f5e5a; }
  .sy-card.dark > p { color: rgba(247,247,239,.62); }
  .sy-rows { margin: auto 0 0; padding: 36px 0 0; list-style: none; }
  .sy-rows li { display: flex; align-items: center; gap: 14px; padding: 16px 0; border-top: 1px solid #e2e1db; font-size: 16px; }
  .sy-card.dark .sy-rows li { border-top-color: rgba(247,247,239,.14); }
  .sy-rows b { font-weight: 600; }
  .sy-rows .sub { margin-left: auto; text-align: right; color: #6a6964; }
  .sy-card.dark .sy-rows .sub { color: rgba(247,247,239,.55); }
  .sy-rows svg { width: 22px; height: 22px; flex: none; }
  .sy-rows a { display: flex; align-items: center; gap: 14px; width: 100%; min-height: 44px; margin: -11px 0; color: inherit; text-decoration: none; }
  .sy-rows a:hover .sy-arr { transform: translateX(4px); }
  .sy-arr { display: inline-block; transition: transform .3s var(--spring); }
  .sy-foot { margin-top: 22px; display: flex; flex-wrap: wrap; align-items: center; gap: 10px 18px; font-size: 15px; }
  .sy-btn { display: inline-flex; align-items: center; height: 42px; padding: 0 18px; border-radius: 999px; font-size: 15px; text-decoration: none; }
  .sy-card.dark .sy-btn { border: 1.5px solid rgba(247,247,239,.3); color: rgba(247,247,239,.75); }
  .sy-card .sy-btn.main { background: #161616; color: #f7f7ef; }
  .sy-card .sy-btn.main:hover { background: #2c2c2a; }
  .sy-login-link { display: inline-flex; align-items: center; min-height: 44px; color: rgba(247,247,239,.75); text-underline-offset: 3px; }
  .sy-login-link:hover { color: #f7f7ef; }

  .sy-body { padding: 0 clamp(20px, 2vw, 28px); }
  .sy-body h2 { margin: clamp(72px, 8vw, 120px) 0 18px; font-size: clamp(20px, 1.6vw, 23px); font-weight: 700; letter-spacing: -.02em; color: #161616; }
  .sy-guides { list-style: none; margin: 0; padding: 0; border-top: 1.5px solid #161616; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .sy-guides a { display: block; height: 100%; padding: 20px 24px 24px 0; border-bottom: 1px solid #e4e3de; color: #161616; text-decoration: none; }
  .sy-guides li + li a { padding-left: 24px; border-left: 1px solid #e4e3de; }
  .sy-guides b { display: flex; justify-content: space-between; font-size: 18px; font-weight: 700; letter-spacing: -.01em; }
  .sy-guides span { display: block; margin-top: 6px; font-size: 15px; line-height: 1.5; color: #6a6964; }
  .sy-guides a:hover .sy-arr { transform: translateX(4px); }
  .sy-end { height: clamp(80px, 10vw, 140px); }

  @media (max-width: 860px) {
    .sy { width: calc(100% - 20px); }
    .sy-cards, .sy-guides { grid-template-columns: 1fr; }
    .sy-card { min-height: 0; border-radius: 22px; }
    .sy-guides li + li a { padding-left: 0; border-left: 0; }
  }
"""

sync_html = f"""
  <article class="sy">
    <section class="fy" aria-labelledby="fy-title">
      <div class="fy-text">
        <h1 id="fy-title" class="rv">Encrypted <br>sync</h1>
        <p class="fy-lede rv" style="--d:100ms">Sync is coming in a future update. Your library will be encrypted on your device before it is uploaded. Only your devices can read it.</p>
        <p class="fy-aside rv" style="--d:180ms"><strong>Keep your library on at least one device.</strong> We can't restore it for you.</p>
      </div>
      <figure class="fy-fig rv" style="--d:120ms" aria-label="An example flashcard before and after encryption">
        <div class="fy-creature" aria-hidden="true"><div class="fy-eyes"><i></i><i></i></div></div>
        <div class="fy-card" id="fy-card">
          <div class="fy-back"></div>
          <div class="fy-page">
            <div class="fy-front">
              <div class="fy-meta"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="7" width="16" height="13" rx="2"/><path d="M2 15V5q0-2 2-2h14"/></svg>Biology</div>
              <div class="fy-q">Which organelle makes most of the cell's ATP?</div>
              <div class="fy-a">The mitochondrion.</div>
              <svg aria-hidden="true" class="fy-mito" viewBox="0 0 108 61" fill="none" stroke="#171717" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 30C4 10 32 5 56 8S99 4 104 26 79 57 56 54 4 57 4 30Z" fill="#ffe19a"/><path d="M13 30Q13 21 23 19C34 17 24 40 32 39S34 14 44 15 43 34 51 34 54 16 62 17 59 42 68 41 69 16 81 17C101 19 99 43 84 45 75 47 86 27 78 27S77 48 61 47Q44 47 44 42C44 38 47 31 42 31S41 46 33 46Q12 46 13 30Z" stroke-width="2.1"/></svg>
            </div>
            <div class="fy-cipher" hidden aria-label="An encrypted copy of the biology card"><span aria-hidden="true">F4pzGl2CzAhxEOSBinM1OaOFSwiVw/1jFjYvsPy6tLBXi0WDVuObBGGnr8qngqH0u9cssJckfZx6KT1yfaFjcfJfK3PHk04ETdvyNo/lquQhmXDD9WKyZ2L3ihpl4/9qNklrPupZGgSKXV8O1rmFYC8E63FIWo8jZ5izA0eUrZenVkp2NHhjGyY2TPTXTqXrydKdEp+eXRgxIlC3AXNcTBAUyGWG6MuGbnGmYQ==</span></div>
          </div>
        </div>
        <div class="fy-controls" role="group" aria-label="View the same flashcard in two places">
          <button type="button" aria-controls="fy-card" aria-pressed="true">On your device</button>
          <button type="button" aria-controls="fy-card" aria-pressed="false">In the cloud</button>
        </div>
      </figure>
    </section>

    <div class="sy-cards">
      <section class="sy-card dark rv" aria-labelledby="sy-hosted">
        <h2 id="sy-hosted">Hosted</h2>
        <p>We store your encrypted library on our servers.</p>
        <ul class="sy-rows">
          <li><b>Free</b><span class="sub">1 GB</span></li>
          <li><b>Paid</b><span class="sub">More storage</span></li>
        </ul>
        <div class="sy-foot"><span class="sy-btn" aria-disabled="true">Coming soon</span></div>
      </section>
      <section class="sy-card rv" style="--d:90ms" aria-labelledby="sy-self">
        <h2 id="sy-self">Self-host</h2>
        <p>Store your encrypted library in your own cloud storage.</p>
        <ul class="sy-rows">
          <li>{GDRIVE}<b>Google Drive</b><span class="sub">Coming soon</span></li>
        </ul>
      </section>
    </div>

    <div class="sy-body">
      <h2>Guides</h2>
      <ul class="sy-guides">
        <li><a href="docs.html#sync/set-up-sync/how-it-will-work"><b>How sync will work {ARROW}</b><span>Encryption and what to expect.</span></a></li>
        <li><a href="docs.html#sync/set-up-sync/where-your-library-can-be-stored"><b>Where your library is stored {ARROW}</b><span>Your own cloud storage or Mnemo hosted.</span></a></li>
        <li><a href="docs.html#sync/set-up-sync/what-is-synced"><b>What is synced {ARROW}</b><span>Notes, flashcards, mindmaps and attachments.</span></a></li>
      </ul>
    </div>
    <div class="sy-end"></div>
  </article>
"""

sync_js = """<script>
(() => {
  // Toggle the card between "On your device" and "In the cloud"; the cipher scrambles in when it switches
  const fig = document.querySelector('.fy-fig'), card = fig.querySelector('.fy-card');
  const front = fig.querySelector('.fy-front'), back = fig.querySelector('.fy-cipher'), buttons = [...fig.querySelectorAll('.fy-controls button')];
  const encrypted = back.textContent, reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let timer;
  function select(cloud) {
    if (fig.classList.contains('cloud') === cloud) return;
    clearInterval(timer);
    fig.classList.toggle('cloud', cloud);
    buttons.forEach((b, i) => b.setAttribute('aria-pressed', String(!!i === cloud)));
    front.hidden = cloud; back.hidden = !cloud;
    back.firstElementChild.textContent = encrypted;
    if (cloud && !reduce.matches) {
      let step = 0;
      timer = setInterval(() => {
        step++;
        back.firstElementChild.textContent = encrypted.slice(0, step * 23) + Array.from(encrypted.slice(step * 23), () => encrypted[Math.floor(Math.random() * encrypted.length)]).join('');
        if (step * 23 >= encrypted.length) clearInterval(timer);
      }, 38);
    }
  }
  buttons.forEach((b, i) => b.onclick = () => select(!!i));
  card.onclick = () => select(!fig.classList.contains('cloud'));
})();
</script>"""

open(SITE + "sync.html", "w", encoding="utf-8").write(page(
    "Sync: Mnemo", "End-to-end encrypted sync for Mnemo. Use Mnemo's hosted storage or your own cloud storage.", "sync", sync_css, sync_html, sync_js))
print("sync ok")

# ---------------------------------------------------------------- 404
nf_css = """
  body { background: #fff; }
  .nf { width: min(1228px, calc(100% - 32px)); margin: 0 auto; min-height: 62vh; display: grid; place-content: center; justify-items: start; gap: 22px;
    padding: clamp(56px, 8vw, 120px) clamp(20px, 2vw, 28px); }
  .nf-eyes { display: grid; place-items: center; width: 92px; height: 92px; border-radius: 28px; background: #161616; }
  .nf-eyes div { display: flex; gap: 10px; align-items: center; animation: nf-look 5s var(--ease-out) infinite; }
  .nf-eyes i { display: block; width: 14px; height: 26px; border-radius: 99px; background: #f7f7ef; transform: rotate(-8deg); }
  .nf-eyes i + i { margin-top: -8px; }
  @keyframes nf-look { 0%, 18% { transform: translate(-6px, 0); } 30%, 48% { transform: translate(6px, 0); } 60%, 78% { transform: translate(0, 5px); } 100% { transform: translate(-6px, 0); } }
  .nf h1 { margin: 0; font-size: clamp(44px, 6vw, 88px); line-height: 1; color: #161616; }
  .nf p { margin: 0; font-size: 18px; line-height: 1.5; color: #5f5e5a; }
  .nf-links { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 6px; }
  .nf-links a { display: inline-flex; align-items: center; height: 42px; padding: 0 18px; border-radius: 999px; border: 1.5px solid #d6d5cf; color: #161616; text-decoration: none; font-size: 15px; transition: border-color .15s ease; }
  .nf-links a:hover { border-color: #161616; }
  .nf-links a:first-child { background: #161616; border-color: #161616; color: #f7f7ef; }
"""
nf_html = """
  <section class="nf">
    <div class="nf-eyes" aria-hidden="true"><div><i></i><i></i></div></div>
    <h1 class="display">Page not found</h1>
    <p>This page does not exist or has moved.</p>
    <div class="nf-links"><a href="index.html">Go to the home page</a><a href="docs.html">Docs</a></div>
  </section>
"""
open(SITE + "404.html", "w", encoding="utf-8").write(page(
    "Page not found: Mnemo", "This page does not exist or has moved.", "404", nf_css, nf_html, ""))
print("404 ok")


# ---------------------------------------------------------------- Privacy (switched off until checked)
legal_css = docs_css + """
  .legal { width: min(820px, calc(100% - 32px)); margin: 0 auto; padding: clamp(48px, 6vw, 96px) 0 0; }
  .legal .doc { max-width: none; }
"""
legal_html = """
  <div class="legal">
    <article class="doc">
      <h1></h1>
      <p class="doc-intro"></p>
      <div class="md"></div>
      <div class="doc-end"></div>
    </article>
  </div>
"""
legal_js = """<script src="md.js"></script>
<script>
(async () => {
  // The privacy page is switched off in content/site.json until the policy is confirmed:
  // send visitors to the home page instead, the same way the guides do.
  const site = await fetch('content/site.json').then(r => r.json()).catch(() => ({}));
  if (!(site.features && site.features.privacy)) { location.replace('index.html'); return; }
  // The text lives in content/legal/privacy.md
  const file = 'legal/privacy.md';
  const page = MnemoMD.parse(await MnemoMD.load('content/' + file));
  const doc = document.querySelector('.doc');
  doc.querySelector('h1').textContent = page.meta.title;
  doc.querySelector('.doc-intro').textContent = page.meta.intro || '';
  doc.querySelector('.md').innerHTML = page.html;
  doc.querySelector('.doc-end').innerHTML = '<span></span><span class="doc-meta">Updated ' + MnemoMD.date(page.meta.updated) + '</span>';
})();
</script>"""
open(SITE + "privacy.html", "w", encoding="utf-8").write(page(
    "Privacy policy: Mnemo", "How Mnemo handles your data.", "privacy", legal_css, legal_html, legal_js))
print("privacy ok")
