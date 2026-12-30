"""Sajtens färger: rött, vinrött och persika från startsidans bilder (bilder/hem-topp-*.webp).

Hela sajten använder nu de röda färgerna; startsidans bilder och sektionsregler (BAKGRUND) gäller bara startsidan. Därför ändras inga färger
i själva CSS:en. Skriptet läser i stället all CSS i sabimedia.html, hittar varje regel med en blå
färg och skriver samma regel med den nya färgen, men bara för sidan som har .hero (startsidan).
Reglerna hamnar i <style id="hem-farger"> längst ner i <head>.

Kör igen efter att CSS:en på startsidan ändrats:  python3 scripts/hem-farger.py
"""
import re

FIL = "sabimedia.html"
# Övriga sidor med egen CSS får samma färger (men inte startsidans bilder och sektionsregler i BAKGRUND)
ANDRA = ["om-oss.html", "boka.html", "branscher.html", "integritetspolicy.html", "villkor.html"]

# Blå färg -> färg från bilden
KARTA = {
    "#00105b": "#8a1616",  # knappar och loggblått -> djupt rött
    "#000a3d": "#5c0b0e",  # hover på knappar
    "#26357a": "#a8302b",  # ovansidan på mörka klossen
    "#0e2230": "#3b0306",  # mörk petrol -> vinrött
    "#04141a": "#2a0204",
    "#123446": "#5a0b0f",
    "#1d4f60": "#7c1416",
    "#1d3a4c": "#4a080b",
    "#07131b": "#1f0203",
    "#050d13": "#1a0102",
    "#2b7484": "#b12623",  # turkos accent -> rött
    "#8ccfd3": "#fdc1ad",  # ljus turkos -> persika
    "#cdeef0": "#ffe2d6",
    "#bfe6e8": "#fbd0c2",
    "#d3e4e8": "#f6d6cc",
    "#e6f1f3": "#fdeae2",
    "#e6f1f4": "#fdeae2",
    "#e4f0f2": "#fde9e1",
    "#eef6f8": "#fff0ea",
    "#dcebef": "#fde3d9",
    "#b3cfd6": "#f0b8a8",
    "#e3edf0": "#fbe6de",
    "#cbdbe0": "#efd0c5",
    "#c2d4da": "#eec5b8",
    "#c9dde2": "#efcfc4",
    "#9fbcc4": "#e3a595",
    "#d3dcf5": "#f7d3cb",
    "#dce7eb": "#f2dcd3",
    "#f4f8f9": "#ffffff",
    "#0b1a23": "#2a0f10",
    "#4b5f68": "#6b4542",
    # Ljusa blågrå ytor och kodfärger i illustrationerna
    "#e7f1f4": "#fdeee7", "#eef5f7": "#fff2ec", "#e2e9ec": "#f6e4dd", "#d3dde1": "#ecd3ca",
    "#eef4f6": "#fdf0ea", "#0a1a25": "#2a0a0c", "#1c3444": "#4a1012", "#e3eef1": "#fbe7df",
    "#e7f3f5": "#fdeee8", "#8aa7b0": "#c79a90", "#8f9bd1": "#e08f7f", "#9db4bd": "#d5a89d",
    "#c9dbe1": "#efd3c9", "#3f5d6b": "#7a3b37", "#6f8a94": "#a07068", "#6f8c98": "#a07068",
    "#7fd0e6": "#fdc1ad", "#a9b4ff": "#ffb3a0", "#2a4656": "#6a1a1a", "#c4d4d9": "#eccbc0",
    "#05080a": "#120102", "#e3eaee": "#f8e1d8", "#f0f6f8": "#fff1eb", "#f2f8f9": "#fff4ef",
    "#eef4f6": "#fdf0ea", "#e7f1f4": "#fdeee7", "#f4f7f8": "#fff4ef",
    # Blått som bara finns på de andra sidorna
    "#b9ccd2": "#e8c3b8", "#e0ecff": "#fde3d9", "#1d4ed8": "#b12623", "#c8d9de": "#efcfc4",
    "#d9eaee": "#f8e0d7", "#c9b3f2": "#f3b9a8", "#d5e3e8": "#f4dbd2", "#3f8796": "#a8302b",
    "#24536a": "#6a1a1a", "#1b3a4c": "#4a080b", "#cfe5e9": "#f9ddd3", "#f3f8fa": "#fff5f1",
}
RGBA = {
    "0,16,91": "138,22,22",
    "43,116,132": "177,38,35",
    "140,207,211": "253,193,173",
    "2,8,14": "42,2,4",
    "11,26,35": "42,15,16",
    "14,34,48": "59,3,6",
    "4,14,20": "30,2,3",
    "0,8,30": "42,2,4",
}

