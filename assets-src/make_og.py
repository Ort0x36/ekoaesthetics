"""Gera ../og-image.jpg (1200x630), a prévia do link no WhatsApp. Uso: python3 assets-src/make_og.py
Logo grande, o que é, foto real (Abiola com o espelho ÈKÓ) e dois selos verdadeiros (Fresha 5.0 com 208, academia AIT)."""
import pathlib, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; IMG = (HERE.parent / "img").as_uri()
sys.path.insert(0, str(HERE))
from logo import marca  # noqa: E402

HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Brygada+1918:ital,wght@0,600;1,500&family=Funnel+Sans:wght@500;600&display=swap" rel="stylesheet">
<style>*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1200px;height:630px;overflow:hidden;background:#0B0B0B;color:#fff;font-family:"Funnel Sans",sans-serif;position:relative}}
.f{{position:absolute;right:0;top:0;width:560px;height:630px;clip-path:path("M0 120C110 50 260 8 380 8 470 8 530 30 560 50V630H0Z")}}
.f img{{width:100%;height:100%;object-fit:cover;object-position:62% 30%}}
.t{{position:absolute;left:64px;top:62px;width:560px}}
.t svg{{width:330px;height:auto}}
h1{{font:600 54px/1.04 "Brygada 1918",serif;margin:34px 0 0}}
h1 em{{font-style:italic;font-weight:500;color:#FC66C2}}
p{{font-size:25px;color:#D9D0CD;margin-top:16px}}
.s{{display:flex;gap:12px;margin-top:30px}}
.s span{{background:#B80A4C;border-radius:999px;padding:10px 18px;font-weight:600;font-size:20px}}
.s span+span{{background:#fff;color:#0B0B0B}}
</style></head><body>
<div class="f"><img src="{IMG}/abiola-espelho.jpg"></div>
<div class="t">{marca("#fff")}
<h1>Brow goals? <em>Let's make them happen.</em></h1>
<p>Microblading, ombre &amp; combo brows on O'Connell Street, Dublin 1</p>
<div class="s"><span>5.0 · 208 reviews on Fresha</span><span>AIT accredited academy</span></div></div>
</body></html>"""
tmp = HERE / "og-image.html"; tmp.write_text(HTML, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.goto(tmp.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    pg.screenshot(path=str(HERE.parent / "og-image.jpg"), type="jpeg", quality=86); b.close()
tmp.unlink()
kb = (HERE.parent / "og-image.jpg").stat().st_size // 1024
print("og-image.jpg", kb, "KB", "(ATENÇÃO: acima de 300 KB)" if kb > 300 else "")
