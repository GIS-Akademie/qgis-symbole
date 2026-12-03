"""Liste der Sammlungen und gemeinsame Helfer fuer mkrepo.py und vorschau.py.

Jede Sammlung ist ein Modul sym_<schluessel>.py mit
  KEY      Schluessel, wird Teil der Dateinamen (gisak_<KEY>_<name>.svg)
  NAME     Anzeigename
  DESC     Beschreibung fuer metadata.ini
  TAGS     Schlagworte fuer metadata.ini
  SYMBOLS  Liste von (name, titel, fuellfarbe, strichfarbe, [grundformen])
und wahlweise (siehe qstil.py)
  LINIEN   Liste von (titel, [ebenen]) fuer Liniensymbole
  FLAECHEN Liste von (titel, [ebenen]) fuer Flaechensymbole
"""
import importlib, os, re, subprocess, sys, tempfile
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

MODULES = ["sym_planzv", "sym_raumordnung", "sym_realnutzung", "sym_topografie", "sym_strom", "sym_leitungen", "sym_eeg", "sym_waermeplanung", "sym_wasser", "sym_boden",
           "sym_laerm", "sym_stadtklima", "sym_naturschutz", "sym_landschaftsplanung", "sym_gruenflaechen", "sym_forst", "sym_landwirtschaft",
           "sym_verkehr", "sym_verkehrszeichen", "sym_radverkehr", "sym_tourismus", "sym_denkmal", "sym_brandschutz", "sym_vermessung", "sym_nordpfeile",
           "sym_layout", "sym_allgemein"]
PRE = "gisak"


def load(only=None):
    """Sammlungen laden und pruefen. only = Schluessel einer einzelnen Sammlung."""
    import qstil
    mods = []
    for m in MODULES:
        if only and m != f"sym_{only}":
            continue
        mod = importlib.import_module(m)
        seen = set()
        for sym in mod.SYMBOLS:
            name = sym[0]
            if not re.fullmatch(r"[a-z0-9_]+", name):
                sys.exit(f"{m}: ungueltiger Symbolname '{name}' (nur a-z, 0-9, _)")
            if name in seen:
                sys.exit(f"{m}: Symbolname '{name}' doppelt vergeben")
            seen.add(name)
        titel = set()
        for typ, t, ebenen in qstil.eintraege(mod):
            if t in titel or re.search(r"[&<>\"]", t):
                sys.exit(f"{m}: Titel '{t}' doppelt vergeben oder mit unzulaessigem Zeichen")
            titel.add(t)
            try:
                qstil.pruefe(typ, t, ebenen)
            except ValueError as err:
                sys.exit(f"{m}: {err}")
        mods.append(mod)
    if not mods:
        sys.exit(f"Sammlung '{only}' nicht gefunden. Vorhanden: " + ", ".join(m[4:] for m in MODULES))
    return mods


RAND_TOLERANZ = 0.35  # Einheiten im 100er-Raster, faengt die Kantenglaettung ab


def rand_pruefen(mod, zoom=4):
    """Rand-Regel: Der Inhalt jedes Zeichens mit Schutzzone (lib.Zeichen, vom Modul in RAND eingetragen) muss in
    der Zone liegen. Zeichnet alle Inhalte in ein Bild und misst. Liefert [(name, ueberstand, faktor)]: faktor ist
    der Wert, mit dem der Inhalt zusaetzlich zu skalieren waere."""
    import math
    import numpy as np
    from lib import Ctx, zone_poly, zone_mitte
    rand = getattr(mod, "RAND", None)
    if not rand or not isinstance(rand, dict):
        return []
    namen = list(rand)
    cols = 20
    rows = (len(namen) + cols - 1) // cols
    ctx = Ctx("#000000", "#000000")
    teile = []
    for i, nm in enumerate(namen):
        teile.append(f'<g transform="translate({(i % cols) * 100},{(i // cols) * 100})">'
                     + "".join(e(ctx) for e in rand[nm][1]) + "</g>")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols * 100}" height="{rows * 100}" '
           f'viewBox="0 0 {cols * 100} {rows * 100}">' + "".join(teile) + "</svg>")
    alpha = np.asarray(raster(svg, cols * 100 * zoom, rows * 100 * zoom))[:, :, 3]
    out = []
    for i, nm in enumerate(namen):
        zone = rand[nm][0]
        c, r = i % cols, i // cols
        ys, xs = np.nonzero(alpha[r * 100 * zoom:(r + 1) * 100 * zoom, c * 100 * zoom:(c + 1) * 100 * zoom] > 110)
        if not len(xs):
            continue
        mx, my = zone_mitte(zone)
        px, py = (xs + 0.5) / zoom - mx, (ys + 0.5) / zoom - my
        if zone[0] == "kreis":
            d = np.hypot(px, py)
            ueber, g = float(d.max()) - zone[3], float(d.max()) / zone[3]
        else:
            pts = zone_poly(zone)
            ueber, g = -1e9, 0.0
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                nx, ny = y1 - y0, x0 - x1
                ln = math.hypot(nx, ny)
                nx, ny = nx / ln, ny / ln
                h = nx * (x0 - mx) + ny * (y0 - my)
                if h < 0:
                    nx, ny, h = -nx, -ny, -h
                a = px * nx + py * ny
                ueber, g = max(ueber, float(a.max()) - h), max(g, float(a.max()) / h)
        if ueber > RAND_TOLERANZ:
            out.append((nm, round(ueber, 1), math.floor(100 / g - 1) / 100))
    return out


def rand_bericht(mod):
    """Text der Verstoesse gegen die Rand-Regel oder None."""
    v = rand_pruefen(mod)
    if not v:
        return None
    return (f"{mod.KEY}: {len(v)} Zeichen verletzen die Rand-Regel (Inhalt ragt aus der Schutzzone). "
            "Inhalt verkleinern oder in EINPASSEN eintragen:" + chr(10)
            + chr(10).join(f'    "{nm}": {f},   # Ueberstand {u}' for nm, u, f in v))


def raster(svgtext, size, height=None):
    """SVG mit rsvg-convert in ein RGBA-Bild umwandeln (param()-Angaben werden auf die Vorgabe reduziert)."""
    data = re.sub(r"param\([^)]*\)\s*", "", svgtext)
    t = tempfile.NamedTemporaryFile(suffix=".svg", delete=False)
    t.write(data.encode())
    t.close()
    out = t.name + ".png"
    try:
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(height or size), t.name, "-o", out], check=True,
                       timeout=120)
    except FileNotFoundError:
        os.unlink(t.name)
        sys.exit("rsvg-convert nicht gefunden. Das Programm (Paket librsvg) muss im PATH liegen.")
    im = Image.open(out).convert("RGBA")
    im.load()
    os.unlink(t.name)
    os.unlink(out)
    return im