# Färgvariablerna för hela startsidan
VARIABLER = """:root{
  --bg:#ffffff;
  --ink:#2a0f10;
  --ink-soft:#6b4542;
  --line:#f2dcd3;
  --accent:#8a1616;
  --accent-deep:#5c0b0e;
  --accent-soft:#fde9e1;--accent-2:#b12623;--lavender:#fdc1ad;
  --plum:#3b0306;
}"""

# Bakgrundsbilden ligger still bakom hela startsidan. Överst syns den helt, längre ner ligger
# ett ljust lager över den så att texten går att läsa.
BAKGRUND = """body:has(.hero){background:#ffffff}
body:has(.hero) main > :not(.hero){position:relative;background-color:#fff}
/* Paketen: här syns bilden mellan korten. Rubriken får en vit platta så att de går att läsa */
/* Paketen: vit bakgrund, utan bild */
body:has(.hero) main > #priser{background:#fff}
/* Övergången från bilden i paketen till den vita SEO-delen: det vita börjar högre upp, bakom nedre delen av rutan
   "Vill du se hur din sajt kan se ut?", med stora rundade hörn. Innehållet i SEO-delen står kvar där det var */
/* "Nästa steg" står mitt emellan hjälprutorna ovanför och den vita SEO-delen nedanför: lika stort avstånd på båda sidor */
body:has(.hero) #priser .see-stage{position:relative;z-index:2;margin-top:clamp(56px,6vw,88px);margin-bottom:0}
body:has(.hero) main > #priser{padding-bottom:clamp(56px,6vw,88px)}
body:has(.hero) #priser .plan-help{margin-bottom:0}
/* Paketkorten: extra luft runt innehållet */
body:has(.hero) #priser .plan{padding:clamp(34px,4vw,52px) clamp(28px,3.4vw,48px)}
/* Tjockare kant runt paketen så att de syns och läses lättare mot bandet */
body:has(.hero) #priser .plan{border:3px solid #dc9483}
body:has(.hero) #priser .plan.featured{border:3px solid #8a1616}
body:has(.hero) main > #seo-och-webbdesign{z-index:1;margin-top:0;padding-top:clamp(64px,6vw,90px) !important;border-radius:clamp(28px,5vw,72px) clamp(28px,5vw,72px) 0 0;box-shadow:0 -24px 48px -30px rgba(59,3,6,.35)}
body:has(.hero) #priser > .wrap > .section-head{background:#fff;border-radius:clamp(18px,2.4vw,28px);padding:clamp(22px,3vw,36px);box-shadow:0 24px 50px -36px rgba(59,3,6,.45)}
body:has(.hero) footer{position:relative;z-index:0}
/* Du äger allt: bilden med det mörkröda bandet (bilder/agande-bakgrund-*.webp) som bakgrund över hela delen */
body:has(.hero) main > #agande{background:#d6d6d6 url(bilder/agande-bakgrund-1600.webp) center/cover no-repeat}
@media (max-width:900px){body:has(.hero) main > #agande{background-image:url(bilder/agande-bakgrund-900.webp)}}
/* Texten står på en vit platta så att den går att läsa ovanpå bilden */
body:has(.hero) #agande .section-head{align-self:start;background:#fff;border-radius:clamp(20px,2.4vw,28px);padding:clamp(24px,3vw,40px);box-shadow:0 30px 60px -36px rgba(37,35,33,.55)}
/* Delarna ovanför och under "Du äger allt" har rundade hörn mot bilden: SEO-delen nedtill och Frågor upptill.
   De går in en bit över bilden, och "Du äger allt" får lika mycket extra luft så att innehållet står kvar */
body:has(.hero) main{--agande-r:clamp(28px,5vw,72px)}
body:has(.hero) main > #seo-och-webbdesign{border-bottom-left-radius:var(--agande-r);border-bottom-right-radius:var(--agande-r);margin-bottom:calc(-1 * var(--agande-r))}
body:has(.hero) main > #fragor{z-index:1;margin-top:calc(-1 * var(--agande-r));padding-top:var(--agande-r) !important;border-radius:var(--agande-r) var(--agande-r) 0 0;box-shadow:0 -24px 48px -30px rgba(37,35,33,.35)}
body:has(.hero) main > #agande{padding-top:calc(var(--agande-r) + clamp(64px,8vw,120px)) !important;padding-bottom:calc(clamp(64px,9vw,120px) + var(--agande-r))}
/* Siffrorna under introt (från 1 500 kr / 24 tim / 0 kr) enligt varumärkesprofilen: varm beige #ECE2D3, SABI-rött #9E0E12
   och mjukt svart #252321. Tre rundade kort i enfärgade bakgrunder med stora, tydliga siffror; det röda kortet i mitten är det
   enda starka inslaget. Korten är inga knappar och rör sig inte när man pekar på dem */
body:has(.hero) .intro-stats{max-width:980px;gap:clamp(10px,1.4vw,16px);padding:0;border-top:0;margin-top:clamp(24px,3vw,40px)}
body:has(.hero) .intro-stats .stat,body:has(.hero) .intro-stats .stat + .stat{position:relative;overflow:hidden;isolation:isolate;justify-content:flex-start;gap:16px;padding:clamp(20px,2.2vw,28px) clamp(20px,2.2vw,26px);border:0;border-radius:24px;background:#fde9e1;color:#3b0306}
body:has(.hero) .intro-stats .stat-ico{width:48px;height:48px;background:#fff;color:#8a1616}
body:has(.hero) .intro-stats .stat-num{font-family:var(--display);font-size:clamp(1.5rem,2.2vw,1.85rem);font-weight:700;letter-spacing:-.03em;line-height:1.05;color:#3b0306}
body:has(.hero) .intro-stats .stat-num small{font-family:var(--body);font-size:.5em;font-weight:600;letter-spacing:0;color:#6b4542}
body:has(.hero) .intro-stats .stat-txt{gap:5px}
body:has(.hero) .intro-stats .stat-txt > span{font-size:.9rem;font-weight:500;color:#6b4542}
/* Det röda kortet i mitten */
body:has(.hero) .intro-stats .stat.reply-clock{background:#8a1616;color:#fff}
body:has(.hero) .intro-stats .stat.reply-clock .stat-num{color:#fff}
body:has(.hero) .intro-stats .stat.reply-clock .stat-txt > span{color:rgba(255,255,255,.86)}
body:has(.hero) .intro-stats .stat.reply-clock .stat-ico{background:rgba(255,255,255,.12);color:#fff}
body:has(.hero) .intro-stats .reply-clock .rc-track{stroke:rgba(255,255,255,.22)}
body:has(.hero) .intro-stats .reply-clock .rc-t{stroke:rgba(255,255,255,.3)}
body:has(.hero) .intro-stats .reply-clock .rc-t.lit,body:has(.hero) .intro-stats .reply-clock:not(.rc-live) .rc-t,body:has(.hero) .intro-stats .reply-clock.rc-full .rc-track{stroke:#fff}
body:has(.hero) .intro-stats .reply-clock .rc-sweep path{stroke:#fff}body:has(.hero) .intro-stats .reply-clock .rc-sweep circle{fill:#fff}
body:has(.hero) .intro-stats .reply-clock .rc-num{fill:#fff}
body:has(.hero) .intro-stats .reply-clock .rc-done circle{fill:#fff}body:has(.hero) .intro-stats .reply-clock .rc-done path{stroke:#8a1616}
@media (max-width:760px){body:has(.hero) .intro-stats{max-width:460px;gap:10px}body:has(.hero) .intro-stats .stat,body:has(.hero) .intro-stats .stat + .stat{padding:18px 20px;border-radius:20px}}
/* Webbdesign, UX-design och webbutveckling: inget skarpt rött. Bara ljusa toner och mörkt vinrött/nästan svart */
body:has(.hero) #webbdesign-och-utveckling{--accent:#3b0306;--accent-deep:#2a0204;--accent-2:#5c0b0e;--accent-soft:#f6eeeb;--lavender:#e6d6d1}
body:has(.hero) #webbdesign-och-utveckling .wd-flow{background:linear-gradient(#faf6f4,#fdfbfa)}
body:has(.hero) #webbdesign-och-utveckling .wd-bar{background:#ebe2df}
body:has(.hero) #webbdesign-och-utveckling .wd-ico{background:#f6eeeb;color:#3b0306}
body:has(.hero) #webbdesign-och-utveckling .wd-n{color:#5c0b0e}
body:has(.hero) #webbdesign-och-utveckling .wd-link-ico{color:#3b0306}
body:has(.hero) #webbdesign-och-utveckling .wi-live-sida{background:radial-gradient(120% 90% at 80% 100%,#4a1d1f 0%,#2a0a0c 55%,#1a0506 100%)}
body:has(.hero) #webbdesign-och-utveckling .wi-live-sida .wi-txt em{background:#e6d6d1}
body:has(.hero) #webbdesign-och-utveckling .wi-mobil-in{background:linear-gradient(170deg,#1a0506 0%,#2e0b0d 70%,#4a1d1f 100%)}
body:has(.hero) #webbdesign-och-utveckling .wi-mini-logo{background:#3b0306}
body:has(.hero) #webbdesign-och-utveckling .wi-caret,body:has(.hero) #webbdesign-och-utveckling .wi-live-sida em{background:#e6d6d1}
body:has(.hero) #webbdesign-och-utveckling .wd-ill-kod{background:#1f0507}
body:has(.hero) #webbdesign-och-utveckling .wd-ill-kod .k{color:#f1d6cf}body:has(.hero) #webbdesign-och-utveckling .wd-ill-kod .v{color:#e6c7bf}
/* Omdömet i kundcaset: namn och företag i svart */
body #review-name,body #review-company{color:#000}
/* Du äger allt: blocket "Själva sidan" i mörkare vinrött */
body:has(.hero) .blk-1{--f:#4a0709;--t:#6a1013;--s:#2a0204}
body:has(.hero) .blk-1 p{color:#f2cfc7}
/* Kundcaset (startsidan och Tjänster): det röda bandet (bilder/kund-bakgrund-*.webp, vit bakgrund) går från kant till kant som bordet gjorde,
   och laptopen står på det. Skriptet för #kundcase sätter --kx (stagens avstånd till vänsterkanten), --kw (fönstrets bredd)
   och --ky (höjden där laptopens tangentbord är) */
body #kundcase .stage.desk{isolation:isolate}
body #kundcase .stage.desk::before{content:"";position:absolute;z-index:0;pointer-events:none;left:calc(-1 * var(--kx,0px));width:var(--kw,100vw);aspect-ratio:1830/520;top:calc(var(--ky,75%) - var(--kw,100vw) * .16);background:url(bilder/kund-bakgrund-1600.webp) center/100% 100% no-repeat}
body #kundcase .desk-table{display:none}
/* Knappen "Läs mer om kundcaset" ligger ovanpå bandets vita bild, annars döljs den */
body #kundcase .stage-more{position:relative;z-index:3}
@media (max-width:900px){body #kundcase .stage.desk::before{background-image:url(bilder/kund-bakgrund-900.webp);aspect-ratio:1830/1000;top:calc(var(--ky,75%) - var(--kw,100vw) * .3)}}
/* Längst upp: videon bilder/hem-video-*.mp4 (röda vågor). Medan den laddar syns första bilden ur den */
body:has(.hero) .hero{background:#2a0204 url(bilder/hem-video-v3-poster.webp) center/cover no-repeat}
@media (max-width:900px){body:has(.hero) .hero{background-image:url(bilder/hem-video-v3-poster-1100.webp)}}
body:has(.hero) .hero-bg{display:block;filter:none}
body:has(.hero) .hero::before{background:radial-gradient(ellipse at center,rgba(42,2,4,.5) 0%,rgba(42,2,4,.32) 60%,rgba(42,2,4,.12) 100%)}
@media (max-width:900px){body:has(.hero) .hero::before{background:radial-gradient(ellipse at center,rgba(42,2,4,.55) 0%,rgba(42,2,4,.35) 70%,rgba(42,2,4,.2) 100%)}}
/* Mobil: meny-ikonen i en rund, genomskinlig ruta, vit över bilden högst upp. När topbaren har passerat bilden
   (klassen forbi-hero, sätts av skriptet för .hero) blir ikonen röd och rutan ljus, som rutan runt loggan */
@media (max-width:900px){
  body:has(.hero) .nav .nav-tools{background:none;border:0;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none;padding:0}
  body:has(.hero) .nav .nav-tools .menu-btn{border:0;border-radius:999px;box-shadow:none;background:rgba(255,255,255,.14);-webkit-backdrop-filter:blur(16px) saturate(1.7);backdrop-filter:blur(16px) saturate(1.7);transition:background-color .3s ease,border-color .3s ease}
  body:has(.hero) .nav .nav-tools .menu-btn span{background:#fff;box-shadow:0 6px 0 #fff,0 -6px 0 #fff;transition:background-color .3s ease,box-shadow .3s ease}
  html.forbi-hero body:has(.hero) .nav .nav-tools .menu-btn{background:rgba(255,255,255,.72);box-shadow:0 12px 32px -20px rgba(42,15,16,.4)}
  html.forbi-hero body:has(.hero) .nav .nav-tools .menu-btn span{background:var(--accent);box-shadow:0 6px 0 var(--accent),0 -6px 0 var(--accent)}
}
/* Det rullande bandet och delen under det (fram till Webbdesign, UX-design och webbutveckling):
   helt vit bakgrund, inte genomskinlig. Svart text i bandet */
body:has(.hero) main > .marquee,body:has(.hero) main > .intro{background:#fff}
body:has(.hero) main > .marquee{color:#000;text-shadow:none;-webkit-mask-image:none;mask-image:none}
/* Dator, scrollat: topbaren är en enda yta. Menyn och sök har ingen egen kant, skugga eller bakgrund */
@media (min-width:901px){html.nav-liten body:has(.hero) .nav .nav-links,html.nav-liten body:has(.hero) .nav .sok-btn{background-color:transparent;border-color:transparent;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none}}
/* Vill du se hur din sajt kan se ut?: vit ruta i stället för videon */
body:has(.hero) .see-stage{background:#fff;color:var(--ink);border:1px solid var(--line);box-shadow:0 30px 60px -40px rgba(59,3,6,.35)}
/* Nästa steg: det mörkröda bandet (bilder/nasta-steg-bakgrund-*.webp) ligger BAKOM den vita rutan, över hela bredden
   och lite ovanför och under den. Rutan själv är vit som förut */
body:has(.hero) #priser{isolation:isolate;overflow-x:clip}
body:has(.hero) #priser .see-stage{z-index:auto;isolation:auto;overflow:visible}
body:has(.hero) #priser .see-stage::after{content:"";position:absolute;z-index:-1;left:50%;width:100vw;transform:translateX(-50%);top:calc(-1*clamp(56px,6vw,88px));bottom:calc(-1*clamp(56px,6vw,88px));background:#fff url(bilder/nasta-steg-bakgrund-1600.webp) center 45%/cover no-repeat;pointer-events:none}
@media (max-width:900px){body:has(.hero) #priser .see-stage::after{background-image:url(bilder/nasta-steg-bakgrund-900.webp)}}
body:has(.hero) .see-stage::before,body:has(.hero) .see-cta-video{display:none}
body:has(.hero) .see-cta .eyebrow{color:var(--accent-2)}
body:has(.hero) .see-cta .eyebrow::before{background:var(--accent-2)}
body:has(.hero) .see-cta h3{color:var(--ink)}
body:has(.hero) .see-cta-txt p{color:var(--ink-soft)}
body:has(.hero) .see-cta-btn{background:var(--accent);color:#fff;box-shadow:0 18px 36px -18px rgba(138,22,22,.6)}
body:has(.hero) .see-cta-btn:hover{background:var(--accent-deep);color:#fff}
body:has(.hero) .see-cta-alt{color:var(--accent-2)}
body:has(.hero) .see-cta-alt:hover{color:var(--accent-deep)}
/* En färdig hemsida: vit som de andra korten, med röd kant så att den ändå märks som slutsteget */
body:has(.hero) .wd-sum{background:#fff;color:var(--ink);border:2px solid var(--accent);box-shadow:0 26px 44px -30px rgba(138,22,22,.45)}
body:has(.hero) .wd-sum h3{color:var(--ink)}
body:has(.hero) .wd-sum p{color:var(--ink-soft)}
body:has(.hero) .wd-sum .wd-ico{background:var(--accent-soft);color:var(--accent)}
body:has(.hero) .wd-sum .wd-n{color:var(--accent-2)}
body:has(.hero) .wd-ill-klar{border-color:var(--line)}
/* Det Google ser: vit kod och tydligare rader, även de som inte är markerade */
body:has(.hero) .seo-code{color:#2a0204;background:#fff7f4;border:1px solid #f2dcd3;box-shadow:0 22px 40px -30px rgba(59,3,6,.35)}
body:has(.hero) .seo-code .kl{opacity:.92}
body:has(.hero) .seo-demo.seo-hov .kl:not(.seo-par){opacity:.6}
body:has(.hero) .seo-demo[data-aspekt="rubriker"] .kl[data-a~="rubriker"],body:has(.hero) .seo-demo[data-aspekt="mobil"] .kl[data-a~="mobil"],body:has(.hero) .seo-demo[data-aspekt="struktur"] .kl[data-a~="struktur"],body:has(.hero) .seo-demo[data-aspekt="bilder"] .kl[data-a~="bilder"],body:has(.hero) .seo-demo.seo-hov .kl.seo-par{opacity:1}
body:has(.hero) .seo-code .fart-bar{background:rgba(138,22,22,.12)}body:has(.hero) .seo-code .fart-bar i{background:linear-gradient(90deg,#8a1616,#b12623)}body:has(.hero) .seo-code .seo-prog{background:rgba(138,22,22,.45)}
body:has(.hero) .kl .t{color:#5c0b0e}body:has(.hero) .kl .n{color:#3b0306}body:has(.hero) .kl .v{color:#7a1215}body:has(.hero) .kl .c{color:#6b4542}
body:has(.hero) .seo-demo[data-aspekt="rubriker"] .kl[data-a~="rubriker"],body:has(.hero) .seo-demo[data-aspekt="mobil"] .kl[data-a~="mobil"],body:has(.hero) .seo-demo[data-aspekt="struktur"] .kl[data-a~="struktur"],body:has(.hero) .seo-demo[data-aspekt="bilder"] .kl[data-a~="bilder"],body:has(.hero) .seo-demo.seo-hov .kl.seo-par{background:rgba(138,22,22,.09);box-shadow:inset 3px 0 0 #8a1616}"""


