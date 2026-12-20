"""Bebilderter Symbolkatalog: eine Webseite mit Suche (docs/index.html) und daraus ein PDF.

Aufruf im Repository:
  python tools/mkkatalog.py           schreibt docs/index.html
  python tools/mkkatalog.py --pdf     druckt die Seite zusaetzlich nach docs/GIS-Akademie_Symbolkatalog.pdf
Jedes Punkt-, Linien- und Flaechensymbol steht mit Bild, Titel und Dateiname bzw. Name in QGIS in der Seite; die
Zeichnungen sind eingebettet, die Seite braucht keine weiteren Dateien. Das PDF druckt Microsoft Edge oder Chrome
ohne Oberflaeche (--headless --print-to-pdf); es enthaelt das Erstellungsdatum und aendert sich deshalb bei jedem Lauf.
"""
import html, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Ctx
from sammlungen import load
import qstil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIEL = os.path.join(ROOT, "docs")
PDF = "GIS-Akademie_Symbolkatalog.pdf"
REPO = "https://github.com/GIS-Akademie/qgis-symbole"
PLUGIN = "https://plugins.qgis.org/plugins/gisak_symbole/"


def version():
    with open(os.path.join(ROOT, "tools", "plugin", "gisak_symbole", "metadata.txt"), encoding="utf-8") as fh:
        return re.search(r"^version=(.+)$", fh.read(), re.M).group(1).strip()


def kurz(svg):
    """param()-Angaben auf die Vorgabefarbe kuerzen und Attribute weglassen, die nur den Vorgabewert tragen."""
    svg = re.sub(r"param\([^)]*\)\s*", "", svg)
    return re.sub(r' (?:fill|stroke)-opacity="1"', "", svg)


def e(text):
    return html.escape(text, quote=True)


def karte(art, bild, titel, kennung, suche):
    return (f'<figure class="k {art}" data-t="{e(suche.lower())}">{bild}'
            f'<figcaption><b>{e(titel)}</b><code>{e(kennung)}</code></figcaption></figure>')


def bauen():
    mods = load()
    teile, auswahl, uid = [], [], 0
    np = nl = nf = 0
    for mod in mods:
        cid = f"gisak_{mod.KEY}"
        karten = []
        for sn, titel, fill, outline, elems in mod.SYMBOLS:
            ctx = Ctx(fill, outline)
            bild = f'<svg viewBox="0 0 100 100" role="img" aria-label="{e(titel)}">' + kurz("".join(x(ctx) for x in elems)) + "</svg>"
            datei = f"{cid}_{sn}.svg"
            karten.append(karte("p", bild, titel, datei, f"{titel} {datei} {mod.NAME}"))
        np += len(mod.SYMBOLS)
        lookup = qstil.svg_lookup(mod)
        for typ, titel, ebenen in qstil.eintraege(mod):
            uid += 1
            linie = typ == "line"
            w, h = (qstil.LW, qstil.LH) if linie else (qstil.FW, qstil.FH)
            bild = (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(titel)}">'
                    + kurz(qstil.vorschau_svg(typ, ebenen, lookup, uid)) + "</svg>")
            name = qstil.qgis_name(mod, titel)
            karten.append(karte("l" if linie else "f", bild, titel, name, f"{titel} {mod.NAME} {'linie' if linie else 'fläche'}"))
            nl, nf = nl + linie, nf + (not linie)
        zahl = len(karten)
        auswahl.append(f'<option value="{mod.KEY}">{e(mod.NAME)} ({zahl})</option>')
        teile.append(f'<section data-k="{mod.KEY}"><h2>{e(mod.NAME)} <span><i data-n="{zahl}">{zahl}</i> Symbole · <code>{cid}</code></span></h2>'
                     f'<p class="b">{e(mod.DESC)}</p><div class="g">' + "".join(karten) + "</div></section>")
    return SEITE.format(version=version(), punkte=np, linien=nl, flaechen=nf, gesamt=np + nl + nf, sammlungen=len(mods),
                        auswahl="".join(auswahl), inhalt="\n".join(teile), repo=REPO, plugin=PLUGIN, pdf=PDF)


