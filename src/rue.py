"""Dessine la rue de commerces du site (SVG en ligne, aucune image à charger).

Toutes les couleurs passent par des variables CSS : la même rue sert le soir (haut de l'accueil)
et le matin (contact), en changeant seulement les variables du conteneur.
Repère : x de -360 à 2420, trottoir à y=640, commerce du visiteur centré sur x=1220.
"""
import json
import pathlib
import re

SOL = 640


def f(n):
    """Nombre court pour alléger le SVG."""
    return f"{n:.1f}".rstrip("0").rstrip(".")


def rect(x, y, w, h):
    return f"M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}z"


def arche(x, y, w, h, r):
    """Fenêtre au sommet légèrement bombé."""
    return f"M{f(x)} {f(y + h)}V{f(y + r)}Q{f(x + w / 2)} {f(y - r)} {f(x + w)} {f(y + r)}V{f(y + h)}z"


def p(d, cls, extra=""):
    return f'<path class="{cls}" d="{d}"{extra}/>'


def fenetres(liste, bombe=False):
    """Fenêtres d'étage : encadrement, vitre, croisillons, appui. liste = (x, y, w, h, allumée)."""
    cadre = vitre = lueur = bois = appui = rideau = ""
    for x, y, w, h, on in liste:
        forme = arche if bombe else (lambda a, b, c, d, r: rect(a, b, c, d))
        cadre += forme(x - 5, y - 5, w + 10, h + 5, 7)
        if on:
            lueur += forme(x, y, w, h, 6)
            rideau += f"M{f(x)} {f(y + 2)}h{f(w * .3)}q{f(-w * .04)} {f(h * .5)} {f(-w * .2)} {f(h - 4)}h{f(-w * .1)}z"
            rideau += f"M{f(x + w)} {f(y + 2)}h{f(-w * .3)}q{f(w * .04)} {f(h * .5)} {f(w * .2)} {f(h - 4)}h{f(w * .1)}z"
        else:
            vitre += forme(x, y, w, h, 6)
        bois += rect(x + w / 2 - 1.5, y, 3, h) + rect(x, y + h * .34, w, 3)
        appui += rect(x - 9, y + h, w + 18, 7)
    out = p(cadre, "tr2")
    if vitre:
        out += p(vitre, "vi")
    if lueur:
        out += p(lueur, "lu") + p(rideau, "ri")
    return out + p(bois, "tr2") + p(appui, "tr")


def briques(x, y, w, h):
    return f'<rect class="bq" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"/>'


def store(x, y, w, h, n, c1, c2="st0"):
    """Store banne rayé, bord festonné."""
    pas = w / n
    a = b = ""
    for i in range(n):
        xi = x + i * pas
        hx = x + 10 + i * (w - 20) / n
        d = (f"M{f(hx)} {f(y)}h{f((w - 20) / n)}L{f(xi + pas)} {f(y + h)}"
             f"q{f(-pas / 2)} {f(pas * .55)} {f(-pas)} 0z")
        if i % 2:
            b += d
        else:
            a += d
    return p(a, c1) + p(b, c2) + p(rect(x + 8, y - 3, w - 16, 5), "tr2")


def enseigne(x, y, w, h, texte, cls="", taille=22, esp=3):
    return (f'<g class="ens {cls}">' + p(rect(x, y, w, h), "enf") + p(rect(x, y + h, w, 4), "tr")
            + f'<text class="ent" x="{f(x + w / 2)}" y="{f(y + h / 2 + taille * .35)}" font-size="{taille}" '
              f'letter-spacing="{esp}">{texte}</text></g>')


def boutique(i, contenu):
    return f'<g class="bt b{i}" data-b="{i}">{contenu}</g>'


def flaque(i, cx, rx):
    return f'<ellipse class="fl l{i}" cx="{f(cx)}" cy="664" rx="{f(rx)}" ry="26"/>'


def vitrine(i, d, interieur):
    """Vitrine éteinte, puis la même allumée par-dessus (opacité pilotée par --l{i})."""
    return p(d, "vt") + f'<g class="al l{i}">{p(d, "vl")}{interieur}</g>'


def reflets(d):
    return p(d, "rf")