# Gäller alla sidor: loggan i svart som på startsidan när man scrollat (inte den blå), och i burgundyrött i sidfoten
ALLA = """body:not(:has(.hero)) .brand .brand-abi,body:not(:has(.hero)) .brand .brand-s{filter:brightness(0)}
/* Sidfotens logga röd på alla sidor: väljaren är starkare än undersidornas svarta logga (body:not(:has(.hero)) .brand ...) */
body .foot .brand.brand-foot .brand-abi,body .foot .brand.brand-foot .brand-s{filter:brightness(0) invert(10%) sepia(64%) saturate(5200%) hue-rotate(350deg) brightness(82%) contrast(104%)}
body .brand-foot .brand-sub{color:#7a0f14}
/* Mobilmenyn: tjänsterna under "Tjänster" får en animation när man håller musen över (eller tabbar till) dem:
   en ljusrosa bakgrund tonar in, numret och texten glider lite åt höger (utan att bli större) och en pil dyker upp till vänster om dem. På pekskärm syns samma sak när man trycker. */
/* Undermenyn under Branscher (Alla branscher och Kundcase): en smal ruta rakt under länken, inte listens hela bredd som Tjänster */
@media (min-width:901px){
  body .nav .nav-links .has-sub.sub-smal{position:relative}
  body .nav .has-sub.sub-smal .sub{left:50%;right:auto;width:300px;grid-template-columns:minmax(0,1fr);transform:translate(-50%,6px)}
  body .nav .nav-links .has-sub>a[aria-current]::after{display:block;right:14px}
  body .nav .nav-links .sub-list a:is(:hover,:focus-visible) small{opacity:1}
  body .nav .has-sub.sub-smal:hover .sub,body .nav .has-sub.sub-smal:focus-within .sub{transform:translate(-50%,0)}
}
@media (max-width:900px){
  body .nav-links .sub-list a{isolation:isolate;transition:color .2s ease}
  body .nav .nav-links .sub-list a::before{content:"";display:block;width:auto;height:auto;position:absolute;inset:3px -10px;z-index:-1;border-radius:12px;background:#fdeee9;opacity:0;transform:scaleX(.94);transform-origin:left center;transition:opacity .25s ease,transform .3s cubic-bezier(.2,.7,.2,1)}
  body .nav-links .sub-list a::after{content:"→";position:absolute;left:4px;right:auto;top:50%;color:#8a1616;font-weight:500;font-size:.72em;line-height:1;opacity:0;transform:translate(-8px,-50%);transition:opacity .25s ease,transform .3s cubic-bezier(.2,.7,.2,1)}
  body .nav-links .sub-list a .nr{display:inline-block;transition:transform .3s cubic-bezier(.2,.7,.2,1),color .2s ease}
  body .nav-links .sub-list a .nr + span{transition:transform .3s cubic-bezier(.2,.7,.2,1)}
  body .nav-links .sub-list a:is(:hover,:focus-visible,:active){color:#8a1616}
  body .nav .nav-links .sub-list a:is(:hover,:focus-visible,:active)::before{opacity:1;transform:scaleX(1)}
  body .nav-links .sub-list a:is(:hover,:focus-visible,:active)::after{opacity:1;transform:translate(0,-50%)}
  body .nav-links .sub-list a:is(:hover,:focus-visible,:active) .nr{transform:translateX(24px);color:#8a1616}
  body .nav-links .sub-list a:is(:hover,:focus-visible,:active) .nr + span{transform:translateX(24px)}
}
@media (max-width:900px) and (prefers-reduced-motion:reduce){
  body .nav-links .sub-list a::before,body .nav-links .sub-list a::after,body .nav-links .sub-list a .nr,body .nav-links .sub-list a .nr + span{transition:opacity .2s ease;transform:none!important}
  body .nav-links .sub-list a::after{transform:translate(0,-50%)!important}
}
/* Mobil på alla andra sidor (startsidans topp är section.hero; Villkor och Integritetspolicy har en div.hero och räknas hit): samma som på startsidan, bara en rund genomskinlig cirkel runt meny-ikonen (ingen ljus ram runt den).
   Över en mörk bild högst upp (klassen over-bild) blir cirkeln nästan genomskinlig och ikonen vit, annars ljus cirkel och röd ikon. */
@media (max-width:900px){
  body:not(:has(section.hero)) .nav .nav-tools{background:none;border:0;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none;padding:0}
  body:not(:has(section.hero)) .nav .nav-tools .menu-btn{border:0;border-radius:999px;background:rgba(255,255,255,.72);box-shadow:0 12px 32px -20px rgba(42,15,16,.4);-webkit-backdrop-filter:blur(16px) saturate(1.7);backdrop-filter:blur(16px) saturate(1.7);transition:background-color .3s ease}
  body:not(:has(section.hero)) .nav .nav-tools .menu-btn span{background:var(--accent);box-shadow:0 6px 0 var(--accent),0 -6px 0 var(--accent);transition:background-color .3s ease,box-shadow .3s ease}
  html.over-bild body:not(:has(section.hero)) .nav .nav-tools .menu-btn{background:rgba(255,255,255,.14);box-shadow:none}
  html.over-bild body:not(:has(section.hero)) .nav .nav-tools .menu-btn span{background:#fff;box-shadow:0 6px 0 #fff,0 -6px 0 #fff}
}"""


