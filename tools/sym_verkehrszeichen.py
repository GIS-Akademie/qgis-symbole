"""Sammlung Verkehrszeichen: Gefahrzeichen, Vorschriftzeichen, Richtzeichen, Verkehrseinrichtungen und
Zusatzzeichen nach der Strassenverkehrs-Ordnung (StVO, Anlagen 1 bis 4) mit den Nummern des
Verkehrszeichenkatalogs (VzKat 2017), dazu Hinweisschilder fuer Leitungen und Fahrbahnmarkierungen.
Orientierung: Nummern und Bezeichnungen nach der Bildtafel der Verkehrszeichen seit 2017 (Wikipedia, dort
aus StVO und VzKat), Aussehen nach den dortigen Abbildungen. Die Zeichen sind mit dem Generator vereinfacht
nachgezeichnet und fuer Karten gedacht (Verkehrszeichenkataster, verkehrsrechtliche Anordnung,
Verkehrszeichenplan), nicht als Vorlage fuer die Herstellung von Schildern. Schrift: Liberation Sans statt
der Verkehrsschrift DIN 1451.
Stil: echte Form und echte Farben des Zeichens, kein zusaetzlicher Rahmen.
Rand-Regel: Der Inhalt eines Zeichens (Sinnbild, Pfeil, Schrift) haelt Abstand zum Rand seines Feldes. Die Rahmen
(gz, vb, gb, bq, bh, bl, feld, taf, zz ...) tragen dafuer eine Schutzzone (lib.Zeichen); mkrepo.py bricht ab, wenn
Inhalt hinausragt, vorschau.py nennt den noetigen Faktor fuer EINPASSEN. Nur Frei(...) darf bis an den Rand
(Schraegstriche der Ende-Zeichen, Trennlinien, rote Schraegbalken). Fuellfarbe = Hauptfarbe des
Zeichens (rot, blau, gelb, weiss; bei Ende-Zeichen grau), Strichfarbe = Schwarz der Sinnbilder; weitere
Farben stehen fest im Zeichen. Praefixe: vz_ = Zeichen mit Nummer (Punkt als p, Bindestrich als _:
Zeichen 274.1-20 = vz_274p1_20), zz_ = Zusatzzeichen, hs_ = Hinweisschild, leer_ = Schild ohne Inhalt als
Hintergrund fuer Beschriftungen.
Linien und Flaechen: Fahrbahnmarkierungen weiss auf asphaltgrauem Band (gelb = voruebergehend),
Absperrungen rot-weiss, Strecken mit Verkehrszeichen als Linie mit dem Zeichen als Markierung.
"""
import math
import lib
from lib import *
from qstil import linie, band, marken, voll, schraffur, muster, mk, sv

KEY = "verkehrszeichen"
NAME = "Verkehrszeichen"
DESC = ("Verkehrszeichen nach StVO mit den Nummern des Verkehrszeichenkatalogs: Gefahrzeichen, Vorschriftzeichen, "
        "Richtzeichen, Verkehrseinrichtungen und Zusatzzeichen, dazu Hinweisschilder für Leitungen und "
        "Fahrbahnmarkierungen; für Verkehrszeichenkataster, verkehrsrechtliche Anordnungen und Verkehrszeichenpläne")
TAGS = ("verkehrszeichen, stvo, schilder, strassenschild, verkehrszeichenkataster, beschilderung, zusatzzeichen, "
        "fahrbahnmarkierung, verkehrsrechtliche anordnung, baustelle")
GROESSE = 8

ROT, BLAU, GELB, GRUEN = "#C1121C", "#00538A", "#F7B500", "#008754"
SW, GRAU, ORANGE, BRAUN, ASPHALT = "#000000", "#8F8F8F", "#EC7C00", "#7B5A3C", "#5F6368"
RT, BL, GE, GN = (ROT, SW), (BLAU, SW), (GELB, SW), (GRUEN, SW)
GR, WS, BR = (GRAU, SW), ("#FFFFFF", SW), (BRAUN, SW)

S = []
RAND = {}      # Name -> (Schutzzone, Inhalt); wertet sammlungen.rand_pruefen aus
FERTIG = {}    # Name -> fertige Elemente, fuer Zeichen, die ein anderes Zeichen enthalten (ref)

# Rand-Regel: Faktor, mit dem der Inhalt eines Zeichens um die Mitte seiner Schutzzone verkleinert wird.
# Die Werte liefert die Pruefung (python tools/vorschau.py verkehrszeichen <bild.png>); ohne Eintrag gilt 1.
EINPASSEN = {
    "vz_101_10": 0.82, "vz_101_11": 0.92, "vz_101_12": 0.85, "vz_101_13": 0.95, "vz_101_15": 0.68, "vz_101_51": 0.93,
    "vz_101_53": 0.84, "vz_101_55": 0.95, "vz_102": 0.81, "vz_108_10": 0.69, "vz_110_12": 0.69, "vz_114": 0.93,
    "vz_117_10": 0.7, "vz_117_20": 0.7, "vz_120": 0.96, "vz_121_10": 0.86, "vz_121_20": 0.86, "vz_123": 0.88,
    "vz_125": 0.89, "vz_131": 0.93, "vz_133_10": 0.93, "vz_136_10": 0.9, "vz_138_10": 0.96, "vz_142_10": 0.67,
    "vz_151": 0.88, "vz_214": 0.94, "vz_214_10": 0.94, "vz_215": 0.96, "vz_242p1": 0.96, "vz_242p2": 0.96,
    "vz_244p1": 0.96, "vz_244p2": 0.96, "vz_244p3": 0.96, "vz_244p4": 0.96, "vz_257_57": 0.96, "vz_264": 0.94,
    "vz_265": 0.94, "vz_266": 0.94, "vz_269": 0.8, "vz_270p1": 0.98, "vz_270p2": 0.98, "vz_273": 0.91,
    "vz_274p1": 0.98, "vz_274p1_20": 0.98, "vz_274p2": 0.98, "vz_274p2_20": 0.98, "vz_277": 0.95, "vz_277p1": 0.86,
    "vz_290p1": 0.98, "vz_290p2": 0.98, "vz_314p1": 0.96, "vz_314p2": 0.96, "vz_317": 0.97, "vz_354": 0.95,
    "vz_357_50": 0.97, "vz_365_52": 0.93, "vz_365_57": 0.92, "vz_365_62": 0.91, "vz_365_65": 0.85, "zz_1010_53": 0.93,
    "zz_1010_54": 0.92, "zz_1010_56": 0.85, "zz_1010_62": 0.87,
}


def name_von(nr, pre="vz"):
    return pre + "_" + nr.replace(".", "p").replace("-", "_")


def roh(name, titel, col, elems):
    if isinstance(elems, Zeichen) and elems.zone:
        zone = elems.zone
        elems, inhalt = einpassen(elems, EINPASSEN.get(name, 1.0))
        if inhalt:
            RAND[name] = (zone, inhalt)
    FERTIG[name] = list(elems)
    S.append((name, titel, col[0], col[1], list(elems)))


def add(nr, titel, col, elems, pre="vz"):
    kopf = "Zusatzzeichen" if pre == "zz" else "Zeichen"
    roh(name_von(nr, pre), f"{kopf} {nr} {titel}", col, elems)


def ref(nr, pre="vz"):
    """Fertige Elemente eines schon angelegten Zeichens (mit eingepasstem Inhalt)."""
    return FERTIG[name_von(nr, pre)]


def grau(elems):
    """Schwarze Teile in der Fuellfarbe zeichnen (Ende-Zeichen: alles grau)."""
    return [lambda c, e=e: e(Ctx(c.fill, c.fill)) for e in elems]


def sp(elems):
    """Spiegeln an der senkrechten Achse x = 50."""
    return [lambda c: '<g transform="translate(100,0) scale(-1,1)">' + "".join(e(c) for e in elems) + "</g>"]


def ctr(elems, dx=0, dy=0):
    return [G(elems, dx, dy)]


# ---- Rahmen mit Schutzzone (Rand-Regel): der Inhalt haelt Abstand zum Rand des Feldes ----
def gz(*sh):  # Gefahrzeichen: Dreieck, Spitze oben
    return Zeichen([PG([(50, 10), (92, 84), (8, 84)], "F", "F", 9), PG([(50, 23), (81, 77.5), (19, 77.5)], "W", "W", 2)], sh,
                   ("poly", [(50, 28.5), (76, 74.5), (24, 74.5)]))


def vb(*sh):  # Verbot: roter Ring
    return Zeichen([C(50, 50, 46, "F", "N", 0), C(50, 50, 35, "W", "N", 0)], sh, ("kreis", 50, 50, 31))


def gb(*sh):  # Gebot: blaue Scheibe
    return Zeichen([C(50, 50, 46.5, "W", "F", 1.4), C(50, 50, 43, "F", "N", 0)], sh, ("kreis", 50, 50, 36))


def bq(*sh):  # blaues Quadrat
    return Zeichen([R(3.5, 3.5, 93, 93, "W", "F", 1.4, 7), R(7, 7, 86, 86, "F", "N", 0, 4.5)], sh, ("rect", 14, 14, 86, 86))


def bh(*sh):  # blaues Hochrechteck
    return Zeichen([R(16.5, 3.5, 67, 93, "W", "F", 1.4, 6), R(20, 7, 60, 86, "F", "N", 0, 4)], sh, ("rect", 25.5, 12.5, 74.5, 87.5))


def bl(*sh):  # blaues Querrechteck
    return Zeichen([R(3.5, 18.5, 93, 63, "W", "F", 1.4, 6), R(7, 22, 86, 56, "F", "N", 0, 4)], sh, ("rect", 13, 27.5, 87, 72.5))


def feld(*sh):  # blaues Hochrechteck mit weissem Feld
    return Zeichen(bh().rahmen + [R(26, 24, 48, 52, "W", "N", 0, 2)], sh, ("rect", 30, 28, 70, 72))


def en(*sh):  # Ende-Zeichen: weisse Scheibe, Sinnbild grau, fuenf schwarze Schraegstriche
    return Zeichen([C(50, 50, 45, "W", "S", 2.4)], sh, ("kreis", 50, 50, 37), striche())


def taf(x, y, w, h, *sh, f="W", sw=2.4, rx=5, m=6):  # Tafel mit schwarzem Rand
    return Zeichen([R(x, y, w, h, f, "S", sw, rx)], sh, ("rect", x + m, y + m, x + w - m, y + h - m))


def zz(*sh, hoch=False):  # Zusatzzeichen
    return taf(4, 15, 92, 70, *sh) if hoch else taf(4, 25, 92, 50, *sh)


def zone(zeichen, txt="ZONE", h=11.5):
    return taf(9, 3, 82, 94, *fit(zeichen, 50, 37, 0.62), T(txt, 50, 80, h, "S", maxw=64))


def striche(cx=50, cy=50, r=41, k=5, d=3.4, sw=1.8, a=45):
    """k Schraegstriche von links unten nach rechts oben, auf einen Kreis begrenzt."""
    ux, uy = math.cos(math.radians(a)), -math.sin(math.radians(a))
    out = []
    for i in range(k):
        o = (i - (k - 1) / 2) * d
        h = math.sqrt(r * r - o * o)
        mx, my = cx - uy * o, cy + ux * o
        out.append(L(mx - ux * h, my - uy * h, mx + ux * h, my + uy * h, sw, "S", "butt"))
    return out


def striche_r(x0=11.5, y0=5.5, x1=88.5, y1=94.5, k=5, d=3.4, sw=1.8):
    """k Schraegstriche parallel zur Diagonale von links unten nach rechts oben, auf das Rechteck begrenzt."""
    dx, dy = x1 - x0, y0 - y1
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = []
    for i in range(k):
        o = (i - (k - 1) / 2) * d
        mx, my = cx - uy * o, cy + ux * o
        ts = []
        for t0, t1 in (((x0 - mx) / ux, (x1 - mx) / ux), ((y0 - my) / uy, (y1 - my) / uy)):
            ts.append((min(t0, t1), max(t0, t1)))
        a, b = max(t[0] for t in ts), min(t[1] for t in ts)
        out.append(L(mx + ux * a, my + uy * a, mx + ux * b, my + uy * b, sw, "S", "butt"))
    return out


