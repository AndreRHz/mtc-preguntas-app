"""Genera la imagen que se ve al compartir la app (Open Graph), de 1200 x 630.

Dibujo propio: el rombo de los iconos, el nombre y una frase, con la fuente de la
app (Overpass). Sin logos ni colores del MTC.
Salida: app/public/compartir.png

Uso: python scripts/7_imagen_compartir.py   (necesita Playwright con Chromium)
"""
import base64
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / 'app' / 'public' / 'compartir.png'
FUENTES = RAIZ / 'app' / 'node_modules' / '@fontsource' / 'overpass' / 'files'
AMARILLO, TINTA, GRIS = '#ffc20e', '#16181a', '#b4b8bb'


def fuente(peso):
    datos = base64.b64encode((FUENTES / f'overpass-latin-{peso}-normal.woff2').read_bytes()).decode()
    return (f"@font-face {{ font-family: Overpass; font-weight: {peso}; "
            f"src: url(data:font/woff2;base64,{datos}) format('woff2'); }}")


ROMBO = (f'<svg viewBox="0 0 64 64" width="330" height="330" style="flex: none">'
         f'<rect x="10" y="10" width="44" height="44" rx="6" transform="rotate(45 32 32)" '
         f'fill="{AMARILLO}" stroke="{TINTA}" stroke-width="4"/>'
         f'<text x="32" y="41" text-anchor="middle" font-family="Overpass" font-weight="800" '
         f'font-size="24" fill="{TINTA}">A</text></svg>')

HTML = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
{fuente(400)}
{fuente(800)}
html, body {{ margin: 0; }}
body {{ width: 1200px; height: 630px; background: {TINTA}; color: #f3f3ef; font-family: Overpass;
  display: flex; align-items: center; gap: 48px; padding: 0 70px; box-sizing: border-box;
  border-bottom: 18px solid {AMARILLO}; }}
h1 {{ margin: 0; font-size: 76px; line-height: 1.02; font-weight: 800; color: {AMARILLO}; }}
p {{ margin: 22px 0 0; font-size: 34px; line-height: 1.3; }}
.pie {{ margin-top: 30px; font-size: 24px; color: {GRIS}; }}
.punto {{ margin: 0 0.45em; }}  /* en Overpass el punto queda pegado: margen propio, como en la app */
</style></head><body>
{ROMBO}
<div>
  <h1>Practica tu<br>balotario A-I</h1>
  <p>Las 200 preguntas del examen de manejo.<br>Si fallas, ves la regla completa.</p>
  <p class="pie">Gratis<span class="punto">·</span>Sin cuenta<span class="punto">·</span>También sin internet<br>Proyecto independiente: no es una página del MTC.</p>
</div>
</body></html>"""

with sync_playwright() as p:
    nav = p.chromium.launch()
    pag = nav.new_page(viewport={'width': 1200, 'height': 630})
    pag.set_content(HTML)
    pag.evaluate('document.fonts.ready')
    assert pag.evaluate("document.fonts.check('800 76px Overpass')"), 'no cargó Overpass'
    pag.screenshot(path=str(SALIDA))
    nav.close()
print('Listo', SALIDA.relative_to(RAIZ))