def byt(text):
    ny = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: KARTA.get(m[0].lower(), m[0]), text)
    ny = re.sub(r"rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,", lambda m: "rgba(%s," % RGBA.get("%s,%s,%s" % m.groups(), "%s,%s,%s" % m.groups()), ny)
    return ny


HEM = ":where(body)"  # :where ger ingen extra vikt, så reglerna väger lika mycket som originalen


def prefix(sel):
    sel = sel.strip()
    if sel.startswith((":root", "html")):
        return None  # variabler och html sköts ovan
    if sel.startswith("body:has(.hero)"):
        return sel
    if sel.startswith(".nav-liten"):
        # Klassen sitter på <html>, alltså ovanför <body>
        return ":where(html.nav-liten body)" + sel[len(".nav-liten"):]
    if sel.startswith("body"):
        return HEM + sel[4:]
    return HEM + " " + sel


def regler(css):
    """Går igenom CSS:en och ger (media, selektor, deklarationer). Klarar en nivå @media/@supports."""
    i, ut = 0, []
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    def block(text, media):
        pos = 0
        while True:
            m = re.search(r"([^{}]+)\{", text[pos:])
            if not m:
                return
            head = m[1].strip(); start = pos + m.end(); djup = 1; j = start
            while djup and j < len(text):
                djup += {"{": 1, "}": -1}.get(text[j], 0); j += 1
            body = text[start:j - 1]
            if head.startswith("@keyframes") or head.startswith("@font-face"):
                pass
            elif head.startswith("@"):
                block(body, head)
            else:
                ut.append((media, head, body))
            pos = j
    block(css, None)
    return ut