# ---------------------------------------------------------------- les façades, de gauche à droite
def maison(x=-360, mur="m7", bas="sb7", porte="po2"):
    w = 190
    g = p(f"M{x - 6} 296l{w / 2 + 6} -96l{w / 2 + 6} 96z", "to") + p(rect(x, 292, w, SOL - 292), mur) + p(rect(x - 4, 288, w + 8, 9), "tr")
    g += fenetres([(x + 26, 322, 50, 76, 1), (x + 114, 322, 50, 76, 0), (x + 24, 470, 60, 92, 1)])
    g += p(rect(x + 110, 474, 56, 166), porte) + p(arche(x + 119, 486, 38, 40, 5), "lu") + p(rect(x + 156, 562, 4, 14), "tr")
    g += p(rect(x, 600, 104, 40), bas) + p(rect(x + 104, 634, 68, 8), "tr")
    return g


def plombier():
    x, w = -170, 190
    g = p(rect(x + 118, 168, 26, 50) + rect(x + 114, 162, 34, 8), "to2")
    g += p(f"M{x} 262l22 -54h{w - 44}l22 54z", "to") + p(rect(x, 262, w, SOL - 262), "m4") + p(rect(x - 4, 256, w + 8, 10), "tr")
    g += fenetres([(x + 26, 292, 50, 84, 0), (x + 114, 292, 50, 84, 1)], True)
    g += p(rect(x + 6, 446, w - 12, SOL - 446), "sb3")
    vit = rect(x + 18, 468, 100, 134)
    baignoire = f"M{x + 28} 566h82v6h-4q-2 24 -20 24h-34q-18 0 -20 -24h-4z"
    robinet = f"M{x + 40} 566v-40q0 -14 14 -14t14 14v6h-8v-6q0 -6 -6 -6t-6 6v40z"
    inte = p(baignoire, "ig") + p(robinet + rect(x + 82, 492, 26, 40), "ip")
    g += boutique(9, vitrine(9, vit, inte) + p(rect(x + 16, 602, 104, 6), "tr") + p(rect(x + 130, 466, 46, 174), "po3")
                  + vitrine(9, rect(x + 138, 476, 30, 82), "") + p(rect(x + 168, 580, 4, 14), "tr")
                  + reflets(f"M{x + 34} 602l42 -134h16l-42 134z") + enseigne(x + 10, 412, w - 20, 34, "PLOMBIER", "", 20, 4))
    return g + flaque(9, x + 78, 90)


def boulangerie():
    x, w = 20, 270
    g = ""
    # pignon à gradins
    d = f"M{x} {SOL}V262h26v-32h26v-32h26v-32h26v-30h62v30h26v32h26v32h26v32h26V{SOL}z"
    g += p(d, "m1") + briques(x, 262, w, 180)
    couv = "".join(rect(x + a, b, 30, 6) for a, b in ((-2, 258), (24, 226), (50, 194), (76, 162), (164, 162), (190, 194), (216, 226), (242, 258)))
    g += p(couv + rect(x + 100, 130, 70, 7), "tr")
    g += fenetres([(x + 110, 186, 50, 60, 1)], True)
    g += fenetres([(x + 42, 300, 56, 82, 0), (x + 172, 300, 56, 82, 1)], True)
    g += p(rect(x + 4, 442, w - 8, SOL - 442), "sb1")
    vit = rect(x + 22, 486, 150, 116)
    inte = p(rect(x + 22, 520, 150, 4) + rect(x + 22, 562, 150, 4), "io")
    pains = ""
    for k in range(5):
        pains += f"M{x + 30 + k * 28} 520a11 11 0 0 1 22 0z"
    for k in range(4):
        pains += f"M{x + 32 + k * 35} 562q0 -13 14 -13t14 13z"
    bag = "".join(f"M{x + 40 + k * 13} 602l5 -30q4 -4 6 0l-4 30z" for k in range(9))
    inte += p(pains + bag, "ip")
    g += boutique(1, vitrine(1, vit, inte) + p(rect(x + 20, 602, 154, 6), "tr")
                  + p(rect(x + 192, 484, 56, 156), "po1") + vitrine(1, rect(x + 201, 494, 38, 82), "")
                  + p(f"M{x + 236} 590h4v14h-4z", "tr")
                  + reflets(f"M{x + 40} 602l40 -116h16l-40 116z")
                  + store(x + 8, 446, w - 16, 34, 13, "st1") + enseigne(x + 14, 410, w - 28, 32, "BOULANGERIE", "", 21, 4))
    return g + flaque(1, x + 110, 130)


