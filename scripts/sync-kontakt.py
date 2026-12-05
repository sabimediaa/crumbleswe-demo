"""Kopierar kontaktformuläret (HTML, CSS och JS) från sabimedia.html till de fristående sidorna,
så att formuläret är likadant överallt. Ändra formuläret i sabimedia.html; körs av build-site.sh."""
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

for name in ("om-oss.html",):
    page = open(name, encoding="utf-8").read()
    new = page
    for start, end, body in (("/* kontakt-css start */\n", "/* kontakt-css slut */", css),
                             ("<!-- kontakt-html start -->\n", "      <!-- kontakt-html slut -->", html),
                             ("/* kontakt-js start */\n", "/* kontakt-js slut */", js)):
        new, n = re.subn(re.escape(start) + r".*?" + re.escape(end), lambda m: start + body + end, new, flags=re.S)
        if n != 1: raise SystemExit(f"sync-kontakt: markören {start.strip()} saknas i {name}")
    if new != page:
        open(name, "w", encoding="utf-8").write(new)
        print("sync-kontakt: uppdaterade", name)