def clip(pts, x0, y0, x1, y1):
    """Polygon auf ein achsparalleles Rechteck beschneiden (Sutherland-Hodgman)."""
    def schnitt(pts, innen, sx):
        out = []
        for i, q in enumerate(pts):
            p = pts[i - 1]
            if innen(q):
                if not innen(p):
                    out.append(sx(p, q))
                out.append(q)
            elif innen(p):
                out.append(sx(p, q))
        return out

    def sxv(x):
        return lambda p, q: (x, p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))

    def sxh(y):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]), y)

    for innen, sx in ((lambda p: p[0] >= x0, sxv(x0)), (lambda p: p[0] <= x1, sxv(x1)),
                      (lambda p: p[1] >= y0, sxh(y0)), (lambda p: p[1] <= y1, sxh(y1))):
        pts = schnitt(pts, innen, sx)
        if not pts:
            break
    return pts


def balken(farbe=ROT, sw=7, r=40, a=45):  # ein Schraegbalken, reicht bewusst bis an den Rand
    ux, uy = math.cos(math.radians(a)), -math.sin(math.radians(a))
    return Frei([L(50 - ux * r, 50 - uy * r, 50 + ux * r, 50 + uy * r, sw, farbe, "butt")])


def pf(x1, y1, x2, y2, sw=8, head=20, f="W"):
    """Gerader Pfeil mit breiter Spitze."""
    a = math.atan2(y2 - y1, x2 - x1)
    ca, sa = math.cos(a), math.sin(a)
    bx, by = x2 - head * 0.85 * ca, y2 - head * 0.85 * sa
    w = head * 0.62
    return [L(x1, y1, bx + ca, by + sa, sw, f, "butt"),
            PG([(x2, y2), (bx - sa * w, by + ca * w), (bx + sa * w, by - ca * w)], f)]


def tbreite(text):
    """Breite eines Textes bei Versalhoehe 1."""
    return sum(lib._HMTX[lib._CMAP[ord(ch)]][0] for ch in text) / lib._CAP


def tx(lines, h=None, cy=50, mw=78, role="S"):
    """Mehrzeiliger Text, alle Zeilen in derselben Schrifthoehe."""
    k = len(lines)
    h = h or {1: 14, 2: 11.5, 3: 9}.get(k, 7.5)
    h = min(h, mw / max(tbreite(t) for t in lines))
    return [T(t, 50, cy + (i - (k - 1) / 2) * h * 1.6, h, role, maxw=mw) for i, t in enumerate(lines)]


# ---- Sinnbilder im 100er-Raster um (50, 50); fg = Zeichenfarbe, bg = Aussparungen ----
def pkw(fg="S", bg="W"):  # Kraftwagen von vorn
    return ctr([P("M20,60 L27,41 Q29,34 37,34 H63 Q71,34 73,41 L80,60 Q86,62 86,68 V80 H14 V68 Q14,62 20,60 Z", fg, "N", 0),
                PG([(34, 40), (66, 40), (71, 57), (29, 57)], bg), C(25, 69, 4.5, bg, "N", 0), C(75, 69, 4.5, bg, "N", 0),
                R(17, 80, 13, 9, fg, "N", 0, 2), R(70, 80, 13, 9, fg, "N", 0, 2)], 0, -11.5)


def pkws(fg="S", bg="W"):  # Personenkraftwagen von der Seite, Fahrtrichtung links
    return ctr([P("M10,66 V56 Q10,51 16,50 L26,47 L37,31 H63 L75,47 L82,49 Q88,50 88,56 V66 Z", fg, "N", 0),
                PG([(41, 36), (51, 36), (51, 47), (33, 47)], bg), PG([(55, 36), (61, 36), (69, 47), (55, 47)], bg),
                C(29, 67, 9.5, fg, bg, 3.5), C(70, 67, 9.5, fg, bg, 3.5)], 0, -4)


def lkw(fg="S", bg="W"):  # Lastkraftwagen von der Seite
    return ctr([R(36, 26, 54, 42, fg, "N", 0, 2), P("M10,70 V52 L18,38 H31 V70 Z", fg, "N", 0),
                PG([(19.5, 42), (27, 42), (27, 52), (14, 52)], bg), R(10, 64, 80, 6, fg, "N", 0),
                C(23, 72, 9, fg, bg, 3.5), C(72, 72, 9, fg, bg, 3.5)], 0, -3.5)


def lkwv(fg="S", bg="W"):  # Lastkraftwagen von vorn
    return ctr([R(24, 18, 52, 56, fg, "N", 0, 5), R(30, 38, 40, 15, bg, "N", 0, 2), C(33, 64, 4, bg, "N", 0),
                C(67, 64, 4, bg, "N", 0), R(27, 74, 12, 10, fg, "N", 0, 2), R(61, 74, 12, 10, fg, "N", 0, 2)], 0, -1)


def bus(fg="S", bg="W"):
    return ctr([R(8, 30, 84, 40, fg, "N", 0, 7)] + [R(x, 37, 12, 13, bg, "N", 0, 1.5) for x in (14, 30, 46, 62)]
               + [R(78, 37, 8, 13, bg, "N", 0, 1.5), C(26, 71, 8.5, fg, bg, 3.5), C(72, 71, 8.5, fg, bg, 3.5)], 0, -5)


def krad(fg="S"):  # Kraftrad mit Fahrer
    return ctr([C(22, 68, 12, "N", fg, 6), C(78, 68, 12, "N", fg, 6), P("M22,68 L38,52 H62 L78,68", "N", fg, 6),
                PG([(34, 44), (66, 44), (60, 58), (40, 58)], fg), L(64, 38, 78, 68, 5, fg), L(58, 36, 70, 36, 5, fg),
                C(48, 16, 7.5, fg, "N", 0), PL([(44, 42), (50, 28), (62, 36)], 9, fg)], 0, 3)


def mofa(fg="S"):
    return ctr([C(24, 66, 13, "N", fg, 5.5), C(76, 66, 13, "N", fg, 5.5), PL([(24, 66), (44, 48), (64, 48), (76, 66)], 5.5, fg),
                L(64, 48, 60, 32, 5, fg), L(52, 32, 66, 32, 5, fg), L(34, 44, 50, 44, 8, fg), C(50, 62, 7, fg, "N", 0)], 0, -5)


def rad(fg="S"):
    return bike(fg, 5.5)


def lastenrad(fg="S"):
    return ctr([C(18, 66, 12, "N", fg, 5), C(84, 66, 12, "N", fg, 5), PL([(18, 66), (30, 42), (44, 66), (18, 66)], 4.5, fg),
                L(22, 40, 36, 40, 6, fg), R(46, 42, 26, 24, fg, "N", 0, 2), L(44, 66, 84, 66, 4.5, fg),
                PL([(72, 44), (78, 30), (70, 28)], 4.5, fg), L(76, 36, 84, 66, 4.5, fg)], 0, -3)


def pers(fg="S"):
    return person(fg, 8)


def reiter(fg="S"):
    return [E(54, 60, 22, 10, fg, "N", 0), PG([(34, 58), (27, 34), (36, 31), (48, 54)], fg),
            PG([(28, 35), (13, 43), (17, 49), (33, 42)], fg), L(38, 64, 33, 88, 5.5, fg), L(46, 66, 46, 88, 5.5, fg),
            L(64, 66, 64, 88, 5.5, fg), L(72, 62, 77, 88, 5.5, fg), P("M75,56 Q86,60 84,76", "N", fg, 4.5),
            C(52, 17, 7, fg, "N", 0), L(52, 27, 53, 48, 9, fg), PL([(53, 48), (47, 68)], 6, fg), L(52, 33, 39, 41, 5, fg)]


def kuh(fg="S"):
    return ctr([R(30, 40, 54, 26, fg, "N", 0, 8), PG([(34, 42), (16, 44), (10, 58), (20, 63), (36, 56)], fg),
                L(22, 44, 18, 33, 4, fg), L(28, 43, 30, 33, 4, fg)] + [R(x, 60, 7, 26, fg, "N", 0, 1) for x in (34, 45, 64, 75)]
               + [P("M84,46 Q92,50 89,68", "N", fg, 4), C(59, 68, 5, fg, "N", 0)], 0, -10)


def hirsch(fg="S"):
    return ctr([PG([(34, 46), (70, 40), (80, 52), (42, 62)], fg), PG([(36, 50), (24, 28), (33, 25), (47, 48)], fg),
                PG([(25, 29), (11, 34), (14, 40), (30, 37)], fg), PL([(27, 27), (24, 11)], 3.5, fg), PL([(25, 19), (17, 12)], 3.5, fg),
                PL([(25.5, 20), (33, 11)], 3.5, fg), PL([(42, 58), (29, 66), (18, 61)], 5, fg), PL([(47, 60), (38, 74), (27, 76)], 5, fg),
                PL([(75, 50), (87, 62), (91, 77)], 5, fg), PL([(71, 54), (80, 68), (79, 84)], 5, fg)], 0, 3)


def traktor(fg="S"):
    return ctr([C(68, 62, 17, "N", fg, 8), C(68, 62, 4, fg, "N", 0), C(24, 70, 9, "N", fg, 6), R(16, 44, 36, 16, fg, "N", 0, 2),
                PL([(52, 46), (52, 22), (80, 22), (80, 42)], 5, fg), L(28, 44, 28, 28, 4.5, fg)], 0, -2)


def tram(fg="S", bg="W"):
    return [R(27, 30, 46, 44, fg, "N", 0, 8), R(33, 37, 34, 16, bg, "N", 0, 3), C(37, 63, 4, bg, "N", 0), C(63, 63, 4, bg, "N", 0),
            L(50, 30, 50, 18, 4.5, fg), L(32, 17, 68, 17, 4.5, fg), L(36, 75, 30, 88, 5, fg), L(64, 75, 70, 88, 5, fg)]


def wohnmobil(fg="S", bg="W"):
    return ctr([P("M10,68 V56 L20,54 L26,42 H34 V30 Q34,26 38,26 H86 Q90,26 90,30 V68 Z", fg, "N", 0),
                PG([(27, 46), (34, 46), (34, 54), (23, 54)], bg), R(48, 36, 16, 12, bg, "N", 0, 2), R(70, 36, 12, 12, bg, "N", 0, 2),
                C(28, 69, 9, fg, bg, 3.5), C(72, 69, 9, fg, bg, 3.5)], 0, -2)


def escooter(fg="S"):
    return ctr([C(20, 74, 8, "N", fg, 5), C(80, 74, 8, "N", fg, 5), L(28, 74, 70, 74, 6, fg), PL([(72, 70), (62, 24)], 5, fg),
                L(53, 25, 70, 22, 5.5, fg)], 0, -2)


def pkw_anh(fg="S", bg="W"):
    return fit(pkws(fg, bg), 32, 50, 0.62) + [R(64, 40, 30, 17, fg, "N", 0, 2), L(56, 55, 64, 55, 3, fg), C(79, 60, 5.5, fg, bg, 2.5)]


def lkw_anh(fg="S", bg="W"):
    return fit(lkw(fg, bg), 30, 50, 0.6) + [R(62, 33.5, 34, 25, fg, "N", 0, 2), L(56, 58, 62, 58, 3, fg), C(70, 61, 5.4, fg, bg, 2.2),
                                           C(88, 61, 5.4, fg, bg, 2.2)]


def kinder(fg="S"):
    return fit(pers(fg), 34, 56, 0.66) + fit(pers(fg), 64, 50, 0.84)


def gehweg(fg="W"):  # Erwachsener mit Kind
    return fit(pers(fg), 40, 48, 0.84) + fit(pers(fg), 68, 62, 0.52)


def zug(fg="S", bg="W"):
    return ctr([P("M10,68 V48 Q10,36 24,34 H90 V68 Z", fg, "N", 0)] + [R(x, 42, 11, 11, bg, "N", 0, 1.5) for x in (22, 39, 56, 73)]
               + [C(x, 72, 6, fg, "N", 0) for x in (24, 40, 62, 78)] + [PL([(50, 34), (58, 25), (50, 16)], 3.5, fg), L(40, 16, 62, 16, 3.5, fg),
                  L(6, 82, 94, 82, 3.5, fg)], 0, 1)


def flocke(fg="S"):
    out = []
    for a in range(0, 360, 60):
        out.append(L(50, 50, *pt(50, 50, 36, a), 6, fg))
        q = pt(50, 50, 22, a)
        out += [L(*q, *pt(q[0], q[1], 11, a - 50), 5, fg), L(*q, *pt(q[0], q[1], 11, a + 50), 5, fg)]
    return out


def steine(fg="S"):
    return [PG([(12, 14), (38, 14), (52, 46), (40, 58), (48, 86), (12, 86)], fg), PG(regpoly(64, 44, 7, 5), fg),
            PG(regpoly(76, 62, 6, 4, 20), fg), PG(regpoly(62, 70, 5, 5, 40), fg), PG(regpoly(84, 82, 7, 5, 10), fg),
            PG(regpoly(66, 86, 5, 4, 0), fg)]


