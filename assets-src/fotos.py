"""Recorta as fotos do Instagram da ÈKÓ (docs/ig) para site/img. Só na prévia.
Regras: sem texto do post no recorte, sem rosto inteiro nas fotos de antes/depois (só a região da sobrancelha),
JPG progressivo q84. Uso: python3 assets-src/fotos.py (dentro de site/)."""
import pathlib
from PIL import Image, ImageEnhance

HERE = pathlib.Path(__file__).resolve().parent; SITE = HERE.parent
IG = SITE.parent / "docs" / "ig"; HD = SITE.parent / "docs" / "ig-hd"
OUT = SITE / "img"; OUT.mkdir(exist_ok=True)


def src(n):
    """usa o quadro HD do reel (docs/ig-hd/NN.jpg, 640x1136 ou maior) quando existir; senão a miniatura 360x640"""
    for p in (HD / f"{n}.jpg", IG / f"{n}-hd.jpg", IG / f"{n}.jpg"):
        if p.exists():
            return Image.open(p).convert("RGB")


def salva(im, nome, largura=None):
    if largura and im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    im.save(OUT / nome, "JPEG", quality=84, progressive=True, optimize=True)
    print(nome, im.size)


def rel(im, box):
    """recorte em frações (x0, y0, x1, y1) para funcionar com a miniatura e com o quadro HD"""
    w, h = im.size
    return im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))


# topo: Abiola com o espelho ÈKÓ (pôster da turnê, sem o título e sem as faixas rosa)
salva(Image.open(IG / "03-hd.jpg").convert("RGB").crop((0, 105, 800, 720)), "abiola-espelho.jpg", 1100)
# academia: pôster "Brow Courses Now Live!", só a parte da foto (rosto coberto pelo jornal)
salva(Image.open(IG / "01-hd.jpg").convert("RGB").crop((0, 90, 530, 1200)), "academia-jornal.jpg", 700)

# healed brows: só a faixa da sobrancelha e do olho
CORTES = {
    "04": ("healed-28nov.jpg", (0.10, 0.37, 0.98, 0.57)),    # healed brows, 28/11
    "07": ("healed-touchup.jpg", (0.22, 0.30, 1.00, 0.53)),  # healed, depois do retoque de 6-8 semanas, 21/11
    "08": ("ombre-20nov.jpg", (0.00, 0.39, 1.00, 0.62)),     # ombre brows, 20/11
    "12": ("ombre-16nov.jpg", (0.00, 0.20, 1.00, 0.66)),     # "wake up to flawless brows", ombre 16/11
}
for n, (nome, box) in CORTES.items():
    salva(rel(src(n), box), nome, 900)

# estúdio: Abiola trabalhando (reel de Natal) e o corredor do estúdio, sem as frases do post
salva(rel(src("11"), (0.02, 0.30, 0.98, 0.93)), "estudio-trabalho.jpg", 800)
salva(rel(src("10"), (0.00, 0.33, 1.00, 1.00)), "estudio-sala.jpg", 800)
