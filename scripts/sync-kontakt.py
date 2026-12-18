"""Kopierar kontaktformuläret och arbetsprocessen (HTML, CSS och JS) från sabimedia.html till de fristående sidorna,
så att formuläret är likadant överallt. Ändra formuläret i sabimedia.html; körs av build-site.sh.

Var formuläret finns och var det kommer ifrån:
  startsidan (sabimedia.html)  originalet, det enda stället att ändra i
  /kontakt                     byggs från startsidan av build-pages.py (samma formulär, rubriken som h1)
  /om-oss                      kopieras hit av det här skriptet, mellan kontakt-markörerna
Arbetsprocessen kopieras på samma sätt från startsidan till /om-oss (process-markörerna).
/boka har ett eget formulär med kalender för att boka samtal och hör inte hit."""
import re

src = open("sabimedia.html", encoding="utf-8").read()

def part(text, start, end):
    m = re.search(re.escape(start) + r"[^\n]*\n(.*?)" + re.escape(end), text, re.S)
    if not m: raise SystemExit(f"sync-kontakt: hittar inte {start}")
    return m.group(1)

css = part(src, "/* kontakt-css-1 start", "/* kontakt-css-1 slut */") + part(src, "/* kontakt-css-2 start", "/* kontakt-css-2 slut */")
html = part(src, "<!-- kontakt-html start", "      <!-- kontakt-html slut -->")
js = part(src, "/* kontakt-js start", "/* kontakt-js slut */")
# På Om oss sitter ankaret #kontakt på själva rutan
html = html.replace('<div class="contact">', '<div class="contact" id="kontakt">', 1)

# Arbetsprocessen ("Från idé till färdig hemsida, steg för steg") med trappan och animationerna
p_css = part(src, "/* process-css start", "/* process-css slut */")
p_html = part(src, "<!-- process-html start", "  <!-- process-html slut -->")
p_js1 = part(src, "/* process-js-1 start", "/* process-js-1 slut */")
p_js2 = part(src, "/* process-js-2 start", "  /* process-js-2 slut */")
# Om oss har ingen egen band-sektion: rubriken får sidans rubrikstil, allt flyttas in två steg
p_html = p_html.replace('<section class="section band" id="sa-funkar-det">', '<section class="process-wrap" id="sa-funkar-det">', 1)
p_html = p_html.replace("<h2>", '<h2 class="sec-h">', 1)
p_html = "".join(("    " + l if l.strip() else l) for l in p_html.splitlines(True))

for name in ("om-oss.html",):
    page = open(name, encoding="utf-8").read()
    new = page
    for start, end, body in (("/* kontakt-css start */\n", "/* kontakt-css slut */", css),
                             ("<!-- kontakt-html start -->\n", "      <!-- kontakt-html slut -->", html),
                             ("/* kontakt-js start */\n", "/* kontakt-js slut */", js),
                             ("/* process-css start */\n", "/* process-css slut */", p_css),
                             ("<!-- process-html start -->\n", "      <!-- process-html slut -->", p_html),
                             ("/* process-js-1 start */\n", "/* process-js-1 slut */", p_js1),
                             ("/* process-js-2 start */\n", "  /* process-js-2 slut */", p_js2)):
        new, n = re.subn(re.escape(start) + r".*?" + re.escape(end), lambda m: start + body + end, new, flags=re.S)
        if n != 1: raise SystemExit(f"sync-kontakt: markören {start.strip()} saknas i {name}")
    if new != page:
        open(name, "w", encoding="utf-8").write(new)
        print("sync-kontakt: uppdaterade", name)