def splitt(fg="S", bg="W"):
    return fit(pkws(fg, bg), 40, 46, 0.7) + [C(78, 58, 3.5, fg, "N", 0), C(86, 46, 3, fg, "N", 0), C(90, 62, 3, fg, "N", 0),
                                            C(82, 72, 3.5, fg, "N", 0), L(8, 74, 70, 74, 4, fg)]


def ufer(fg="S", bg="W"):
    return ([PG([(6, 44), (44, 44), (44, 88), (6, 88)], fg)] + fit(pkws(fg, bg), 62, 40, 0.56, 35)
            + [wave(46, 72, 48, 4.5, 2, 5, fg), wave(46, 84, 48, 4.5, 2, 5, fg)])


def klappbruecke(fg="S"):
    return [R(6, 56, 24, 9, fg, "N", 0), R(70, 56, 24, 9, fg, "N", 0), L(30, 58, 58, 28, 8, fg, "butt"),
            wave(8, 80, 84, 4.5, 3, 5, fg)]


def arbeiter(fg="S"):
    return [C(38, 20, 8, fg, "N", 0), PL([(40, 31), (50, 54)], 10, fg), PL([(50, 54), (38, 70), (34, 88)], 7, fg),
            PL([(50, 54), (60, 70), (60, 88)], 7, fg), PL([(43, 35), (58, 44), (66, 54)], 6, fg), L(54, 32, 76, 76, 4, fg),
            PG([(71, 71), (80, 68), (84, 82), (75, 85)], fg), P("M62,90 Q79,60 96,90 Z", fg, "N", 0)]


def stau(fg="S", bg="W"):
    return fit(pkw(fg, bg), 50, 28, 0.44) + fit(pkw(fg, bg), 27, 66, 0.52) + fit(pkw(fg, bg), 73, 66, 0.52)


def ampel():
    return [R(35, 12, 30, 76, "S", "N", 0, 7), C(50, 28, 8.5, ROT, "N", 0), C(50, 50, 8.5, GELB, "N", 0), C(50, 72, 8.5, GRUEN, "N", 0)]


def windsack(fg="S"):
    out = [L(20, 18, 20, 88, 5, fg)]
    for i in range(5):
        x0, x1 = 20 + i * 13, 33 + i * 13
        y0, y1 = 20 + i * 1.6, 21.6 + i * 1.6
        out.append(PG([(x0, y0), (x1, y1), (x1, 56 - i * 1.6 - 1.6), (x0, 56 - i * 1.6)], ROT if i % 2 == 0 else "W", fg, 2.5))
    return out


def frosch(fg="S"):
    return [E(52, 60, 22, 13, fg, "N", 0), C(30, 50, 10, fg, "N", 0), C(30, 40, 5, fg, "N", 0),
            PL([(62, 62), (78, 48), (84, 74), (66, 80)], 6, fg), PL([(36, 66), (32, 80), (24, 80)], 5.5, fg)]


def hoerer(fg="S"):
    return [P("M24,34 Q24,22 36,22 H64 Q76,22 76,34 V42 H62 V36 H38 V42 H24 Z", fg, "N", 0),
            P("M38,46 H62 L74,72 Q76,80 68,80 H32 Q24,80 26,72 Z", fg, "N", 0), C(50, 63, 7, "W", "N", 0)]


def zapfsaeule(fg="S", bg="W"):
    return [R(24, 18, 36, 66, fg, "N", 0, 4), R(30, 25, 24, 18, bg, "N", 0, 2), R(18, 82, 48, 7, fg, "N", 0, 2),
            P("M60,48 H68 Q72,48 72,54 V70 Q72,76 77,76 Q82,76 82,70 V40 L74,30", "N", fg, 4.5)]


def bett(fg="S"):
    return [L(14, 30, 14, 76, 6, fg), L(86, 50, 86, 76, 6, fg), R(14, 52, 72, 12, fg, "N", 0, 2), C(27, 43, 7, fg, "N", 0),
            R(38, 40, 46, 12, fg, "N", 0, 5)]


def besteck(fg="S"):
    return [L(34, 16, 34, 84, 5.5, fg), L(26, 16, 26, 34, 3.5, fg), L(42, 16, 42, 34, 3.5, fg), P("M26,34 Q34,44 42,34", "N", fg, 3.5),
            L(66, 46, 66, 84, 5.5, fg), P("M66,16 Q56,26 60,48 H66 Z", fg, fg, 3)]


def tasse(fg="S"):
    return [R(22, 38, 40, 34, fg, "N", 0, 7), P("M62,44 H69 Q79,44 79,55 Q79,66 69,66 H62", "N", fg, 5), L(14, 82, 78, 82, 5, fg),
            P("M36,28 q4,-6 0,-12", "N", fg, 4), P("M50,28 q4,-6 0,-12", "N", fg, 4)]


def kirche(fg="S"):
    return [PG([(22, 86), (22, 52), (36, 40), (50, 52), (50, 86)], fg), R(54, 60, 28, 26, fg, "N", 0), PG([(52, 60), (68, 46), (84, 60)], fg),
            L(36, 14, 36, 38, 4.5, fg), L(28, 22, 44, 22, 4.5, fg)]


def zelt(fg="S"):
    return [PG([(50, 22), (88, 80), (12, 80)], fg), PG([(50, 46), (62, 80), (38, 80)], "W"), L(50, 22, 42, 12, 4, fg), L(50, 22, 58, 12, 4, fg)]


def schluessel(fg="S"):  # Schraubenschluessel
    return [L(30, 72, 66, 34, 10, fg), C(72, 28, 13, fg, "N", 0), PG([(72, 28), (80, 12), (92, 22)], "W"), C(26, 76, 9, fg, "N", 0),
            C(26, 76, 3.5, "W", "N", 0)]


def burg(fg="W"):
    return [P("M20,82 V34 H28 V42 H36 V34 H44 V50 H56 V34 H64 V42 H72 V34 H80 V82 H58 V66 Q50,56 42,66 V82 Z", fg, "N", 0)]


def rollstuhl(fg="S"):
    return [C(42, 18, 8, fg, "N", 0), PL([(42, 30), (44, 54), (62, 54), (70, 78)], 7.5, fg), L(44, 41, 60, 41, 6, fg),
            arc(44, 62, 22, 80, 352, 6.5, fg)]


def stecker(fg="S"):
    return [R(34, 36, 32, 24, fg, "N", 0, 5), L(42, 22, 42, 37, 6, fg), L(58, 22, 58, 37, 6, fg), P("M50,60 V68 Q50,80 62,80 H76", "N", fg, 5)]


def scheibe(fg="S", bg="W"):  # Parkscheibe
    return [R(22, 16, 56, 68, fg, "N", 0, 6), R(29, 23, 42, 14, bg, "N", 0, 2), P("M30,74 A20,20 0 0 1 70,74 Z", bg, "N", 0),
            L(50, 74, 58, 60, 3.5, fg)]


def tankwagen():  # Tankfahrzeug von hinten ueber Wasser (Zeichen 269, 354)
    return [R(28, 22, 44, 30, ORANGE, "S", 3, 12), R(26, 52, 48, 8, "S", "N", 0, 1), R(28, 60, 10, 8, "S", "N", 0, 1),
            R(62, 60, 10, 8, "S", "N", 0, 1), wave(20, 78, 60, 4, 3, 4.5, BLAU), wave(20, 88, 60, 4, 3, 4.5, BLAU)]


def gefahrgut():  # Lastkraftwagen von hinten mit orangefarbenem Aufbau (Zeichen 261)
    return [R(28, 20, 44, 40, ORANGE, "S", 3.5, 3), R(26, 60, 48, 8, "S", "N", 0, 1), R(28, 68, 10, 9, "S", "N", 0, 1),
            R(62, 68, 10, 9, "S", "N", 0, 1)]


# =====================================================================================================
# Gefahrzeichen (Anlage 1)
# =====================================================================================================
def gp(pic, k=0.42, cy=61, cx=50, a=0):
    return gz(*fit(pic, cx, cy, k, a))


add("101", "Gefahrstelle", RT, gz(PG([(45.5, 36), (54.5, 36), (52.5, 62), (47.5, 62)], "S"), C(50, 70, 4.6, "S", "N", 0)))
add("101-10", "Flugbetrieb", RT, gz(*plane(50, 59, 0.55, "S", -50)))
add("101-11", "Fußgängerüberweg", RT, gz(*fit(pers(), 50, 55, 0.34), *[L(x, 70, x - 3, 75, 3.4, "S", "butt") for x in (36, 43.5, 51, 58.5, 66)]))
add("101-12", "Viehtrieb", RT, gp(kuh(), 0.44, 62))
add("101-13", "Reiter", RT, gp(reiter(), 0.42, 58))
add("101-14", "Amphibienwanderung", RT, gp(frosch(), 0.44, 60))
add("101-15", "Steinschlag", RT, gp(steine(), 0.42, 60, 49))
add("101-51", "Schnee- oder Eisglätte", RT, gp(flocke(), 0.4, 60))
add("101-52", "Splitt, Schotter", RT, gp(splitt(), 0.42, 60))
add("101-53", "Ufer", RT, gp(ufer(), 0.43, 59))
add("101-55", "Bewegliche Brücke", RT, gp(klappbruecke(), 0.44, 60))
add("102", "Kreuzung oder Einmündung mit Vorfahrt von rechts", RT, gz(*xcross(50, 60, 11, 7.5, "S")))
KURVE = [P("M58,73 V65 Q58,53 47,52", "N", "S", 6, "butt"), PG([(48, 44), (38, 52), (48, 60)], "S")]
add("103-10", "Kurve links", RT, gz(*KURVE))
add("103-20", "Kurve rechts", RT, gz(*sp(KURVE)))
DKURVE = [P("M58,73 V68 Q58,61 51,58 Q46,55 46,50 V48", "N", "S", 5.5, "butt"), PG([(40, 49), (46, 39), (52, 49)], "S")]
add("105-10", "Doppelkurve, zunächst links", RT, gz(*DKURVE))
add("105-20", "Doppelkurve, zunächst rechts", RT, gz(*sp(DKURVE)))
add("108-10", "Gefälle 10 %", RT, gz(PG([(27, 56), (73, 73), (27, 73)], "S"), T("10%", 57, 51, 8, "S")))
add("110-12", "Steigung 12 %", RT, gz(PG([(73, 56), (73, 73), (27, 73)], "S"), T("12%", 43, 51, 8, "S")))
add("112", "Unebene Fahrbahn", RT, gz(P("M27,72 H33 Q40,56 47,72 H53 Q60,56 67,72 H73 V74 H27 Z", "S", "S", 1)))
add("114", "Schleuder- oder Rutschgefahr", RT, gz(*fit(pkw(), 50, 50, 0.32, -10), P("M41,61 q6,3.5 0,7 q-6,3 0,6", "N", "S", 3),
                                                P("M57,60 q6,3.5 0,7 q-6,3 0,6", "N", "S", 3)))
add("117-10", "Seitenwind von rechts", RT, gp(windsack(), 0.44, 58, 52))
add("117-20", "Seitenwind von links", RT, gz(*sp(fit(windsack(), 52, 58, 0.44))))
add("120", "Verengte Fahrbahn", RT, gz(PL([(38, 74), (38, 64), (44, 54), (44, 42)], 4.5, "S", cap="butt"),
                                     PL([(62, 74), (62, 64), (56, 54), (56, 42)], 4.5, "S", cap="butt")))
ENG = [L(42, 74, 42, 42, 4.5, "S", "butt"), PL([(62, 74), (62, 64), (55, 54), (55, 42)], 4.5, "S", cap="butt")]
add("121-10", "Einseitig verengte Fahrbahn, Verengung rechts", RT, gz(*ENG))
add("121-20", "Einseitig verengte Fahrbahn, Verengung links", RT, gz(*sp(ENG)))
add("123", "Arbeitsstelle", RT, gp(arbeiter(), 0.4, 60, 48))
add("124", "Stau", RT, gp(stau(), 0.46, 59))
add("125", "Gegenverkehr", RT, gz(*pf(42, 44, 42, 73, 5.5, 13, "S"), *pf(58, 73, 58, 44, 5.5, 13, "S")))
add("131", "Lichtzeichenanlage", RT, gp(ampel(), 0.46, 58))
add("133-10", "Fußgänger", RT, gp(pers(), 0.4, 58))
add("136-10", "Kinder", RT, gp(kinder(), 0.46, 59))
add("138-10", "Radverkehr", RT, gp(rad(), 0.44, 62))
add("142-10", "Wildwechsel", RT, gp(hirsch(), 0.46, 59))
add("151", "Bahnübergang", RT, gp(zug(), 0.42, 62))


