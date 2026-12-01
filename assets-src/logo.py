"""Logo da ÈKÓ Aesthetics em vetor, redesenhado a partir do logo real (foto do Fresha e capas dos destaques).
Letras do ÈKÓ: Gilda Display (OFL) em curvas, engrossadas com contorno da mesma cor, como no original.
Acentos: desenhados à mão, traços longos e finos em diagonal (o grave no E, o agudo no O).
"AESTHETICS": Lexend Zetta Light (OFL) em curvas, alinhado à direita do O.
Uso: from logo import marca, selo, academia, linha  ->  string <svg>."""
import re, pathlib, functools
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

F = pathlib.Path(__file__).resolve().parent / "fontes-logo"


@functools.lru_cache(None)
def fonte(nome):
    return TTFont(str(F / nome))


def r1(s):
    return re.sub(r"-?\d+\.\d+", lambda m: ("%.1f" % float(m.group())).rstrip("0").rstrip("."), s)


def texto(nome, txt, x, base, alt, track=0):
    """desenha `txt` começando em x, linha de base `base`, altura de maiúscula `alt`. Devolve (d, largura)."""
    f = fonte(nome); cap = f["OS/2"].sCapHeight or 700; s = alt / cap
    gs = f.getGlyphSet(); cm = f.getBestCmap(); d = ""; x0 = x
    for i, c in enumerate(txt):
        g = gs[cm[ord(c)]]
        pen = SVGPathPen(gs); g.draw(TransformPen(pen, (s, 0, 0, -s, x, base)))
        d += pen.getCommands(); x += g.width * s + (track if i < len(txt) - 1 else 0)
    return r1(d), x - x0


def largura(nome, txt, alt, track=0):
    return texto(nome, txt, 0, 0, alt, track)[1]


def caixa(nome, ch, alt):
    f = fonte(nome); cap = f["OS/2"].sCapHeight or 700; s = alt / cap
    gs = f.getGlyphSet(); bp = BoundsPen(gs); gs[f.getBestCmap()[ord(ch)]].draw(bp)
    x0, y0, x1, y1 = bp.bounds
    return x0 * s, x1 * s, gs[f.getBestCmap()[ord(ch)]].width * s


GILDA, LEXEND = "GildaDisplay-Regular.ttf", "LexendZetta-Light.ttf"
CAP = 300          # altura das maiúsculas do ÈKÓ
BASE = 380         # linha de base
TRACK = 6
PESO = 7           # contorno extra (o original é mais encorpado que a Gilda)


def acento(hx, hy, tx, ty, r=11.5):
    """acento em gota: cabeça redonda (hx,hy) afinando até a ponta (tx,ty), como no logo original"""
    import math
    vx, vy = tx - hx, ty - hy; L = math.hypot(vx, vy); nx, ny = -vy / L, vx / L
    ax, ay = hx + nx * r, hy + ny * r; bx, by = hx - nx * r, hy - ny * r
    p1, p2 = (tx + nx * 1.4, ty + ny * 1.4), (tx - nx * 1.4, ty - ny * 1.4)
    pts = [(ax, ay), p1, p2, (bx, by)]
    area = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
    sw = 1 if area > 0 else 0
    tri = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    circ = f"M{hx-r:.1f} {hy:.1f}A{r} {r} 0 1 {sw} {hx+r:.1f} {hy:.1f}A{r} {r} 0 1 {sw} {hx-r:.1f} {hy:.1f}Z"
    return tri + circ


def partes():
    """devolve (d_letras, d_acentos, d_aesthetics, largura_total, altura_total)"""
    x = 0; d = ""; pos = {}
    for ch in "EKO":
        x0, x1, w = caixa(GILDA, ch, CAP)
        dd, _ = texto(GILDA, ch, x, BASE, CAP)
        d += dd; pos[ch] = (x + x0, x + x1); x += w + TRACK
    wtot = pos["O"][1]
    # acentos: o grave sobre o meio-esquerdo do E, o agudo sobre o meio-direito do O
    e0, e1 = pos["E"]; o0, o1 = pos["O"]
    topo = BASE - CAP
    ac = (acento(e0 + (e1 - e0) * .24, topo - 122, e0 + (e1 - e0) * .52, topo - 28)
          + acento(o0 + (o1 - o0) * .76, topo - 122, o0 + (o1 - o0) * .55, topo - 28))
    # AESTHETICS alinhado à direita do O, embaixo
    alt2 = 28; tr = 3.5
    wl = largura(LEXEND, "AESTHETICS", alt2, tr)
    da, _ = texto(LEXEND, "AESTHETICS", wtot - wl, BASE + 26 + alt2, alt2, tr)
    return d, ac, da, wtot, BASE + 26 + alt2