def gor(fil, med_bakgrund):
    src = open(fil, encoding="utf-8").read()
    src = re.sub(r'\n<style id="hem-farger">.*?</style>', "", src, flags=re.S)
    css = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S))
    ut = []
    for media, sel, body in regler(css):
        dekl = [d.strip() for d in body.split(";") if d.strip() and ":" in d]
        nya = [byt(d) for d in dekl if byt(d) != d and not d.strip().startswith("--")]
        # Variabler som sätts på enskilda element (t.ex. --f på klossarna) följer också med
        nya += [byt(d) for d in dekl if d.strip().startswith("--") and byt(d) != d]
        if not nya:
            continue
        sels = [p for p in (prefix(s) for s in sel.split(",")) if p]
        if not sels:
            continue
        rad = "%s{%s}" % (",".join(sels), ";".join(nya))
        ut.append("@media %s{%s}" % (media[len("@media "):], rad) if media and media.startswith("@media") else rad)
    block = '\n<style id="hem-farger">\n/* Skapas av scripts/hem-farger.py – ändra där, inte här. Sajtens röda färger (från startsidans bilder) */\n' + VARIABLER + "\n" + "\n".join(ut) + "\n" + ALLA + ("\n" + BAKGRUND if med_bakgrund else "") + "\n</style>"
    src = src.replace("\n</head>", block + "\n</head>", 1)
    open(fil, "w", encoding="utf-8").write(src)
    return len(ut)


def main():
    print(f"hem-farger: {gor(FIL, True)} regler")
    for f in ANDRA:
        print(f"  {f}: {gor(f, False)} regler")


if __name__ == "__main__":
    main()
