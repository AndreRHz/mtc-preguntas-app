"""Genera los iconos de la app (PWA e iPhone) a partir del rombo de favicon.svg.

Dibujo propio: rombo amarillo con la "A", sin logos del MTC.
Salida en app/public/: icono-192.png, icono-512.png, icono-maskable-512.png
y apple-touch-icon.png (180, con fondo: iPhone no usa transparencia).

Uso: python scripts/6_iconos.py   (necesita Playwright con Chromium)
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / 'app' / 'public'
AMARILLO, TINTA = '#ffc20e', '#16181a'


def rombo(escala):
    """El rombo del favicon (viewBox 64), centrado y a `escala` del lado."""
    return (f'<g transform="translate(32 32) scale({escala}) translate(-32 -32)">'
            f'<rect x="10" y="10" width="44" height="44" rx="6" transform="rotate(45 32 32)" '
            f'fill="{AMARILLO}" stroke="{TINTA}" stroke-width="4"/>'
            f'<text x="32" y="41" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" '
            f'font-size="24" fill="{TINTA}">A</text></g>')


def svg(fondo, escala):
    capa = f'<rect width="64" height="64" fill="{fondo}"/>' if fondo else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{capa}{rombo(escala)}</svg>'


ICONOS = [
    ('icono-192.png', 192, svg(None, 1.0)),
    ('icono-512.png', 512, svg(None, 1.0)),
    # Maskable: el sistema recorta hasta un círculo del 80 %; el rombo queda dentro.
    ('icono-maskable-512.png', 512, svg(TINTA, 0.72)),
    ('apple-touch-icon.png', 180, svg(TINTA, 0.86)),
]

with sync_playwright() as p:
    nav = p.chromium.launch()
    for nombre, lado, dibujo in ICONOS:
        pag = nav.new_page(viewport={'width': lado, 'height': lado})
        pag.set_content(f'<style>html,body{{margin:0;background:transparent}}svg{{display:block;width:{lado}px;height:{lado}px}}</style>{dibujo}')
        pag.screenshot(path=str(SALIDA / nombre), omit_background=True)
        pag.close()
        print('Listo', nombre)
    nav.close()