def marca(cor="#fff", aria=True, titulo="ÈKÓ Aesthetics"):
    d, ac, da, w, h = partes()
    a = ' aria-hidden="true"' if aria else f' role="img" aria-label="{titulo}"'
    pad = 14
    return (f'<svg viewBox="{-pad} {BASE-CAP-142} {w+2*pad:.0f} {h-(BASE-CAP-142)+pad:.0f}"{a}>'
            f'<path style="fill:{cor};stroke:{cor};stroke-width:{PESO};stroke-linejoin:round" d="{d}"/>'
            f'<path style="fill:{cor}" d="{ac}"/><path style="fill:{cor}" d="{da}"/></svg>')


def selo(cor="#fff", fundo=None, aria=True):
    """só o ÈKÓ (avatar, capas de destaque, favicon)"""
    d, ac, da, w, h = partes()
    a = ' aria-hidden="true"' if aria else ' role="img" aria-label="ÈKÓ"'
    top = BASE - CAP - 142; alt = CAP + 154
    lado = max(w, alt) + 120; ox = (lado - w) / 2; oy = (lado - alt) / 2 - top
    bg = f'<rect width="{lado:.0f}" height="{lado:.0f}" style="fill:{fundo}"/>' if fundo else ""
    return (f'<svg viewBox="0 0 {lado:.0f} {lado:.0f}"{a}>{bg}<g transform="translate({ox:.1f} {oy:.1f})">'
            f'<path style="fill:{cor};stroke:{cor};stroke-width:{PESO};stroke-linejoin:round" d="{d}"/>'
            f'<path style="fill:{cor}" d="{ac}"/></g></svg>')


def letras_d():
    """paths soltos para animar (E, K, O, acentos, AESTHETICS)"""
    return partes()


def academia(cor="#0B0B0B", aria=True):
    """ÈKÓ + BROW ACADEMY entre dois fios (como no pôster da academia)"""
    d, ac, da, w, h = partes()
    a = ' aria-hidden="true"' if aria else ' role="img" aria-label="ÈKÓ Brow Academy"'
    alt2 = 30; tr = 16
    wl = largura(LEXEND, "BROW ACADEMY", alt2, tr)
    xb = (w - wl) / 2; yb = BASE + 40 + alt2
    db, _ = texto(LEXEND, "BROW ACADEMY", xb, yb, alt2, tr)
    fio = (f'<path style="fill:none;stroke:{cor};stroke-width:4" d="M{-60} {yb-alt2/2:.0f}H{xb-26:.0f}'
           f'M{xb+wl+26:.0f} {yb-alt2/2:.0f}H{w+60:.0f}"/>')
    top = BASE - CAP - 142
    return (f'<svg viewBox="-70 {top} {w+140:.0f} {yb-top+16:.0f}"{a}>'
            f'<path style="fill:{cor};stroke:{cor};stroke-width:{PESO};stroke-linejoin:round" d="{d}"/>'
            f'<path style="fill:{cor}" d="{ac}"/><path style="fill:{cor}" d="{db}"/>{fio}</svg>')


if __name__ == "__main__":
    import sys
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    (out / "logo-marca.svg").write_text(marca().replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    (out / "logo-selo.svg").write_text(selo(fundo="#0B0B0B").replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    (out / "logo-academia.svg").write_text(academia().replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    print("ok")


def intro(cor="#fff"):
    """logo em partes separadas para a abertura: E, K, O, acentos, AESTHETICS (cada filho sobe em sequência)"""
    x = 0; ds = []; pos = {}
    for ch in "EKO":
        x0, x1, w = caixa(GILDA, ch, CAP)
        dd, _ = texto(GILDA, ch, x, BASE, CAP)
        ds.append(dd); pos[ch] = (x + x0, x + x1); x += w + TRACK
    _, ac, da, wtot, h = partes()
    st = f"fill:{cor};stroke:{cor};stroke-width:{PESO};stroke-linejoin:round"
    pad = 14
    kids = "".join(f'<path style="{st}" d="{d}"/>' for d in ds)
    return (f'<svg viewBox="{-pad} {BASE-CAP-142} {wtot+2*pad:.0f} {h-(BASE-CAP-142)+pad:.0f}" aria-hidden="true">'
            f'{kids}<path class="in-ac" style="fill:{cor}" d="{ac}"/><path style="fill:{cor}" d="{da}"/></svg>')