def bake(k, pfeil=1):
    """Bake mit k roten Schraegstreifen; pfeil = 1: Aufstellung rechts (Streifen fallen zur Fahrbahn nach links)."""
    out = [R(36, 5, 28, 90, "W", "F", 1.6, 2)]
    ys = {3: (22, 50, 78), 2: (34, 66), 1: (50,)}[k]
    for y in ys:
        out.append(PG([(36.8, y + 3), (63.2, y - 15), (63.2, y - 3), (36.8, y + 15)], "F"))
    return out if pfeil == 1 else sp(out)


add("156-10", "Bahnübergang mit dreistreifiger Bake, Aufstellung rechts", RT, fit(ref("151"), 50, 24, 0.5) + [G(bake(3), 23, 46, 0.54)])
add("157-10", "Dreistreifige Bake (240 m), Aufstellung rechts", RT, bake(3))
add("157-20", "Dreistreifige Bake (240 m), Aufstellung links", RT, bake(3, 0))
add("159-10", "Zweistreifige Bake (160 m), Aufstellung rechts", RT, bake(2))
add("159-20", "Zweistreifige Bake (160 m), Aufstellung links", RT, bake(2, 0))
add("162-10", "Einstreifige Bake (80 m), Aufstellung rechts", RT, bake(1))
add("162-20", "Einstreifige Bake (80 m), Aufstellung links", RT, bake(1, 0))


# =====================================================================================================
# Vorschriftzeichen (Anlage 2)
# =====================================================================================================
def andreas(a):
    out = []
    for w in (a, -a):
        out.append(PG(rot([(-46, -7), (46, -7), (46, 7), (-46, 7)], w, 50, 50), "F", "F", 1.5))
    for w in (a, -a):
        out.append(PG(rot([(-23, -6.2), (23, -6.2), (23, 6.2), (-23, 6.2)], w, 50, 50), "W"))
    return out


add("201-50", "Andreaskreuz, stehend", RT, andreas(62))
add("201-52", "Andreaskreuz, liegend", RT, andreas(28))
add("205", "Vorfahrt gewähren", RT, [PG([(8, 16), (92, 16), (50, 90)], "F", "F", 9), PG([(19, 22.5), (81, 22.5), (50, 77)], "W", "W", 2)])
add("206", "Halt. Vorfahrt gewähren", RT, Zeichen([PG(regpoly(50, 50, 49, 8, 22.5), "F"), PG(regpoly(50, 50, 43.5, 8, 22.5), "N", "W", 2.2)],
                                                  [T("STOP", 50, 50, 19, "W", maxw=64)], ("kreis", 50, 50, 36)))
add("208", "Vorrang des Gegenverkehrs", RT, vb(*pf(39, 28, 39, 72, 7, 17, "S"), *pf(61, 72, 61, 28, 7, 17, "F")))
ABB = [P("M36,80 V58 Q36,46 48,46 H62", "N", "W", 9, "butt"), PG([(60, 30), (82, 46), (60, 62)], "W")]
add("209", "Vorgeschriebene Fahrtrichtung rechts", BL, gb(*ABB))
add("209-10", "Vorgeschriebene Fahrtrichtung links", BL, gb(*sp(ABB)))
add("209-30", "Vorgeschriebene Fahrtrichtung geradeaus", BL, gb(*pf(50, 82, 50, 16, 9, 24)))
add("211", "Vorgeschriebene Fahrtrichtung hier rechts", BL, gb(*pf(18, 50, 84, 50, 9, 24)))
add("211-10", "Vorgeschriebene Fahrtrichtung hier links", BL, gb(*pf(82, 50, 16, 50, 9, 24)))
GABEL = pf(38, 84, 38, 14, 8, 21) + [P("M38,74 Q38,58 52,58 H64", "N", "W", 8, "butt"), PG([(62, 45), (81, 58), (62, 71)], "W")]
add("214", "Vorgeschriebene Fahrtrichtung geradeaus oder rechts", BL, gb(*GABEL))
add("214-10", "Vorgeschriebene Fahrtrichtung geradeaus oder links", BL, gb(*sp(GABEL)))
add("214-30", "Vorgeschriebene Fahrtrichtung rechts oder links", BL,
    gb(P("M50,84 V64 Q50,48 38,48 H32", "N", "W", 8, "butt"), P("M50,84 V64 Q50,48 62,48 H68", "N", "W", 8, "butt"),
       PG([(34, 35), (15, 48), (34, 61)], "W"), PG([(66, 35), (85, 48), (66, 61)], "W")))


def kreisel():
    out = []
    for a0 in (0, 120, 240):
        out.append(arc(50, 50, 24, a0 + 24, a0 + 96, 8.5, "W", "butt"))
        out.append(PG([pt(50, 50, 24, a0 - 6), pt(50, 50, 11, a0 + 28), pt(50, 50, 37, a0 + 28)], "W"))
    return out


add("215", "Kreisverkehr", BL, gb(*kreisel()))


def einbahn(rechts=True):
    pfeil = [PG([(11, 42), (66, 42), (66, 37), (91, 50), (66, 63), (66, 58), (11, 58)], "W")]
    return ([R(2.5, 31, 95, 38, "W", "F", 1.4, 4), R(5.5, 34, 89, 32, "F", "N", 0, 2.5)] + (pfeil if rechts else sp(pfeil))
            + [T("Einbahnstraße", 41 if rechts else 59, 50, 6.2, "S", maxw=48)])


add("220-10", "Einbahnstraße, linksweisend", BL, einbahn(False))
add("220-20", "Einbahnstraße, rechtsweisend", BL, einbahn(True))
add("222", "Vorgeschriebene Vorbeifahrt rechts vorbei", BL, gb(*pf(28, 28, 74, 74, 9, 24)))
add("222-10", "Vorgeschriebene Vorbeifahrt links vorbei", BL, gb(*pf(72, 28, 26, 74, 9, 24)))


def streifen(art):
    """Seitenstreifen: zwei Fahrstreifen und der Seitenstreifen rechts; art 1 = befahren, 2 = nicht mehr, 3 = raeumen."""
    out = pf(27, 68, 27, 32, 4.5, 12) + pf(47, 68, 47, 32, 4.5, 12) + [L(37, 32, 37, 68, 1.6, "W", "butt", "6,5"), L(58, 30, 58, 70, 2.2, "W", "butt")]
    if art == 3:
        return out + [P("M70,68 V56 L62,46", "N", "W", 4.5, "butt"), PG([(55, 44), (60, 33), (69, 41)], "W")]
    out += pf(70, 68, 70, 32, 4.5, 12)
    return out + ([L(61, 62, 79, 38, 3.4, ROT, "butt")] if art == 2 else [])


add("223.1-50", "Seitenstreifen befahren", BL, bl(*streifen(1)))
add("223.2-50", "Seitenstreifen nicht mehr befahren", BL, bl(*streifen(2)))
add("223.3-50", "Seitenstreifen räumen", BL, bl(*streifen(3)))
add("224", "Haltestelle", GE, Zeichen([C(50, 50, 42.5, "F", GRUEN, 7)], [T("H", 50, 50, 38, GRUEN)], ("kreis", 50, 50, 31)))
HVZ = ("kreis", 50, 50, 31)
HV = Zeichen([C(50, 50, 40, "F", ROT, 12), L(21.5, 21.5, 78.5, 78.5, 10, ROT, "butt")], (), HVZ)
HVA = Zeichen(HV.rahmen + [L(78.5, 21.5, 21.5, 78.5, 10, ROT, "butt")], (), HVZ)
# Pfeile im unteren Feld: Anfang weist zur Fahrbahn (bei Aufstellung rechts nach links), Ende von ihr weg
HP = {"-10": pf(64, 69, 36, 69, 4.5, 11), "-20": pf(36, 69, 64, 69, 4.5, 11),
      "-30": pf(50, 69, 34, 69, 4.5, 10) + pf(50, 69, 66, 69, 4.5, 10)}
HPT = {"": "", "-10": ", Anfang (Aufstellung rechts)", "-20": ", Ende (Aufstellung rechts)", "-30": ", Mitte"}
for v in ("", "-10", "-20", "-30"):
    z = HVA + HP[v] if v else HVA
    add("229" + v, "Taxenstand" + HPT[v], BL, bh(*fit(einpassen(z, 0.92 if v else 1)[0], 50, 36, 0.46), T("TAXI", 50, 74, 11.5, "W", maxw=44)))
for v in ("", "-10", "-20", "-30"):
    z = HV + HP[v] if v else HV
    add("230" + v, "Ladebereich" + HPT[v], BL, bh(*fit(einpassen(z, 0.92 if v else 1)[0], 50, 34, 0.46), T("LADE-", 50, 66, 7.5, "W", maxw=44),
                                                T("BEREICH", 50, 79, 7.5, "W", maxw=44)))
add("237", "Radweg", BL, gb(*fit(rad("W"), 50, 50, 0.72)))
add("238", "Reitweg", BL, gb(*fit(reiter("W"), 50, 50, 0.7)))
add("239", "Gehweg", BL, gb(*fit(gehweg(), 50, 51, 0.74)))
add("240", "Gemeinsamer Geh- und Radweg", BL, gb(*fit(gehweg(), 50, 31, 0.36), *fit(rad("W"), 50, 68, 0.42)) + Frei([L(9, 50, 91, 50, 3, "W", "butt")]))
add("241-30", "Getrennter Rad- und Gehweg, Radweg links", BL,
    gb(*fit(rad("W"), 30, 50, 0.34), *fit(gehweg(), 69, 50, 0.4)) + Frei([L(50, 9, 50, 91, 3, "W", "butt")]))
add("241-31", "Getrennter Rad- und Gehweg, Radweg rechts", BL,
    gb(*fit(gehweg(), 31, 50, 0.4), *fit(rad("W"), 70, 50, 0.34)) + Frei([L(50, 9, 50, 91, 3, "W", "butt")]))
ZS = Frei(striche_r())
add("242.1", "Beginn einer Fußgängerzone", BL, zone(ref("239")))
add("242.2", "Ende einer Fußgängerzone", GR, zone(ref("239")) + ZS)
add("244.1", "Beginn einer Fahrradstraße", BL, zone(ref("237"), "Fahrradstraße", 8))
add("244.2", "Ende einer Fahrradstraße", GR, zone(ref("237"), "Fahrradstraße", 8) + ZS)
add("244.3", "Beginn einer Fahrradzone", BL, zone(ref("237")))
add("244.4", "Ende einer Fahrradzone", GR, zone(ref("237")) + ZS)
add("245", "Bussonderfahrstreifen", BL, gb(*fit(bus("W", "F"), 50, 50, 0.78)))

add("250", "Verbot für Fahrzeuge aller Art", RT, vb())
for nr, titel, pic, k in [
        ("251", "Verbot für Kraftwagen", pkw(), 0.66), ("253", "Verbot für Kraftfahrzeuge über 3,5 t", lkw(), 0.64),
        ("254", "Verbot für Radverkehr", rad(), 0.62), ("255", "Verbot für Krafträder", krad(), 0.6),
        ("257-50", "Verbot für Mofas", mofa(), 0.62), ("257-51", "Verbot für Reiter", reiter(), 0.6),
        ("257-53", "Verbot für Viehtrieb", kuh(), 0.6), ("257-54", "Verbot für Kraftomnibusse", bus(), 0.64),
        ("257-55", "Verbot für Personenkraftwagen", pkws(), 0.64), ("257-56", "Verbot für Personenkraftwagen mit Anhänger", pkw_anh(), 0.66),
        ("257-57", "Verbot für Lastkraftwagen mit Anhänger", lkw_anh(), 0.66),
        ("257-58", "Verbot für Kraftfahrzeuge und Züge bis 25 km/h", traktor(), 0.62),
        ("257-59", "Verbot für Elektrokleinstfahrzeuge", escooter(), 0.62), ("259", "Verbot für Fußgänger", pers(), 0.6)]:
    add(nr, titel, RT, vb(*fit(pic, 50, 50, k)))