def menuiserie():
    x, w = 290, 310
    # toit d'ardoise à la Mansart, deux lucarnes
    g = p(f"M{x} 312l26 -98h{w - 52}l26 98z", "to")
    g += p(rect(x + 22, 210, w - 44, 7), "to2")
    for lx in (x + 62, x + 186):
        g += p(f"M{lx - 8} 300v-46l34 -26l34 26v46z", "m2") + p(f"M{lx - 14} 256l40 -31l40 31l-5 5l-35 -26l-35 26z", "tr")
        g += fenetres([(lx + 8, 258, 36, 40, 1 if lx < x + 100 else 0)])
    g += p(rect(x, 312, w, SOL - 312), "m2") + p(rect(x - 3, 306, w + 6, 10), "tr")
    g += fenetres([(x + 32, 340, 48, 50, 0), (x + 132, 340, 48, 50, 0), (x + 230, 340, 48, 50, 1)])
    g += p(rect(x + 6, 450, w - 12, SOL - 450), "sb2")
    vit = rect(x + 20, 468, 176, 136)
    pl = "".join(rect(x + 30 + k * 11, 488 + (k * 17) % 34, 7, 116 - (k * 17) % 34) for k in range(6))
    chassis = ("M{0} 604v-92h62v92zM{1} 598h50v-80h-50z".format(x + 112, x + 118) + rect(x + 141, 518, 4, 80) + rect(x + 118, 552, 50, 4))
    scie = f"M{x + 104} 484h52l14 8h-14v6h-52zM{x + 178} 478l10 4l-6 26l-8 -3z"
    inte = p(pl, "ip") + f'<path class="io" fill-rule="evenodd" d="{chassis}"/>' + p(scie, "io")
    g += boutique(2, vitrine(2, vit, inte) + p(rect(x + 106, 468, 4, 136) + rect(x + 18, 604, 180, 6), "tr")
                  + p(rect(x + 214, 466, 74, 174), "po2") + vitrine(2, rect(x + 224, 478, 54, 64), "")
                  + p(rect(x + 224, 556, 54, 70), "sb2") + p(rect(x + 276, 588, 4, 16), "tr")
                  + reflets(f"M{x + 40} 604l46 -136h20l-46 136z")
                  + enseigne(x + 12, 414, w - 24, 36, "MENUISERIE", "", 22, 5))
    return g + flaque(2, x + 120, 140)


def coiffeur():
    x, w = 600, 220
    g = p(rect(x + 26, 150, 30, 60) + rect(x + 22, 144, 38, 9), "to2")
    g += p(rect(x, 204, w, SOL - 204), "m3")
    g += p(rect(x - 5, 192, w + 10, 13), "tr") + p("".join(rect(x + 8 + k * 21, 205, 9, 10) for k in range(10)), "tr")
    g += fenetres([(x + 30, 236, 58, 66, 1), (x + 132, 236, 58, 66, 0), (x + 30, 326, 58, 62, 0), (x + 132, 326, 58, 62, 0)])
    g += p(rect(x + 6, 446, w - 12, SOL - 446), "sb3")
    vit = rect(x + 18, 466, 122, 138)
    inte = p(f"M{x + 36} 500a16 20 0 1 1 32 0a16 20 0 1 1 -32 0zM{x + 90} 500a16 20 0 1 1 32 0a16 20 0 1 1 -32 0z", "ig")
    fauteuil = lambda a: f"M{a} 556h34v-34q0 -6 6 -6v52h-12v20h12v6h-34v-6h12v-20h-18z"
    inte += p(fauteuil(x + 30) + fauteuil(x + 86), "io") + p(f"M{x + 78} 466v18l-14 14h32l-14 -14v-18z", "ip")
    pole = (f'<g transform="translate({x + 200} 470)">' + p(rect(-7, 0, 14, 70), "st0")
            + '<g class="pole">' + p("".join(f"M-7 {k * 14 - 2}l14 -10v7l-14 10z" for k in range(0, 6)), "st1") + '</g>'
            + p(rect(-9, -8, 18, 9) + rect(-9, 69, 18, 9), "tr") + "</g>")
    g += boutique(3, vitrine(3, vit, inte) + p(rect(x + 16, 604, 126, 6), "tr") + p(rect(x + 148, 462, 40, 178), "po3")
                  + vitrine(3, rect(x + 154, 472, 28, 104), "") + reflets(f"M{x + 34} 604l46 -138h16l-46 138z")
                  + pole + enseigne(x + 12, 412, w - 24, 34, "COIFFEUR", "", 21, 4))
    return g + flaque(3, x + 90, 105)