SEITE = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GIS-Akademie Symbole für QGIS – Symbolkatalog</title>
<meta name="description" content="Alle {gesamt} Kartensymbole der GIS-Akademie für QGIS mit Bild, Titel und Dateiname, zum Durchsuchen.">
<style>
:root {{ --gruen: #1b5e5a; --tinte: #1c2b2a; --grau: #5d6b6a; --linie: #d9e0df; --grund: #f4f6f5; --karte: #ffffff; }}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{ margin: 0; font: 15px/1.45 "Segoe UI", "Liberation Sans", Arial, sans-serif; color: var(--tinte); background: var(--grund); }}
header {{ padding: 28px 24px 14px; max-width: 1500px; margin: 0 auto; }}
h1 {{ margin: 0 0 4px; font-size: 30px; line-height: 1.15; color: var(--gruen); letter-spacing: -0.01em; text-wrap: balance; }}
header p {{ margin: 0; color: var(--grau); max-width: 78ch; }}
a {{ color: var(--gruen); }}
.leiste {{ position: sticky; top: 0; z-index: 5; background: var(--grund); border-bottom: 1px solid var(--linie); }}
.leiste div {{ max-width: 1500px; margin: 0 auto; padding: 10px 24px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
input[type=search], select {{ font: inherit; color: inherit; height: 40px; padding: 0 12px; border: 1px solid #b9c4c3; border-radius: 6px; background: #fff; }}
input[type=search] {{ flex: 1 1 260px; min-width: 0; }}
select {{ flex: 0 1 300px; min-width: 0; }}
input:focus-visible, select:focus-visible, button:focus-visible, a:focus-visible {{ outline: 3px solid #6fb3ad; outline-offset: 1px; }}
.art {{ display: flex; border: 1px solid #b9c4c3; border-radius: 6px; overflow: hidden; background: #fff; }}
.art button {{ font: inherit; color: inherit; height: 38px; padding: 0 12px; border: 0; border-left: 1px solid #b9c4c3; background: none; cursor: pointer; }}
.art button:first-child {{ border-left: 0; }}
.art button[aria-pressed=true] {{ background: var(--gruen); color: #fff; }}
#zahl {{ color: var(--grau); margin-left: auto; white-space: nowrap; font-variant-numeric: tabular-nums; }}
main {{ max-width: 1500px; margin: 0 auto; padding: 4px 24px 60px; }}
section {{ content-visibility: auto; contain-intrinsic-size: auto 900px; }}
h2 {{ margin: 30px 0 2px; font-size: 21px; color: var(--gruen); }}
h2 i {{ font-style: normal; }}
h2 span {{ font-size: 13px; font-weight: 400; color: var(--grau); margin-left: 8px; }}
.b {{ margin: 0 0 12px; color: var(--grau); max-width: 110ch; }}
.g {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }}
.k {{ margin: 0; padding: 10px 8px 8px; background: var(--karte); border: 1px solid var(--linie); border-radius: 6px; text-align: center; min-width: 0; }}
.k svg {{ display: block; margin: 0 auto 6px; }}
.k.p svg {{ width: 56px; height: 56px; }}
.k.l, .k.f {{ grid-column: span 2; }}
.k.p + .k.l, .k.p + .k.f {{ grid-column: 1 / span 2; }}
.k.l svg, .k.f svg {{ width: 100%; max-width: 250px; height: auto; }}
.k b {{ display: block; font-weight: 600; font-size: 13px; line-height: 1.3; overflow-wrap: anywhere; }}
.k code {{ display: block; margin-top: 3px; font: 11px/1.3 Consolas, "Liberation Mono", monospace; color: var(--grau); overflow-wrap: anywhere; cursor: copy; }}
.k code:hover {{ color: var(--gruen); }}
.k[hidden], section[hidden] {{ display: none; }}
#leer {{ padding: 40px 0; color: var(--grau); }}
footer {{ max-width: 1500px; margin: 0 auto; padding: 0 24px 40px; color: var(--grau); font-size: 13px; }}
#kopiert {{ position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); background: var(--tinte); color: #fff; padding: 8px 14px; border-radius: 6px; font-size: 13px; opacity: 0; pointer-events: none; transition: opacity .15s; }}
#kopiert.an {{ opacity: 1; }}
@media (max-width: 520px) {{ .g {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} #zahl {{ margin-left: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} #kopiert {{ transition: none; }} }}
@page {{ size: A4; margin: 14mm 12mm; }}
@media print {{
  body {{ background: #fff; font-size: 9pt; }}
  .leiste, #kopiert, .nurweb {{ display: none; }}
  header, main, footer {{ padding-left: 0; padding-right: 0; max-width: none; }}
  header {{ padding-top: 0; }}
  section {{ content-visibility: visible; }}
  h2 {{ break-after: avoid; margin-top: 16pt; font-size: 14pt; }}
  .b {{ break-after: avoid; }}
  .g {{ grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 4pt; }}
  .k {{ break-inside: avoid; padding: 5pt 3pt 4pt; border-color: #cfd6d5; }}
  .k.p svg {{ width: 13mm; height: 13mm; }}
  .k b {{ font-size: 7.5pt; }}
  .k code {{ font-size: 6pt; }}
}}
</style>
</head>
<body>
<header>
<h1>GIS-Akademie Symbole für QGIS</h1>
<p>Symbolkatalog zur Version {version}: {punkte} Punktsymbole, {linien} Linien- und {flaechen} Flächensymbole in {sammlungen} Sammlungen.
Unter jedem Punktsymbol steht der Dateiname der SVG, unter Linien und Flächen der Name in der Symbolauswahl von QGIS.
<span class="nurweb">Ein Klick auf diese Angabe kopiert sie. Den Katalog gibt es auch als <a href="{pdf}">PDF</a>.</span></p>
</header>
<div class="leiste"><div>
<input type="search" id="q" placeholder="Hydrant, Windenergie, vz_274 …" aria-label="Symbole durchsuchen" autocomplete="off">
<select id="s" aria-label="Sammlung"><option value="">Alle Sammlungen</option>{auswahl}</select>
<span class="art" role="group" aria-label="Symbolart">
<button type="button" data-a="" aria-pressed="true">Alle</button><button type="button" data-a="p" aria-pressed="false">Punkte</button><button type="button" data-a="l" aria-pressed="false">Linien</button><button type="button" data-a="f" aria-pressed="false">Flächen</button>
</span>
<span id="zahl" aria-live="polite">{gesamt} Symbole</span>
</div></div>
<main>
{inhalt}
<p id="leer" hidden>Kein Symbol passt zu dieser Suche. Versuchen Sie ein kürzeres Wort oder eine andere Sammlung.</p>
</main>
<footer>
<p>Die Symbole hat die GIS-Akademie gezeichnet; sie stehen unter CC BY 4.0. In Karten und Plänen dürfen sie ohne Namensnennung
verwendet werden; sie gilt nur bei Weitergabe der Symbole selbst. Die Zeichen sind eigene Entwürfe in Anlehnung an
Regelwerke und keine amtlichen Signaturen. Quellen und Grenzen stehen in der README.
<span class="nurweb"><a href="{plugin}">Plugin bei plugins.qgis.org</a> · <a href="{repo}">Repository bei GitHub</a></span></p>
</footer>
<div id="kopiert" role="status"></div>
<script>
(function () {{
  var q = document.getElementById("q"), s = document.getElementById("s"), zahl = document.getElementById("zahl");
  var leer = document.getElementById("leer"), meldung = document.getElementById("kopiert"), art = "";
  var abschnitte = [].slice.call(document.querySelectorAll("main section"));
  var daten = abschnitte.map(function (a) {{
    return [].map.call(a.querySelectorAll(".k"), function (k) {{ return [k, k.dataset.t, k.classList[1]]; }});
  }});
  var zaehler = abschnitte.map(function (a) {{ return a.querySelector("h2 i"); }});
  function filtern() {{
    var worte = q.value.toLowerCase().split(/\\s+/).filter(Boolean), summe = 0;
    abschnitte.forEach(function (a, i) {{
      var n = 0, passt = !s.value || a.dataset.k === s.value;
      daten[i].forEach(function (d) {{
        var an = passt && (!art || d[2] === art) && worte.every(function (w) {{ return d[1].indexOf(w) >= 0; }});
        d[0].hidden = !an;
        if (an) n++;
      }});
      a.hidden = !n;
      zaehler[i].textContent = n === daten[i].length ? n : n + " von " + daten[i].length;
      summe += n;
    }});
    zahl.textContent = summe + (summe === 1 ? " Symbol" : " Symbole");
    leer.hidden = summe > 0;
    var p = new URLSearchParams();
    if (q.value) p.set("q", q.value);
    if (s.value) p.set("s", s.value);
    if (art) p.set("a", art);
    history.replaceState(null, "", p.toString() ? "?" + p : location.pathname);
  }}
  var warten;
  q.addEventListener("input", function () {{ clearTimeout(warten); warten = setTimeout(filtern, 120); }});
  s.addEventListener("change", filtern);
  [].forEach.call(document.querySelectorAll(".art button"), function (b) {{
    b.addEventListener("click", function () {{
      art = b.dataset.a;
      [].forEach.call(document.querySelectorAll(".art button"), function (x) {{ x.setAttribute("aria-pressed", x === b); }});
      filtern();
    }});
  }});
  document.querySelector("main").addEventListener("click", function (ev) {{
    var c = ev.target.closest("code");
    if (!c || !navigator.clipboard) return;
    navigator.clipboard.writeText(c.textContent).then(function () {{
      meldung.textContent = "Kopiert: " + c.textContent;
      meldung.classList.add("an");
      setTimeout(function () {{ meldung.classList.remove("an"); }}, 1400);
    }});
  }});
  var p = new URLSearchParams(location.search);
  if (p.get("q")) q.value = p.get("q");
  if (p.get("s")) s.value = p.get("s");
  if (p.get("a")) {{ var b = document.querySelector('.art button[data-a="' + p.get("a").replace(/[^plf]/g, "") + '"]'); if (b) b.click(); }}
  if (q.value || s.value) filtern();
}})();
</script>
</body>
</html>
"""


def browser():
    for pfad in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Google\Chrome\Application\chrome.exe", "/usr/bin/chromium", "/usr/bin/google-chrome"):
        if os.path.isfile(pfad):
            return pfad
    sys.exit("Weder Microsoft Edge noch Chrome gefunden: Das PDF laesst sich nicht drucken.")


if __name__ == "__main__":
    os.makedirs(ZIEL, exist_ok=True)
    seite = os.path.join(ZIEL, "index.html")
    text = bauen()
    with open(seite, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"{seite}: {len(text.encode()) / 1e6:.1f} MB")
    if "--pdf" in sys.argv:
        ziel = os.path.join(ZIEL, PDF)
        subprocess.run([browser(), "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={ziel}",
                        "file:///" + seite.replace("\\", "/")], check=True, timeout=600)
        print(f"{ziel}: {os.path.getsize(ziel) / 1e6:.1f} MB")