add("260", "Verbot für Kraftfahrzeuge", RT, vb(*fit(krad(), 50, 34, 0.38), *fit(pkw(), 50, 63, 0.44)))
add("261", "Verbot für kennzeichnungspflichtige Kraftfahrzeuge mit gefährlichen Gütern", RT, vb(*fit(gefahrgut(), 50, 51, 0.8)))
add("262", "Tatsächliche Masse (Beispiel 5,5 t)", RT, vb(T("5,5t", 50, 50, 20, "S", maxw=56)))
add("263", "Tatsächliche Achslast (Beispiel 8 t)", RT, vb(T("8t", 50, 40, 20, "S"), C(36, 66, 5.5, "S", "N", 0), C(64, 66, 5.5, "S", "N", 0),
                                                           L(36, 66, 64, 66, 3.5, "S"), PG([(45, 54), (55, 54), (50, 62)], "S")))
add("264", "Tatsächliche Breite (Beispiel 2 m)", RT, vb(T("2m", 50, 50, 17, "S", maxw=34), PG([(19, 40), (29, 50), (19, 60)], "S"),
                                                         PG([(81, 40), (71, 50), (81, 60)], "S")))
add("265", "Tatsächliche Höhe (Beispiel 3,8 m)", RT, vb(T("3,8m", 50, 50, 15, "S", maxw=54), PG([(40, 19), (60, 19), (50, 29)], "S"),
                                                         PG([(40, 81), (60, 81), (50, 71)], "S")))
add("266", "Tatsächliche Länge (Beispiel 10 m)", RT, vb(*fit(lkw(), 50, 36, 0.4), T("10m", 50, 60, 12, "S"),
                                                         *pf(50, 74, 28, 74, 2.6, 7, "S"), *pf(50, 74, 72, 74, 2.6, 7, "S")))
add("267", "Verbot der Einfahrt", RT, [C(50, 50, 46, "F", "N", 0), R(17, 42, 66, 16, "W", "N", 0, 1)])
add("268", "Schneeketten vorgeschrieben", BL, gb(C(50, 50, 22, "N", "W", 13), *[L(*pt(50, 50, 14, a), *pt(50, 50, 30, a + 18), 3, "F")
                                                                                for a in range(0, 360, 30)]))
add("269", "Verbot für Fahrzeuge mit wassergefährdender Ladung", RT, vb(*fit(tankwagen(), 50, 52, 0.72)))
add("270.1", "Beginn einer Verkehrsverbotszone zur Verminderung schädlicher Luftverunreinigungen (Umweltzone)", RT,
    zone(vb(T("Umwelt", 50, 50, 12, "S", maxw=54))))
add("270.2", "Ende einer Verkehrsverbotszone zur Verminderung schädlicher Luftverunreinigungen (Umweltzone)", GR,
    zone(vb(T("Umwelt", 50, 50, 12, "F", maxw=54))) + ZS)
add("272", "Verbot des Wendens", RT, vb(P("M61,72 V46 A11,11 0 0 0 39,46 V56", "N", "S", 8, "butt"), PG([(28, 54), (50, 54), (39, 71)], "S")))
add("273", "Verbot des Unterschreitens des angegebenen Mindestabstands (Beispiel 70 m)", RT,
    vb(*fit(lkw(), 50, 36, 0.4), T("70m", 50, 61, 12, "S"), *pf(50, 75, 28, 75, 2.6, 7, "S"), *pf(50, 75, 72, 75, 2.6, 7, "S")))
for v in (5, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130):
    add(f"274-{v}", f"Zulässige Höchstgeschwindigkeit {v} km/h", RT, vb(T(str(v), 50, 50, 30 if v < 100 else 26, "S", maxw=56)))
add("274.1", "Beginn einer Tempo-30-Zone", RT, zone(ref("274-30")))
add("274.1-20", "Beginn einer Tempo-20-Zone", RT, zone(ref("274-20")))
add("274.2", "Ende einer Tempo-30-Zone", GR, zone(grau(ref("274-30"))) + ZS)
add("274.2-20", "Ende einer Tempo-20-Zone", GR, zone(grau(ref("274-20"))) + ZS)
add("275-30", "Vorgeschriebene Mindestgeschwindigkeit 30 km/h", BL, gb(T("30", 50, 50, 34, "W")))
add("276", "Überholverbot für Kraftfahrzeuge aller Art", RT, vb(*fit(pkw("F"), 34, 50, 0.4), *fit(pkw("S"), 66, 50, 0.4)))
add("277", "Überholverbot für Kraftfahrzeuge über 3,5 t", RT, vb(*fit(lkwv("F"), 33, 49, 0.44), *fit(pkw("S"), 67, 53, 0.38)))
EINSPUR = fit(krad(), 66, 37, 0.34) + fit(rad(), 66, 63, 0.34)
add("277.1", "Verbot des Überholens von einspurigen Fahrzeugen für mehrspurige Kraftfahrzeuge und Krafträder mit Beiwagen", RT,
    vb(*fit(pkw("F"), 33, 50, 0.4), *EINSPUR))
for v in (30, 40, 50, 60, 70, 80, 100, 120):
    add(f"278-{v}", f"Ende der zulässigen Höchstgeschwindigkeit {v} km/h", GR, en(T(str(v), 50, 50, 30 if v < 100 else 26, "F", maxw=60)))
add("279-30", "Ende der vorgeschriebenen Mindestgeschwindigkeit 30 km/h", BL, gb(T("30", 50, 50, 34, "W")) + balken(ROT, 7, 43))
add("280", "Ende des Überholverbots für Kraftfahrzeuge aller Art", GR, en(*fit(pkw("F"), 33, 50, 0.42), *fit(pkw("F"), 67, 50, 0.42)))
add("281", "Ende des Überholverbots für Kraftfahrzeuge über 3,5 t", GR, en(*fit(lkwv("F"), 32, 49, 0.46), *fit(pkw("F"), 67, 53, 0.4)))
add("281.1", "Ende des Verbots des Überholens von einspurigen Fahrzeugen", GR, en(*fit(pkw("F"), 33, 50, 0.4), *grau(EINSPUR)))
add("282", "Ende sämtlicher streckenbezogener Geschwindigkeitsbeschränkungen und Überholverbote", GR, en())
add("283", "Absolutes Haltverbot", BL, HVA)
add("283-10", "Absolutes Haltverbot, Anfang (Aufstellung rechts)", BL, HVA + HP["-10"])
add("283-20", "Absolutes Haltverbot, Ende (Aufstellung rechts)", BL, HVA + HP["-20"])
add("283-30", "Absolutes Haltverbot, Mitte", BL, HVA + HP["-30"])
add("286", "Eingeschränktes Haltverbot", BL, HV)
add("286-10", "Eingeschränktes Haltverbot, Anfang (Aufstellung rechts)", BL, HV + HP["-10"])
add("286-20", "Eingeschränktes Haltverbot, Ende (Aufstellung rechts)", BL, HV + HP["-20"])
add("286-30", "Eingeschränktes Haltverbot, Mitte", BL, HV + HP["-30"])
add("290.1", "Beginn eines eingeschränkten Haltverbots für eine Zone", BL, zone(HV))
HVG = [C(50, 50, 40, "W", "F", 12), L(21.5, 21.5, 78.5, 78.5, 10, "F", "butt")]
add("290.2", "Ende eines eingeschränkten Haltverbots für eine Zone", GR, zone(HVG) + ZS)

# =====================================================================================================
# Richtzeichen (Anlage 3)
# =====================================================================================================
add("301", "Vorfahrt", RT, gz(PG([(46.5, 74), (46.5, 52), (41, 52), (50, 35), (59, 52), (53.5, 52), (53.5, 74)], "S"),
                              L(37, 63, 63, 63, 3.6, "S", "butt")))
RAUTE = [PG([(50, 4), (96, 50), (50, 96), (4, 50)], "W", "S", 2.2), PG([(50, 19), (81, 50), (50, 81), (19, 50)], "F")]
add("306", "Vorfahrtstraße", GE, RAUTE)
add("307", "Ende der Vorfahrtstraße", GE, RAUTE + striche(50, 50, 30, 5, 3.4, 1.8))
add("308", "Vorrang vor dem Gegenverkehr", BL, bq(*pf(39, 30, 39, 74, 6, 15, ROT), *pf(62, 80, 62, 20, 9, 22)))
add("310", "Ortstafel Vorderseite (Beispiel)", GE, taf(3, 22, 94, 56, T("Ort", 50, 50, 22, "S"), f="F", sw=3))
add("311", "Ortstafel Rückseite (Beispiel)", GE,
    taf(3, 14, 94, 72, T("Ziel 4 km", 50, 31, 9, "S", maxw=74), T("Ort", 50, 66, 17, "S"), f="F", sw=3)
    + Frei([L(4.5, 46, 95.5, 46, 2.4, "S", "butt"), L(9, 82, 91, 50, 5.5, ROT, "butt")]))
add("311.1", "Ortstafel Rückseite ohne Zielangabe (Beispiel)", GE,
    taf(3, 22, 94, 56, T("Ort", 50, 50, 22, "S"), f="F", sw=3) + Frei([L(8, 72, 92, 28, 6, ROT, "butt")]))
add("314", "Parken", BL, bq(T("P", 50, 50, 52, "W")))
add("314-10", "Parken, Anfang (Aufstellung rechts)", BL, bq(T("P", 50, 40, 40, "W"), *pf(70, 77, 30, 77, 5, 13)))
add("314-20", "Parken, Ende (Aufstellung rechts)", BL, bq(T("P", 50, 40, 40, "W"), *pf(30, 77, 70, 77, 5, 13)))
add("314-30", "Parken, Mitte", BL, bq(T("P", 50, 40, 40, "W"), *pf(50, 77, 26, 77, 5, 12), *pf(50, 77, 74, 77, 5, 12)))
add("314-50", "Parkhaus, Parkgarage", BL, bq(PL([(20, 36), (50, 18), (80, 36)], 7, "W"), T("P", 50, 62, 36, "W")))
add("314.1", "Beginn einer Parkraumbewirtschaftungszone", BL, zone(ref("314")))
add("314.2", "Ende einer Parkraumbewirtschaftungszone", GR, zone(ref("314")) + ZS)


def gehwegparken(quer, ganz, rechts, pfeile):
    """Zeichen 315: P oben, darunter das Fahrzeug auf dem Bordstein. pfeile: "", "a" Anfang, "e" Ende, "m" Mitte."""
    auto = pkws("W", "F") if quer else pkw("W", "F")
    if ganz:   # ganz auf dem Gehweg: Fahrzeug steht waagerecht auf der Bordsteinkante
        bild = fit(auto, 50, 62, 0.46) + [L(29, 77, 71, 77, 3.4, "W", "butt")]
    else:      # halb: die linke Seite steht auf dem Bordstein
        bild = fit(auto, 50, 61, 0.46, 9) + [PL([(29, 73), (47, 73), (47, 80), (71, 80)], 3.4, "W", cap="butt")]
        if rechts:
            bild = sp(bild)
    if not pfeile:
        return bh(T("P", 50, 28, 26, "W"), *bild)
    nach_rechts = (pfeile == "a") != rechts   # Anfang weist zur Fahrbahn
    pfeil = {True: pf(55, 28, 73, 28, 3.4, 9), False: pf(73, 28, 55, 28, 3.4, 9)}
    if pfeile == "m":
        pfeil = pf(73, 23, 55, 23, 3, 8) + pf(55, 33, 73, 33, 3, 8)
    else:
        pfeil = pfeil[nach_rechts]
    return bh(T("P", 39, 28, 26, "W"), *pfeil, *bild)


for basis, quer, ganz, rechts in [(50, 0, 0, 0), (55, 0, 0, 1), (60, 0, 1, 0), (65, 0, 1, 1), (70, 1, 0, 0), (75, 1, 0, 1), (80, 1, 1, 0), (85, 1, 1, 1)]:
    art = ("ganz" if ganz else "halb") + (" quer zur" if quer else " in") + " Fahrtrichtung " + ("rechts" if rechts else "links")
    for i, (pfeile, zusatz) in enumerate([("", ""), ("a", ", Anfang"), ("e", ", Ende"), ("m", ", Mitte")]):
        add(f"315-{basis + i}", f"Parken auf Gehwegen, {art}{zusatz}", BL, gehwegparken(quer, ganz, rechts, pfeile))
add("316", "Parken und Reisen", BL, bq(T("P+R", 50, 50, 30, "W", maxw=66)))
add("316-50", "Parken und Mitfahren", BL, bq(T("P+M", 50, 50, 30, "W", maxw=66)))
add("317", "Wandererparkplatz", BL, bq(T("P", 31, 50, 40, "W"), *fit(pers("W"), 60, 50, 0.5), *fit(pers("W"), 77, 56, 0.38)))
add("318", "Parkscheibe", BL, bq(*fit(scheibe("W", "F"), 50, 50, 0.9)))
SPIEL = (fit(house("W", "W", 5), 72, 40, 0.34) + fit(pkws("W", "F"), 68, 63, 0.32) + fit(pers("W"), 28, 50, 0.44)
         + fit(pers("W"), 46, 57, 0.28) + [C(38, 66, 3, "W", "N", 0)])