def fleuriste():
    x, w = 820, 240
    g = p(f"M{x - 8} 300L{x + w / 2} 186L{x + w + 8} 300z", "to") + p(f"M{x + 14} 300L{x + w / 2} 206L{x + w - 14} 300z", "m4")
    g += p(rect(x, 298, w, SOL - 298), "m4") + p(rect(x - 4, 294, w + 8, 8), "tr")
    g += f'<circle class="tr2" cx="{x + w / 2}" cy="262" r="19"/><circle class="lu" cx="{x + w / 2}" cy="262" r="14"/>'
    g += p(rect(x + w / 2 - 1.5, 246, 3, 32) + rect(x + w / 2 - 16, 260, 32, 3), "tr2")
    g += fenetres([(x + 36, 324, 58, 66, 1), (x + 146, 324, 58, 66, 1)])
    g += p(rect(x + 6, 446, w - 12, SOL - 446), "sb4")
    vit = rect(x + 90, 484, 128, 116)
    fl = "".join(f'<circle class="{c}" cx="{x + a}" cy="{b}" r="{r}"/>' for a, b, r, c in
                 ((110, 540, 11, "f1"), (130, 530, 13, "f2"), (152, 538, 12, "f3"), (174, 528, 13, "f1"), (196, 540, 11, "f2"), (142, 552, 9, "f1"), (184, 552, 10, "f3")))
    inte = p(f"M{x + 104} 600l-5 -44h28l-5 44zM{x + 140} 600l-6 -44h32l-6 44zM{x + 180} 600l-5 -44h28l-5 44z", "io") + fl
    inte += p(f"M{x + 120} 484v12a12 12 0 0 1 -24 0v0zM{x + 190} 484v10a14 14 0 0 1 -14 14", "ip")
    dehors = p(f"M{x + 86} 640l-7 -34h30l-7 34zM{x + 118} 640l-7 -28h28l-7 28z", "tr2")
    dehors += "".join(f'<circle class="{c}" cx="{x + a}" cy="{b}" r="{r}"/>' for a, b, r, c in
                      ((84, 600, 9, "f1"), (96, 594, 10, "f3"), (106, 602, 8, "f2"), (118, 607, 8, "f2"), (130, 604, 9, "f1"),
                       (198, 604, 10, "f3"), (212, 600, 11, "f1"), (224, 606, 9, "f2")))
    dehors += p(f"M{x + 198} 640l-7 -34h40l-7 34z", "tr2")
    g += boutique(4, vitrine(4, vit, inte) + p(rect(x + 88, 600, 132, 6), "tr") + p(rect(x + 24, 482, 50, 158), "po4")
                  + vitrine(4, rect(x + 32, 492, 34, 88), "") + reflets(f"M{x + 108} 600l38 -116h16l-38 116z")
                  + store(x + 6, 446, w - 12, 32, 12, "st4") + enseigne(x + 12, 410, w - 24, 34, "FLEURISTE", "", 21, 4) + dehors)
    return g + flaque(4, x + 140, 120)