add("325.1", "Beginn eines verkehrsberuhigten Bereichs", BL, bl(*SPIEL))
add("325.2", "Ende eines verkehrsberuhigten Bereichs", BL, bl(*SPIEL) + Frei([L(10, 75, 90, 25, 6, ROT, "butt")]))
add("327", "Tunnel", BL, bq(P("M18,78 V54 A32,32 0 0 1 82,54 V78 Z", "W", "N", 0), P("M34,78 V58 A16,16 0 0 1 66,58 V78 Z", "S", "N", 0)))
add("328", "Nothalte- und Pannenbucht", BL, Zeichen(bq().rahmen + [R(22, 14, 56, 72, "W", "N", 0, 2)],
                                                   [L(33, 21, 33, 79, 3, "S", "butt"), L(45, 21, 45, 79, 2.4, "S", "butt", "8,6"),
                                                    PL([(57, 21), (57, 34), (68, 42), (68, 60), (57, 68), (57, 79)], 3, "S", cap="butt")],
                                                   ("rect", 26, 18, 74, 82)))
BAB = [PG([(35, 82), (43.5, 82), (47.5, 28), (45.5, 28)], "W"), PG([(65, 82), (56.5, 82), (52.5, 28), (54.5, 28)], "W"),
       R(28, 43, 44, 6.5, "W", "N", 0), R(31, 47, 5, 9, "W", "N", 0), R(64, 47, 5, 9, "W", "N", 0)]
add("330.1", "Autobahn", BL, bh(*BAB))
add("330.2", "Ende der Autobahn", BL, bh(*BAB) + Frei([L(22, 84, 78, 16, 6.5, ROT, "butt")]))
add("331.1", "Kraftfahrstraße", BL, bq(*fit(pkw("W", "F"), 50, 50, 0.86)))
add("331.2", "Ende der Kraftfahrstraße", BL, bq(*fit(pkw("W", "F"), 50, 50, 0.86)) + Frei([L(11, 89, 89, 11, 7, ROT, "butt")]))
add("333", "Ausfahrt von der Autobahn", BL, bl(T("Ausfahrt", 40, 50, 9, "W", maxw=46), *pf(70, 60, 84, 38, 4.5, 12)))
add("350-10", "Fußgängerüberweg", BL, Zeichen(bq().rahmen + [PG([(50, 15), (87, 82), (13, 82)], "W")],
                                              fit(pers(), 50, 54, 0.38) + [L(x, 70, x - 3, 77, 3.6, "S", "butt") for x in (33, 42, 51, 60, 69)],
                                              ("poly", [(50, 24), (79, 78), (21, 78)])))
RSW = Zeichen([R(3.5, 3.5, 93, 93, "W", "F", 1.4, 7), R(7, 7, 86, 86, "F", "N", 0, 4.5)],
              [PG([(24, 84), (31, 84), (41, 18), (38, 18)], "W"), PG([(76, 84), (69, 84), (59, 18), (62, 18)], "W")] + fit(rad("W"), 50, 60, 0.36),
              ("rect", 14, 14, 86, 86))
add("350.1-10", "Radschnellweg", GN, RSW)
add("350.2-10", "Ende des Radschnellwegs", GR, RSW + Frei(striche_r(7, 7, 93, 93)))
add("354", "Wasserschutzgebiet", BL, feld(*fit(tankwagen(), 50, 45, 0.5), T("Wasser-", 50, 65, 3.6, "S"), T("schutzgebiet", 50, 70.5, 3.6, "S")))
add("356", "Verkehrshelfer", BL, feld(*fit(kinder(), 50, 43, 0.36), T("Verkehrs-", 50, 62, 4.6, "S"), T("helfer", 50, 69, 4.6, "S")))
add("357", "Sackgasse", BL, bq(R(41, 36, 18, 50, "W", "N", 0), R(28, 18, 44, 18, ROT, "W", 3)))
add("357-50", "Sackgasse, für Radverkehr und Fußgänger durchlässig", BL,
    bq(R(41, 50, 18, 36, "W", "N", 0), R(28, 34, 44, 16, ROT, "W", 3), *fit(rad("W"), 36, 22, 0.22), *fit(pers("W"), 66, 22, 0.2)))
add("358", "Erste Hilfe", BL, feld(R(44, 32, 12, 36, ROT, "N", 0), R(32, 44, 36, 12, ROT, "N", 0)))
add("363", "Polizei", BL, feld(T("POLIZEI", 50, 50, 8, "S", maxw=38)))
for nr, titel, sh in [
        ("365-50", "Fernsprecher", fit(hoerer(), 50, 50, 0.6)),
        ("365-51", "Notrufsäule", fit(hoerer(), 50, 42, 0.42) + [T("SOS", 50, 66, 9, "S")]),
        ("365-52", "Tankstelle", fit(zapfsaeule(), 50, 50, 0.6)),
        ("365-53", "Tankstelle mit Autogas", fit(zapfsaeule(), 50, 42, 0.4) + [T("LPG", 50, 66, 8.5, "S")]),
        ("365-54", "Tankstelle mit Erdgas", fit(zapfsaeule(), 50, 42, 0.4) + [T("CNG", 50, 66, 8.5, "S")]),
        ("365-55", "Autobahnhotel", fit(bett(), 50, 50, 0.5)),
        ("365-56", "Autobahngasthaus", fit(besteck(), 50, 50, 0.6)),
        ("365-57", "Autobahnkiosk", fit(tasse(), 50, 50, 0.56)),
        ("365-58", "Toilette", [T("WC", 50, 50, 17, "S", maxw=38)]),
        ("365-59", "Autobahnkapelle", fit(kirche(), 50, 50, 0.56)),
        ("365-60", "Zelt- und Wohnwagenplatz", fit(zelt(), 50, 50, 0.52)),
        ("365-61", "Informationsstelle", [T("i", 50, 50, 30, "S")]),
        ("365-62", "Pannenhilfe", fit(schluessel(), 50, 50, 0.52)),
        ("365-65", "Ladestation für Elektrofahrzeuge", fit(zapfsaeule(), 44, 50, 0.54) + fit(lightning(50, 50, 1.0, "S"), 64, 40, 0.22)),
        ("365-66", "Wasserstofftankstelle", fit(zapfsaeule(), 50, 42, 0.4) + [T("H2", 50, 66, 8.5, "S")]),
        ("365-67", "Wohnmobilplatz", fit(wohnmobil(), 50, 50, 0.5))]:
    add(nr, titel, BL, feld(*sh))
add("385", "Ortshinweistafel (Beispiel)", GN, Zeichen([R(3, 24, 94, 52, "F", "N", 0, 5), R(6.5, 27.5, 87, 45, "N", GELB, 2, 3)],
                                                      [T("Ort", 50, 50, 20, GELB)], ("rect", 12, 33, 88, 67)))
add("386.1", "Touristischer Hinweis (Beispiel)", BR, Zeichen([R(3, 16, 94, 68, "F", "N", 0, 5), R(6.5, 19.5, 87, 61, "N", "W", 2, 3)],
                                                           fit(burg(), 50, 50, 0.6), ("rect", 12, 25, 88, 75)))
add("390", "Mautpflicht nach dem Bundesfernstraßenmautgesetz", RT, vb(T("MAUT", 50, 36, 11, "S"), *fit(lkw(), 50, 62, 0.42)))
add("391", "Mautpflichtige Strecke", RT, vb(T("MAUT", 50, 50, 15, "S", maxw=54)))
add("392", "Zollstelle", RT, vb(T("ZOLL", 50, 37, 10, "S"), T("DOUANE", 50, 63, 7.5, "S", maxw=44)) + Frei([L(15, 50, 85, 50, 3.6, "S", "butt")]))
add("394", "Laternenring", RT, [L(50, 4, 50, 96, 9, GRAU, "butt"), R(40, 32, 20, 36, "W", "F", 1.4), R(40, 32, 20, 11, "F", "N", 0),
                                 R(40, 57, 20, 11, "F", "N", 0)])


def wegw(links, *sh, f="F", rand="S"):
    form = [PG([(4, 50), (22, 30), (96, 30), (96, 70), (22, 70)], f, rand, 2.6)]
    return Zeichen(form if links else sp(form), sh, ("rect", 24, 36, 90, 64) if links else ("rect", 10, 36, 76, 64))


add("415-10", "Pfeilwegweiser auf Bundesstraßen, linksweisend, leer", GE, wegw(True), "leer")
add("415-20", "Pfeilwegweiser auf Bundesstraßen, rechtsweisend, leer", GE, wegw(False), "leer")
add("419-10", "Pfeilwegweiser auf sonstigen Straßen, linksweisend, leer", WS, wegw(True), "leer")
add("419-20", "Pfeilwegweiser auf sonstigen Straßen, rechtsweisend, leer", WS, wegw(False), "leer")
BW = [PG([(5, 50), (22, 31), (95, 31), (95, 69), (22, 69)], "F", "F", 2.6), PG([(10, 50), (24, 35), (91, 35), (91, 65), (24, 65)], "N", "W", 1.8)]
add("430-10", "Wegweiser zur Autobahn, linksweisend, leer", BL, BW, "leer")
add("430-20", "Wegweiser zur Autobahn, rechtsweisend, leer", BL, sp(BW), "leer")
add("401", "Nummernschild für Bundesstraßen, leer", GE, [R(12, 28, 76, 44, "F", "S", 3, 4)], "leer")
add("405", "Nummernschild für Autobahnen, leer", BL, [PG([(4, 50), (20, 26), (80, 26), (96, 50), (80, 74), (20, 74)], "F", "F", 3),
                                                      PG([(10, 50), (22.5, 31), (77.5, 31), (90, 50), (77.5, 69), (22.5, 69)], "N", "W", 2)], "leer")
add("410", "Nummernschild für Europastraßen, leer", GN, [R(10, 28, 80, 44, "F", "N", 0, 4), R(13.5, 31.5, 73, 37, "N", "W", 2, 2)], "leer")
add("437", "Straßennamensschild, leer", WS, [R(3, 34, 94, 32, "F", "S", 2.6, 3)], "leer")
add("448", "Ankündigungstafel, Ausfahrt (Beispiel)", BL, bl(T("Ausfahrt", 50, 41, 9, "W", maxw=66), T("500 m", 50, 61, 9, "W")))


def abake(k, f="F"):
    out = [R(33, 5, 34, 90, f, "N", 0, 3), R(36, 8, 28, 84, "N", "W", 1.5, 1.5)]
    for y in {3: (24, 50, 76), 2: (36, 64), 1: (50,)}[k]:
        out.append(PG([(38, y + 4), (62, y - 14), (62, y - 3), (38, y + 15)], "W"))
    return out


add("450-50", "Ankündigungsbake, einstreifig (100 m)", BL, abake(1))
add("450-51", "Ankündigungsbake, zweistreifig (200 m)", BL, abake(2))
add("450-52", "Ankündigungsbake, dreistreifig (300 m)", BL, abake(3))
add("454-10", "Umleitungswegweiser, linksweisend", GE, wegw(True, T("Umleitung", 57, 50, 8.5, "S", maxw=60)))
add("454-20", "Umleitungswegweiser, rechtsweisend", GE, wegw(False, T("Umleitung", 43, 50, 8.5, "S", maxw=60)))
UPF = [L(38, 76, 38, 58, 5, "S", "butt"), P("M38,60 V42 Q38,32 30,32", "N", "S", 5, "butt"), PG([(31, 23), (18, 32), (31, 41)], "S")]
add("455.1-10", "Ankündigung oder Fortsetzung der Umleitung, links", GE, taf(8, 8, 84, 84, T("U", 62, 50, 32, "S"), *UPF, f="F", sw=3))
add("455.1-20", "Ankündigung oder Fortsetzung der Umleitung, rechts", GE, taf(8, 8, 84, 84, T("U", 38, 50, 32, "S"), *sp(UPF), f="F", sw=3))
add("455.1-30", "Ankündigung oder Fortsetzung der Umleitung, geradeaus", GE,
    taf(8, 8, 84, 84, T("U", 37, 50, 32, "S"), *pf(68, 78, 68, 22, 5.5, 16, "S"), f="F", sw=3))
add("457.1", "Umleitungsankündigung", GE, taf(3, 30, 94, 40, T("Umleitung", 50, 50, 11, "S", maxw=78), f="F", sw=3))
add("457.2", "Ende der Umleitung", GE, taf(3, 30, 94, 40, T("Umleitung", 50, 50, 11, "S", maxw=78), f="F", sw=3)
    + Frei([L(8, 64, 92, 36, 5, ROT, "butt")]))
add("460-50", "Bedarfsumleitung (Beispiel U 22)", BL, bq(T("U22", 50, 50, 26, "W", maxw=66)))

# =====================================================================================================
# Verkehrseinrichtungen (Anlage 4)
# =====================================================================================================
add("600-30", "Absperrschranke", RT, [R(3, 40, 94, 20, "W", "F", 1.4, 1)] + [R(3 + i * 15.67, 40, 15.67, 20, "F", "N", 0) for i in (0, 2, 4)])
add("600-60", "Sperrpfosten", RT, [R(42, 6, 16, 88, "W", "F", 1.4, 4)] + [R(42, y, 16, 14, "F", "N", 0) for y in (14, 42, 70)])


def schraffen(x, y, w, h, k, rechts=True, f="F"):
    """Tafel mit k roten Schraegstreifen, bei rechts fallen sie nach links zur Fahrbahn."""
    st = (h + w * 0.7) / (2 * k + 1)
    out = [R(x, y, w, h, "W", f, 1.4, 1.5)]
    for i in range(k + 1):
        y0 = y - w * 0.7 + 2 * i * st
        pts = clip([(x, y0 + w * 0.7), (x + w, y0), (x + w, y0 + st), (x, y0 + st + w * 0.7)], x, y, x + w, y + h)
        if len(pts) > 2:
            out.append(PG(pts, f))
    return out if rechts else sp(out)


add("605-10", "Leitbake, Schraffenbake, Aufstellung rechts", RT, schraffen(36, 4, 28, 92, 5))
add("605-20", "Leitbake, Schraffenbake, Aufstellung links", RT, schraffen(36, 4, 28, 92, 5, False))


def pfeilbake(links=True):
    out = [R(36, 4, 28, 92, "W", "F", 1.4, 1.5)]
    for y in (10, 33, 56, 79):
        out.append(PG([(62, y - 4), (38, y + 7), (62, y + 18), (62, y + 10), (55, y + 7), (62, y + 4)], "F"))
    return out if links else sp(out)


add("605-11", "Leitbake, Pfeilbake, Aufstellung rechts", RT, pfeilbake())
add("605-21", "Leitbake, Pfeilbake, Aufstellung links", RT, pfeilbake(False))
add("610-40", "Leitkegel", RT, [PG([(44, 8), (56, 8), (72, 78), (28, 78)], "F"), PG([(40.3, 24), (59.7, 24), (63.3, 40), (36.7, 40)], "W"),
                                 PG([(33, 56), (67, 56), (70.4, 71), (29.6, 71)], "W"), R(14, 78, 72, 12, "F", "N", 0, 3)])
ABSP = (schraffen(8, 22, 16, 66, 4) + sp(schraffen(8, 22, 16, 66, 4))
        + [R(24, 22, 52, 66, "W", "F", 1.4), L(30, 92, 30, 88, 4, "S"), L(70, 92, 70, 88, 4, "S")])
add("615", "Fahrbare Absperrtafel", RT, ABSP + [C(50, 62, 18, BLAU, "N", 0)] + fit(pf(30, 30, 72, 72, 9, 24), 50, 62, 0.4)
    + [C(34, 32, 6, GELB, "S", 1.2), C(66, 32, 6, GELB, "S", 1.2)])
BLINK = [C(x, y, 3.2, GELB, "S", 0.8) for x, y in ((62, 34), (56, 42), (50, 50), (44, 58), (38, 66), (38, 54), (38, 78), (50, 78), (44, 72))]
add("616-31", "Fahrbare Absperrtafel mit Blinkpfeil", RT, ABSP + [R(28, 26, 44, 58, "S", "N", 0, 2)] + BLINK)
PFOSTEN = [PG([(41, 14), (59, 8), (59, 94), (41, 94)], "W", "S", 2), PG([(41, 26), (59, 20), (59, 46), (41, 52)], "S")]
add("620-40", "Leitpfosten rechts", WS, PFOSTEN + [R(46.5, 28, 7, 14, "W", "N", 0)])
add("620-41", "Leitpfosten links", WS, sp(PFOSTEN) + [C(50, 30, 3.4, "W", "N", 0), C(50, 42, 3.4, "W", "N", 0)])
RICHT = Zeichen([R(8, 8, 84, 84, "W", "F", 1.6, 3)], [PG([(68, 20), (30, 50), (68, 80), (68, 60), (56, 50), (68, 40)], "F")], ("rect", 15, 15, 85, 85))
add("625-10", "Richtungstafel in Kurven, linksweisend", RT, RICHT)
add("625-20", "Richtungstafel in Kurven, rechtsweisend", RT, Zeichen(RICHT.rahmen, sp(RICHT.inhalt), RICHT.zone))
add("626-10", "Leitplatte, Aufstellung rechts", RT, schraffen(22, 8, 56, 84, 3))
add("626-20", "Leitplatte, Aufstellung links", RT, schraffen(22, 8, 56, 84, 3, False))
add("630-10", "Parkwarntafel, links vorbei", RT, schraffen(12, 12, 76, 76, 3))
add("630-20", "Parkwarntafel, rechts vorbei", RT, schraffen(12, 12, 76, 76, 3, False))

# =====================================================================================================
# Zusatzzeichen
# =====================================================================================================
def za(nr, titel, elems):
    add(nr, titel, WS, elems, "zz")


za("1000-10", "Richtung, linksweisend", zz(*pf(76, 50, 22, 50, 8, 22, "S")))
za("1000-20", "Richtung, rechtsweisend", zz(*pf(24, 50, 78, 50, 8, 22, "S")))
za("1000-30", "Beide Richtungen", zz(*pf(50, 50, 18, 50, 8, 20, "S"), *pf(50, 50, 82, 50, 8, 20, "S")))
za("1000-32", "Radverkehr kreuzt von links und rechts", zz(*fit(rad(), 50, 40, 0.42), *pf(50, 70, 26, 70, 3, 9, "S"),
                                                            *pf(50, 70, 74, 70, 3, 9, "S"), hoch=True))
za("1001-30", "Länge einer Strecke (Beispiel auf 800 m)", zz(T("800 m", 50, 50, 13, "S", maxw=50), *pf(17, 63, 17, 36, 3.5, 10, "S"),
                                                              *pf(83, 63, 83, 36, 3.5, 10, "S")))
VVS = [P("M50,76 V58 Q50,46 62,46 H78", "N", "S", 10, "butt"), L(50, 52, 50, 24, 4, "S", "butt"), L(50, 46, 24, 46, 4, "S", "butt")]
za("1002-10", "Verlauf der Vorfahrtstraße, abknickend nach links", zz(*sp(VVS), hoch=True))
za("1002-20", "Verlauf der Vorfahrtstraße, abknickend nach rechts", zz(*VVS, hoch=True))
za("1004-30", "Entfernungsangabe (Beispiel 100 m)", zz(T("100 m", 50, 50, 15, "S", maxw=72)))
za("1004-32", "Stop in 100 m", zz(*tx(["STOP", "100 m"], 13), hoch=True))
za("1006-30", "Schleudergefahr für Wohnwagengespanne", zz(*fit(pkw_anh(), 50, 50, 0.7, -8), hoch=True))
for nr, t, lines in [("1007-30", "Ölspur", ["Ölspur"]), ("1007-32", "Rollsplitt", ["Rollsplitt"]),
                     ("1007-33", "Baustellenausfahrt", ["Baustellen-", "ausfahrt"]), ("1007-34", "Straßenschäden", ["Straßen-", "schäden"]),
                     ("1007-35", "Verschmutzte Fahrbahn", ["Verschmutzte", "Fahrbahn"]),
                     ("1007-38", "Baustellenverkehr", ["Baustellen-", "verkehr"]), ("1007-50", "Unfall", ["Unfall"]),
                     ("1007-51", "Hochwasser", ["Hochwasser"])]:
    za(nr, t, zz(*tx(lines, 13 if len(lines) == 1 else 11.5), hoch=len(lines) > 1))
za("1008-30", "Vorfahrt geändert", zz(*tx(["Vorfahrt", "geändert"], 12), hoch=True))
za("1008-31", "Verkehrsführung geändert", zz(*tx(["Verkehrsführung", "geändert"], 12), hoch=True))
za("1010-10", "Kinder dürfen auf der Fahrbahn und dem Seitenstreifen spielen", zz(*fit(pers(), 44, 50, 0.44), C(66, 61, 5, "S", "N", 0)))
for nr, titel, pic, k in [
        ("1010-50", "Kraftwagen und sonstige mehrspurige Kraftfahrzeuge", pkw(), 0.62),
        ("1010-51", "Kraftfahrzeuge über 3,5 t", lkw(), 0.6), ("1010-52", "Radverkehr", rad(), 0.6), ("1010-53", "Fußgänger", pers(), 0.46),
        ("1010-54", "Reiter", reiter(), 0.5), ("1010-55", "Viehtrieb", kuh(), 0.6), ("1010-56", "Straßenbahn", tram(), 0.54),
        ("1010-57", "Kraftomnibus", bus(), 0.6), ("1010-58", "Personenkraftwagen", pkws(), 0.6),
        ("1010-59", "Personenkraftwagen mit Anhänger", pkw_anh(), 0.72), ("1010-60", "Lastkraftwagen mit Anhänger", lkw_anh(), 0.72),
        ("1010-61", "Kraftfahrzeuge und Züge bis 25 km/h", traktor(), 0.58), ("1010-62", "Krafträder", krad(), 0.56),
        ("1010-63", "Mofas", mofa(), 0.6), ("1010-67", "Wohnmobile", wohnmobil(), 0.6),
        ("1010-68", "Elektrokleinstfahrzeuge", escooter(), 0.58), ("1010-69", "Lastenfahrrad", lastenrad(), 0.6)]:
    za(nr, titel, zz(*fit(pic, 50, 50, k)))
za("1010-65", "E-Bikes", zz(*fit(rad(), 40, 50, 0.52), *fit(lightning(50, 50, 1.0, "S"), 78, 50, 0.4)))
za("1010-66", "Elektrisch betriebene Fahrzeuge", zz(*fit(pkws(), 40, 50, 0.56), *fit(stecker(), 78, 50, 0.36)))
za("1010-70", "Carsharing", zz(*fit(pkws(), 50, 47, 0.5), *fit(pers(), 20, 50, 0.38), *fit(pers(), 80, 50, 0.38)))
for nr, t, lines, h in [("1012-30", "Ladezone", ["Ladezone"], 13), ("1012-31", "Ende", ["Ende"], 15),
                        ("1012-32", "Radfahrer absteigen", ["Radfahrer", "absteigen"], 11), ("1012-34", "Grüne Welle bei 50 km/h", ["Grüne Welle", "bei 50 km/h"], 9),
                        ("1012-35", "bei Rot hier halten", ["bei Rot", "hier halten"], 9), ("1012-36", "Lärmschutz", ["Lärmschutz"], 12),
                        ("1012-50", "Schule", ["Schule"], 14), ("1012-51", "Kindergarten", ["Kindergarten"], 11),
                        ("1012-52", "Altenheim", ["Altenheim"], 12), ("1012-53", "Krankenhaus", ["Krankenhaus"], 11)]:
    za(nr, t, zz(*tx(lines, h), hoch=len(lines) > 1))
za("1020-12", "Radverkehr und Anlieger frei", zz(*fit(rad(), 50, 35, 0.34), *tx(["Anlieger frei"], 10, 67), hoch=True))
za("1020-30", "Anlieger frei", zz(*tx(["Anlieger frei"], 11)))
za("1020-32", "Bewohner mit Parkausweis frei", zz(*tx(["Bewohner mit", "Parkausweis", "frei"], 9.5), hoch=True))
for nr, titel, pic, k in [
        ("1022-10", "Radverkehr frei", rad(), 0.44), ("1022-11", "Mofas frei", mofa(), 0.44), ("1022-12", "Krafträder frei", krad(), 0.42),
        ("1024-10", "Personenkraftwagen frei", pkws(), 0.44), ("1024-12", "Kraftfahrzeuge über 3,5 t frei", lkw(), 0.44),
        ("1024-14", "Kraftomnibus frei", bus(), 0.42), ("1024-16", "Straßenbahn frei", tram(), 0.44),
        ("1024-17", "Kraftfahrzeuge und Züge bis 25 km/h frei", traktor(), 0.44)]:
    za(nr, titel, zz(*fit(pic, 30, 50, k), T("frei", 71, 50, 12, "S", maxw=34)))