def votre_entreprise():
    """Le commerce du visiteur : celui que la recherche allume."""
    x, w = 1060, 320
    c = x + w / 2
    g = p(f"M{x} {SOL}V236h{w}V{SOL}z", "m5") + briques(x, 236, w, 170)
    # fronton cintré et corniche
    g += p(f"M{c - 92} 236v-18q92 -84 184 0v18z", "m5") + p(f"M{c - 100} 222q100 -96 200 0l-8 6q-92 -82 -184 0z", "tr")
    g += p(rect(x - 7, 230, w + 14, 13), "tr") + p("".join(rect(x + 10 + k * 24, 243, 11, 9) for k in range(13)), "tr")
    g += f'<circle class="tr2" cx="{c}" cy="206" r="17"/><circle class="lu" cx="{c}" cy="206" r="12"/>'
    g += fenetres([(x + 28, 282, 54, 96, 0), (x + w - 82, 282, 54, 96, 0)], True)
    # porte-fenêtre et balcon
    g += fenetres([(c - 40, 274, 36, 112, 1), (c + 4, 274, 36, 112, 1)], True)
    g += p(rect(c - 62, 384, 124, 7), "tr") + p("".join(rect(c - 58 + k * 9.6, 352, 2.4, 32) for k in range(13)) + rect(c - 60, 349, 120, 4), "fr")
    g += p(rect(x + 6, 452, w - 12, SOL - 452), "sb5")
    g1, g2 = rect(x + 20, 478, 104, 124), rect(x + w - 124, 478, 104, 124)
    et = rect(x + 20, 520, 104, 4) + rect(x + 20, 560, 104, 4) + rect(x + w - 124, 560, 104, 4)
    objets = "".join(f"M{x + 30 + k * 23} 520v-{16 + (k * 7) % 12}h13v{16 + (k * 7) % 12}z" for k in range(4))
    objets += "".join(f"M{x + 28 + k * 30} 560a10 {10 + k % 2 * 4} 0 0 1 20 0z" for k in range(3))
    plante = f"M{x + w - 100} 602l-4 -24h26l-4 24zM{x + w - 91} 578q-20 -14 -18 -40q14 8 18 24q0 -26 14 -36q6 22 -4 36q12 -12 22 -10q-4 18 -22 26z"
    suspension = f"M{x + w - 58} 478v18l-13 12h30l-13 -12v-18z"
    inte = p(et, "io") + p(objets + suspension, "ip") + p(plante, "iv")
    porte = p(rect(c - 34, 470, 68, 170), "po5") + vitrine(5, arche(c - 25, 482, 50, 104, 5), p(f"M{c - 25} 586v-40q25 -10 50 0v40z", "io"))
    porte += p(rect(c + 20, 596, 4, 20), "tr") + p(rect(c - 40, 634, 80, 8), "tr")
    amp = "".join(f'<circle cx="{f(x + 22 + k * (w - 44) / 12)}" cy="{f(406 if k % 2 else 404)}" r="3.6"/>' for k in range(13))
    g += boutique(5, vitrine(5, g1 + g2, inte) + p(rect(x + 18, 602, 108, 6) + rect(x + w - 126, 602, 108, 6), "tr") + porte
                  + reflets(f"M{x + 32} 602l42 -124h16l-42 124zM{x + w - 112} 602l42 -124h16l-42 124z")
                  + store(x + 6, 452, w - 12, 30, 15, "st5")
                  + '<g class="ens moi">' + p(rect(x + 10, 408, w - 20, 44), "enf") + p(rect(x + 10, 452, w - 20, 4), "tr")
                  + f'<text class="ent nom" x="{f(c)}" y="439" font-size="29" data-max="{w - 44}">Votre entreprise</text></g>'
                  + f'<g class="amp">{amp}</g>')
    return g + flaque(5, c, 190)


def garage():
    x, w = 1380, 340
    g = p(f"M{x} {SOL}V382h{w}V{SOL}z", "m6") + p(rect(x - 3, 374, w + 6, 11), "tr") + p(rect(x + 236, 340, 64, 36), "to2") + p(rect(x + 244, 346, 48, 24), "vi")
    grille = rect(x + 22, 458, 220, 182)
    voiture = (f"M{x + 38} 622v-26q2 -12 18 -14l16 -26q4 -7 14 -7h70q9 0 14 7l18 25q34 3 38 16v25z")
    vitres = f"M{x + 78} 580l11 -19q2 -3 7 -3h24v22zM{x + 128} 580v-22h26q5 0 8 4l12 18z"
    roues = f'<circle class="ir" cx="{x + 76}" cy="624" r="16"/><circle class="ir" cx="{x + 190}" cy="624" r="16"/>'
    outils = "".join(rect(x + 40 + k * 17, 474, 5, 20 + (k * 11) % 16) for k in range(7))
    inte = p(outils, "io") + p(voiture, "iv2") + p(vitres, "ig") + roues
    lames = p("".join(rect(x + 22, 458 + k * 9, 220, 1.6) for k in range(5)), "tr")
    g += boutique(6, vitrine(6, grille, inte) + p(rect(x + 14, 450, 236, 9) + rect(x + 14, 458, 8, 182) + rect(x + 242, 458, 8, 182), "tr")
                  + '<g class="rideau">' + p(rect(x + 22, 458, 220, 44), "sb6") + lames + "</g>"
                  + p(rect(x + 266, 484, 56, 156), "po6") + vitrine(6, rect(x + 274, 494, 40, 60), "") + p(rect(x + 312, 580, 4, 14), "tr")
                  + enseigne(x + 14, 404, w - 28, 38, "GARAGE", "", 25, 9))
    return g + flaque(6, x + 132, 165)


def comptable():
    x, w = 1720, 250
    g = p(f"M{x} 262l20 -76h{w - 40}l20 76z", "to") + p(rect(x + 16, 182, w - 32, 7), "to2")
    g += p(rect(x + 176, 142, 26, 50) + rect(x + 172, 136, 34, 8), "to2")
    lx = x + 96
    g += p(f"M{lx - 6} 254v-34q29 -28 58 0v34z", "m7") + fenetres([(lx + 6, 222, 34, 32, 0)], True)
    g += p(rect(x, 262, w, SOL - 262), "m7") + p(rect(x - 5, 254, w + 10, 11), "tr")
    g += fenetres([(x + 28, 292, 48, 88, 1), (x + 101, 292, 48, 88, 0), (x + 174, 292, 48, 88, 0)])
    g += p(rect(x + 6, 446, w - 12, SOL - 446), "sb7")
    vit = rect(x + 22, 468, 134, 134)
    inte = p(rect(x + 30, 482, 40, 4) + "".join(rect(x + 32 + k * 6, 460 + 4 + (k % 3), 4, 18 - k % 3) for k in range(6)), "io")
    inte += p(f"M{x + 34} 570h110v6h-6v26h-6v-26h-86v26h-6v-26h-6z", "io")
    inte += p(f"M{x + 58} 570v-3h10v-22l22 -16l3 4l-20 15v19h10v3zM{x + 84} 524l14 -8l12 18l-22 6z", "ip")
    inte += p(f"M{x + 104} 570v-30h36v30zM{x + 108} 566h28v-22h-28z", "ig")
    g += boutique(7, vitrine(7, vit, inte) + p(rect(x + 20, 602, 138, 6), "tr") + p(rect(x + 176, 466, 52, 174), "po7")
                  + vitrine(7, rect(x + 184, 476, 36, 70), "") + p(rect(x + 184, 560, 36, 66), "sb7") + p(rect(x + 220, 584, 4, 14), "tr")
                  + reflets(f"M{x + 40} 602l46 -134h16l-46 134z")
                  + enseigne(x + 12, 410, w - 24, 36, "COMPTABLE", "", 21, 4))
    return g + flaque(7, x + 90, 115)


def brasserie():
    x, w = 1970, 450
    g = p(f"M{x - 6} 300l34 -108h{w - 44}l34 108z", "to")
    for lx in (x + 66, x + 196, x + 326):
        g += p(f"M{lx - 8} 290v-44l32 -26l32 26v44z", "m8") + p(f"M{lx - 14} 248l38 -31l38 31l-5 5l-33 -26l-33 26z", "tr")
        g += fenetres([(lx + 6, 250, 36, 38, 1 if lx != x + 196 else 0)])
    g += p(rect(x, 300, w, SOL - 300), "m8") + p(rect(x - 4, 294, w + 8, 9), "tr") + briques(x, 303, w, 100)
    g += fenetres([(x + 40, 322, 52, 62, 0), (x + 146, 322, 52, 62, 1), (x + 252, 322, 52, 62, 1), (x + 358, 322, 52, 62, 0)], True)
    g += p(rect(x + 6, 448, w - 12, SOL - 448), "sb8")
    vit = arche(x + 24, 476, 128, 126, 6) + arche(x + 236, 476, 128, 126, 6)
    lampes = "".join(f"M{x + a} 474v14l-12 11h28l-12 -11v-14z" for a in (56, 116, 268, 330))
    gens = "".join(f"M{x + a - 13} 602v-24q0 -14 9 -16a9 10 0 1 1 8 0q9 2 9 16v24z" for a in (66, 112, 278, 324))
    inte = p(lampes, "ip") + p(gens, "io") + p(rect(x + 24, 584, 128, 4) + rect(x + 236, 584, 128, 4), "ib")
    amp = "".join(f'<circle cx="{f(x + 14 + k * 16.4)}" cy="{f(462 + 9 * (1 - abs((k % 7) - 3) / 3))}" r="3.2"/>' for k in range(27))
    table = lambda a: f"M{a} 640l3 -6v-32h-18v-5h40v5h-18v32l3 6zM{a - 34} 640v-22h-3v-28h4v24h20v26h-4v-22h-13v22zM{a + 44} 640v-22h3v-28h-4v24h-20v26h4v-22h13v22z"
    g += boutique(8, vitrine(8, vit, inte) + p(rect(x + 22, 602, 132, 6) + rect(x + 234, 602, 132, 6), "tr")
                  + p(rect(x + 168, 470, 52, 170), "po8") + vitrine(8, rect(x + 176, 480, 36, 96), "")
                  + reflets(f"M{x + 44} 602l42 -126h16l-42 126zM{x + 256} 602l42 -126h16l-42 126z")
                  + enseigne(x + 14, 408, w - 28, 38, "BRASSERIE", "", 25, 8) + f'<g class="amp">{amp}</g>'
                  + p(table(x + 300) + table(x + 80), "tr2"))
    return g + flaque(8, x + 190, 210)