for nr, t, lines in [
        ("1026-30", "Taxi frei", ["Taxi frei"]), ("1026-32", "Linienverkehr frei", ["Linienverkehr", "frei"]),
        ("1026-33", "Einsatzfahrzeuge frei", ["Einsatz-", "fahrzeuge", "frei"]),
        ("1026-34", "Krankenfahrzeuge frei", ["Kranken-", "fahrzeuge", "frei"]), ("1026-35", "Lieferverkehr frei", ["Lieferverkehr", "frei"]),
        ("1026-36", "Landwirtschaftlicher Verkehr frei", ["Landwirtschaft-", "licher Verkehr", "frei"]),
        ("1026-37", "Forstwirtschaftlicher Verkehr frei", ["Forstwirtschaft-", "licher Verkehr", "frei"]),
        ("1026-38", "Land- und forstwirtschaftlicher Verkehr frei", ["Land- und forst-", "wirtschaftlicher", "Verkehr frei"]),
        ("1026-39", "Betriebs- und Versorgungsdienst frei", ["Betriebs- und", "Versorgungs-", "dienst frei"]),
        ("1026-61", "Elektrofahrzeuge frei", ["Elektro-", "fahrzeuge", "frei"]),
        ("1028-30", "Baustellenfahrzeuge frei", ["Baustellen-", "fahrzeuge", "frei"]),
        ("1028-32", "Anlieger bis Baustelle frei", ["Anlieger bis", "Baustelle frei"])]:
    za(nr, t, zz(*tx(lines, {1: 13, 2: 11.5, 3: 9.5}[len(lines)]), hoch=len(lines) > 1))
za("1040-30", "Zeitliche Beschränkung (Beispiel 16-18 h)", zz(T("16-18 h", 50, 50, 14, "S", maxw=76)))
za("1040-32", "Parkscheibe 2 Stunden", zz(*fit(scheibe(), 26, 50, 0.46), T("2 Std.", 65, 50, 11, "S", maxw=42)))
za("1042-30", "werktags", zz(T("werktags", 50, 50, 13, "S", maxw=76)))
za("1042-33", "Zeitliche Beschränkung an Wochentagen (Beispiel Mo-Fr 16-18 h)", zz(*tx(["Mo-Fr", "16-18 h"], 12), hoch=True))
za("1042-51", "Sa und So", zz(T("Sa und So", 50, 50, 12, "S", maxw=76)))
za("1044-10", "Nur Schwerbehinderte mit außergewöhnlicher Gehbehinderung und Blinde", zz(*fit(rollstuhl(), 50, 50, 0.62), hoch=True))
za("1044-30", "Bewohner mit Parkausweis", zz(*tx(["Bewohner mit", "Parkausweis"], 11), hoch=True))
za("1050-30", "Taxi", zz(T("TAXI", 50, 50, 16, "S")))
za("1050-33", "Elektrofahrzeuge", zz(*tx(["Elektro-", "fahrzeuge"], 11.5), hoch=True))
za("1052-30", "Fahrzeuge mit gefährlichen Gütern", zz(*fit(gefahrgut(), 50, 50, 0.6)))
za("1052-31", "Fahrzeuge mit wassergefährdender Ladung", zz(*fit(tankwagen(), 50, 49, 0.56), hoch=True))
za("1053-30", "Parken in gekennzeichneten Flächen erlaubt", zz(*tx(["Parken in", "gekennzeichneten", "Flächen erlaubt"], 9), hoch=True))
za("1053-31", "mit Parkschein", zz(*tx(["mit", "Parkschein"], 12), hoch=True))
za("1053-32", "gebührenpflichtig", zz(*tx(["gebühren-", "pflichtig"], 11.5), hoch=True))
za("1053-33", "Massenangabe (Beispiel 7,5 t)", zz(T("7,5 t", 50, 50, 16, "S")))
za("1053-34", "auf dem Seitenstreifen", zz(*tx(["auf dem", "Seitenstreifen"], 11), hoch=True))
za("1053-35", "bei Nässe", zz(T("bei Nässe", 50, 50, 13, "S", maxw=76)))
za("1053-36", "Durchgangsverkehr", zz(*tx(["Durchgangs-", "verkehr"], 11.5), hoch=True))

# =====================================================================================================
# Hinweisschilder fuer Leitungen (Schema nach DIN 4066 bis 4069, Normen nicht gelesen) und Sonstiges
# =====================================================================================================
def hsch(kopf, f, rand, schrift):
    return Zeichen([R(14, 6, 72, 88, f, rand, 4, 4)],
                   [T(kopf, 50, 25, 14, schrift, maxw=54), L(27, 44, 73, 44, 3.5, schrift, "butt"), L(50, 44, 50, 82, 3.5, schrift, "butt"),
                    T("4,2", 35, 64, 8.5, schrift), T("6,5", 65, 64, 8.5, schrift)], ("rect", 21, 13, 79, 87))


roh("hs_hydrant", "Hinweisschild Hydrant", ("#FFFFFF", ROT), hsch("H 100", "F", "S", SW))
roh("hs_wasser", "Hinweisschild Wasserleitung, Schieber", (BLAU, "#FFFFFF"), hsch("S 100", "F", "F", "W"))
roh("hs_gas", "Hinweisschild Gasleitung, Schieber", GE, hsch("G 100", "F", "S", "S"))
roh("hs_abwasser", "Hinweisschild Abwasserleitung", (GRUEN, "#FFFFFF"), hsch("A 300", "F", "F", "W"))
roh("hs_standort", "Schilderstandort, Pfosten mit Schild", WS, [L(50, 50, 50, 94, 5, "S", "butt"), C(50, 28, 22, "F", "S", 5), L(38, 94, 62, 94, 5, "S")])
roh("hs_standort_mehrfach", "Schilderstandort, Pfosten mit mehreren Schildern", WS,
    [L(50, 40, 50, 94, 5, "S", "butt"), PG([(50, 6), (70, 40), (30, 40)], "F", "S", 5), R(32, 48, 36, 18, "F", "S", 5, 2), L(38, 94, 62, 94, 5, "S")])

SYMBOLS = S

# ---- Linien und Flaechen (QGIS-Stildatei) ----
W = "#FFFFFF"


def fb(*eb, breite=3.2):  # Markierung auf asphaltgrauem Band
    return [linie(ASPHALT, breite)] + list(eb)


LINIEN = [
    ("Zeichen 295 Fahrstreifenbegrenzung, durchgezogen", fb(linie(W, 0.5))),
    ("Zeichen 295 Fahrstreifenbegrenzung, Doppellinie", fb(linie(W, 0.4, versatz=-0.45), linie(W, 0.4, versatz=0.45))),
    ("Zeichen 295 Fahrbahnbegrenzung, Breitstrich", fb(linie(W, 0.9))),
    ("Zeichen 296 Einseitige Fahrstreifenbegrenzung", fb(linie(W, 0.4, versatz=-0.45), linie(W, 0.4, [3, 3], versatz=0.45))),
    ("Zeichen 340 Leitlinie", fb(linie(W, 0.5, [3, 6]))),
    ("Zeichen 340 Warnlinie", fb(linie(W, 0.5, [6, 3]))),
    ("Zeichen 340 Leitlinie, Breitstrich (Radfahrstreifen, Ein- und Ausfädelung)", fb(linie(W, 0.9, [3, 3]))),
    ("Zeichen 294 Haltlinie", fb(linie(W, 1.6), breite=4)),
    ("Zeichen 341 Wartelinie", fb(linie(W, 1.6, [2, 1]), breite=4)),
    ("Zeichen 342 Haifischzähne", fb(marken(mk("triangle", 1.6, W), 2.4), breite=4)),
    ("Zeichen 299 Grenzmarkierung für Halt- oder Parkverbote", fb(linie(W, 0.3, versatz=-1), linie(W, 0.3, versatz=1),
                                                                   marken(mk("line", 2.6, W, rw=0.3, winkel=40), 3.2), breite=4)),
    ("Vorübergehende Markierung, durchgezogen (gelb)", fb(linie(GELB, 0.5))),
    ("Vorübergehende Markierung, unterbrochen (gelb)", fb(linie(GELB, 0.5, [3, 6]))),
    ("Absperrschranke, rot-weiß", [linie(ROT, 1.6), linie(W, 1.2, [2.5, 2.5])]),
    ("Absperrung mit Leitbaken", [linie(ROT, 0.3, [1, 1]), marken(sv("vz_605_10", 5, ROT, SW), 7)]),
    ("Absperrung mit Leitkegeln", [linie(ROT, 0.3, [1, 1]), marken(sv("vz_610_40", 3.6, ROT, SW), 6)]),
    ("Leitpfosten", [linie("#9AA0A6", 0.25), marken(sv("vz_620_40", 4, W, SW), 10)]),
    ("Strecke mit Haltverbot", [linie(ROT, 0.9), marken(sv("vz_283", 4.5, BLAU, SW), 16)]),
    ("Strecke mit eingeschränktem Haltverbot", [linie(ROT, 0.9, [3, 1.5]), marken(sv("vz_286", 4.5, BLAU, SW), 16)]),
    ("Strecke mit Parken", [linie(BLAU, 0.9), marken(sv("vz_314", 4.5, BLAU, SW), 16)]),
    ("Strecke mit Tempo 30", [linie(ROT, 0.6), marken(sv("vz_274_30", 4.5, ROT, SW), 16)]),
    ("Strecke mit Tempo 50", [linie(ROT, 0.6), marken(sv("vz_274_50", 4.5, ROT, SW), 16)]),
    ("Strecke mit Tempo 70", [linie(ROT, 0.6), marken(sv("vz_274_70", 4.5, ROT, SW), 16)]),
    ("Strecke mit Überholverbot", [linie(ROT, 0.6, [4, 2]), marken(sv("vz_276", 4.5, ROT, SW), 16)]),
    ("Einbahnstraße mit Zeichen 220", [linie(BLAU, 0.6), marken(sv("vz_220_20", 7, BLAU, SW), 18)]),
    ("Umleitungsstrecke mit Zeichen 454", [linie(GELB, 1.2), linie(SW, 0.25, versatz=-0.7), linie(SW, 0.25, versatz=0.7),
                                           marken(sv("vz_454_20", 7, GELB, SW), 20)]),
]

FLAECHEN = [
    ("Zeichen 293 Fußgängerüberweg", [voll(ASPHALT), schraffur(W, 1.4, 90, 2.8)]),
    ("Zeichen 298 Sperrfläche", [voll(ASPHALT), schraffur(W, 0.5, 45, 2.4), band(W, 0.5)]),
    ("Fahrbahn, Asphalt", [voll(ASPHALT)]),
    ("Parkstand, markiert", [voll(ASPHALT), band(W, 0.4), muster(sv("vz_314", 5, BLAU, SW), 14)]),
    ("Parkstand für Schwerbehinderte", [voll(ASPHALT), band(W, 0.4), muster(sv("zz_1044_10", 6, W, SW), 14)]),
    ("Ladebereich, Ladezone", [voll(ASPHALT), band(W, 0.4), schraffur(W, 0.3, 45, 3)]),
    ("Bushaltestelle, Haltestellenbereich", [voll(ASPHALT), band(GELB, 0.5), muster(sv("vz_224", 5, GELB, SW), 14)]),
    ("Taxenstand", [voll(ASPHALT), band(W, 0.4), muster(sv("zz_1050_30", 7, W, SW), 14)]),
    ("Radfahrstreifen, rot eingefärbt", [voll("#B5403A"), band(W, 0.5)]),
    ("Arbeitsstelle, abgesperrt", [voll("#F7B50033"), linie(ROT, 1.4), linie(W, 1.0, [2.5, 2.5])]),
    ("Haltverbotsbereich", [voll("#C1121C26"), linie(ROT, 0.6), muster(sv("vz_283", 5, BLAU, SW), 16)]),
    ("Bereich mit eingeschränktem Haltverbot", [voll("#C1121C1A"), linie(ROT, 0.6, [3, 1.5]), muster(sv("vz_286", 5, BLAU, SW), 16)]),
    ("Umweltzone", [voll("#00875422"), linie(GRUEN, 0.7), muster(sv("vz_270p1", 7, ROT, SW), 20)]),
    ("Fahrradzone", [voll("#00538A1F"), linie(BLAU, 0.7), muster(sv("vz_244p3", 7, BLAU, SW), 20)]),
]