def reverbere(x):
    return (p(rect(x - 3, 392, 6, 250) + rect(x - 9, 628, 18, 14) + f"M{x - 3} 408h-20q-4 0 -4 -4v-6h4v4h20z", "mo")
            + p(f"M{x - 14} 356h28l-5 36h-18zM{x - 9} 346h18l5 10h-28z", "mo") + p(f"M{x - 10} 359h20l-4 29h-12z", "lu"))


def velo(x):
    return (f'<g class="vel"><circle cx="{x}" cy="622" r="19"/><circle cx="{x + 58}" cy="622" r="19"/>'
            f'<path d="M{x} 622l16 -30h28l14 30M{x + 16} 592l10 30l18 -30M{x + 26} 622h-26M{x + 12} 586h10M{x + 44} 592l-4 -12h12"/></g>')


def boule(x):
    """Petit laurier en pot."""
    return (p(rect(x - 2.5, 580, 5, 34), "mo") + f'<circle class="ve" cx="{x}" cy="562" r="21"/><circle class="ve2" cx="{x - 6}" cy="556" r="12"/>'
            + p(f"M{x - 15} 610h30l-4 32h-22z", "pot"))


def passant(x, cls):
    """Silhouette de dos qui marche, téléphone à la main."""
    return (f'<g class="pas {cls}"><g transform="translate({x} 0)">'
            '<g class="jb"><path class="si" d="M-7 590h9l3 26l-1 28h9v5h-17l1 -33z"/></g>'
            '<g class="jb j2"><path class="si" d="M-4 590h10l-2 28l-3 26h8v5h-16l1 -31z"/></g>'
            '<path class="si2" d="M-13 598q-3 -46 5 -58q8 -7 17 0q9 14 6 58z"/>'
            '<path class="si" d="M-6 541q7 -6 14 0l-2 6h-10z"/><circle class="pe" cx="2" cy="528" r="9.5"/>'
            '<path class="si" d="M-8 529q-2 -14 10 -14q12 0 11 11q-6 -5 -13 -3q-5 1 -8 6z"/>'
            '<path class="si2" d="M8 548q8 6 9 20l10 -5l3 5l-15 9q-10 -8 -11 -22z"/>'
            '<path class="tel" d="M26 554l7 -2l3 12l-7 2z"/></g></g>')


FACADES = (lambda: maison(-556, "m6", "sb6", "po1"), maison, plombier, boulangerie, menuiserie, coiffeur, fleuriste, votre_entreprise, garage, comptable, brasserie)


def rue(ids=False):
    """La rue complète, à placer dans un <svg viewBox="-360 0 2780 760">."""
    defs = ('<defs><pattern id="pb" width="28" height="14" patternUnits="userSpaceOnUse">'
            '<path d="M0 6.4h28M0 13.4h28M7 0v6.4M21 6.4v7" stroke="var(--jo,#000)" stroke-opacity=".28" stroke-width="1.1" fill="none"/></pattern>'
            '<linearGradient id="gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--v1,#fff0bf)"/><stop offset="1" stop-color="var(--v2,#ffb14f)"/></linearGradient>'
            '<radialGradient id="gf"><stop offset="0" stop-color="var(--v3,#ffc46b)" stop-opacity=".75"/><stop offset="1" stop-color="var(--v3,#ffc46b)" stop-opacity="0"/></radialGradient></defs>')
    sol = p(rect(-640, SOL, 3440, 52), "tro") + p(rect(-640, 690, 3440, 6), "bor") + p(rect(-640, 696, 3440, 80), "rou")
    joints = p("".join(rect(-640 + k * 86, SOL, 1.6, 50) for k in range(40)) + rect(-640, 664, 3440, 1.6), "joi")
    facades = "".join('<g id="b5" class="rue">' + fn() + "</g>" if ids and fn is votre_entreprise else fn() for fn in FACADES)
    # les flaques de lumière se posent sur le trottoir, sous les façades
    flaques = "".join(re.findall(r'<ellipse class="fl[^>]*/>', facades))
    facades = re.sub(r'<ellipse class="fl[^>]*/>', "", facades)
    devant = (reverbere(24) + reverbere(612) + reverbere(1046) + reverbere(1962) + boule(1398) + boule(1690) + boule(-52) + velo(476) + boule(2300))
    tout = sol + joints + flaques + facades + devant
    return defs + (f'<g id="rue" class="rue">{tout}</g>' if ids else tout)


# point d'accroche de l'épingle au-dessus de chaque commerce (x, y)
EPINGLES = {9: (-75, 150), 1: (155, 118), 2: (445, 200), 3: (710, 134), 4: (940, 176), 5: (1220, 156), 6: (1550, 330), 7: (1845, 128), 8: (2195, 182)}


def epingle():
    return ('<g class="pin" transform="translate(1220 156)"><g class="pin-c"><path class="pin-g" d="M0 0C-9 -22 -34 -34 -34 -62a34 34 0 0 1 68 0C34 -34 9 -22 0 0z"/>'
            '<circle class="pin-o" cx="0" cy="-62" r="13"/></g></g>')


def nuages():
    """Trois nuages bas, éclairés par le couchant."""
    formes = ("M0 40q30 -22 78 -18q34 -26 84 -8q46 -14 74 10q46 0 64 16z", "M0 34q40 -20 92 -14q50 -22 96 -4q60 -4 92 18z", "M0 30q34 -20 70 -14q40 -18 78 0q34 0 52 14z")
    return "".join(f'<svg class="nu nu{i}" viewBox="0 0 310 42" aria-hidden="true"><path d="{d}"/></svg>' for i, d in enumerate(formes, 1))


def fichier():
    """La rue en image autonome, pour le haut des pages intérieures (couleurs et lettres comprises)."""
    lettres = json.loads((pathlib.Path(__file__).parent / "enseignes.json").read_text())

    def trace(m):
        x, y, t, esp, mot = float(m[1]), float(m[2]), float(m[3]), float(m[4] or 0), m[5]
        k = t / 1000
        larg = sum(lettres[c][0] * k + esp for c in mot) - esp
        cx, out = x - larg / 2, ""
        for c in mot:
            if lettres[c][1]:
                out += f'<path transform="translate({f(cx)} {f(y)}) scale({k:.4f})" d="{lettres[c][1]}"/>'
            cx += lettres[c][0] * k + esp
        return f'<g class="ent">{out}</g>'

    corps = rue().replace('class="ent nom"', 'class="ent"').replace(' data-max="276"', "")
    corps = re.sub(r'<text class="ent" x="(-?[\d.]+)" y="([\d.-]+)" font-size="([\d.]+)"(?: letter-spacing="([\d.]+)")?>([^<]+)</text>', trace, corps)
    assert "<text" not in corps
    css = (pathlib.Path(__file__).parent / "rue.css").read_text()
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-680 0 3800 760"><style>' + re.sub(r"\s*\n\s*", "", css)
            + '</style><g class="rue soir" style="--l1:1;--l3:1;--l4:1;--l5:1;--l7:1;--l8:1">' + horizon() + '<use href="#r" x="-2980"/><use href="#r" x="2980"/><g id="r" class="rue">' + corps + "</g></g></svg>")


def horizon():
    """Collines, clocher et toits lointains, derrière la rue."""
    c1 = "M-400 760V470q160 -70 330 -48t300 -30q190 -60 380 -10t360 -26q170 -48 330 4t340 -20q180 -52 360 6t400 -14q200 -30 400 30V760z"
    c2 = "M-400 760V540q120 -30 240 -20t260 -36q200 -40 380 6t380 -22q160 -30 340 10t360 -10q200 -40 380 10t460 -20q160 -20 380 20V760z"
    eglise = "M1500 470V352l22 -96l22 96v34h92l14 30v54zM1520 256v-22h-7v-4h7v-9h4v9h7v4h-7v22z"
    maisons = "".join(f"M{x} 520v-{h}l{w / 2} -{r}l{w / 2} {r}v{h}z" for x, h, w, r in
                      ((-60, 60, 80, 30), (330, 78, 70, 32), (640, 66, 90, 36), (880, 84, 70, 30), (1400, 70, 84, 32), (1660, 88, 76, 34), (1730, 62, 90, 30), (2380, 80, 90, 34)))
    lum = "".join(rect(x, y, 6, 8) for x, y in ((352, 452), (372, 466), (668, 470), (690, 470), (904, 452), (1424, 466), (1444, 480), (1560, 420), (1600, 420), (1686, 448), (1706, 462), (1764, 474)))
    return p(c1, "h1") + p(c2, "h2") + p(eglise + maisons, "h3") + p(lum, "hl")


if __name__ == "__main__":
    print(len(rue()), len(horizon()))
