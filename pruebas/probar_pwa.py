"""Prueba la copia del avance, el uso sin internet, el aviso de versión nueva y la
app servida desde una subcarpeta (como usuario.github.io/mtc-preguntas-app/).

Sirve una copia de app/dist en http://localhost:4300/mtc-preguntas-app/ con un
servidor propio, así puede simular una versión nueva cambiando los archivos.

Uso:
  cd app && npm run build && cd ..
  python pruebas/probar_pwa.py [--dev URL]
  --dev URL: comprueba además que en "npm run dev" no se registra el service worker.
"""
import json
import re
import shutil
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

from comun import abrir_temas

RAIZ = Path(__file__).resolve().parents[1]
DIST = RAIZ / 'app' / 'dist'
SUB = 'mtc-preguntas-app'
PUERTO = 4300
URL = f'http://localhost:{PUERTO}/{SUB}/'
AV, SIM, DESHACER = 'balotario-a1-avance', 'balotario-a1-simulacro', 'balotario-a1-deshacer'
leer = lambda p: json.load(open(p, encoding='utf-8'))
Q = {p['n']: p for p in leer(RAIZ / 'datos/preguntas.json')}
CLAVE = {n: 'abcd'.index(p['clave']) for n, p in Q.items()}
CAPTURAS = Path(tempfile.mkdtemp())
SERVIDO = Path(tempfile.mkdtemp())
DEV = sys.argv[sys.argv.index('--dev') + 1] if '--dev' in sys.argv else None


# ---------- Servidor de la subcarpeta ----------

class Archivos(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.css': 'text/css',
                      '.svg': 'image/svg+xml', '.webmanifest': 'application/manifest+json',
                      '.woff2': 'font/woff2', '.woff': 'font/woff', '.json': 'application/json'}

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def log_message(self, *a):
        pass


def publicar():
    """Copia app/dist a la subcarpeta servida (versión original)."""
    destino = SERVIDO / SUB
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(DIST, destino)


def version_nueva():
    """Simula una versión nueva: cambia el título de index.html y su revisión en sw.js."""
    html = SERVIDO / SUB / 'index.html'
    texto, cambios = re.subn(r'<title>(.*?)</title>', r'<title>\1 (nueva)</title>', html.read_text(encoding='utf-8'))
    assert cambios == 1, 'no encontré el título en index.html'
    html.write_text(texto, encoding='utf-8')
    sw = SERVIDO / SUB / 'sw.js'
    texto, cambios = re.subn(r'(url:\s*"index\.html",\s*revision:\s*")[^"]+(")', r'\g<1>nueva-123\2',
                             sw.read_text(encoding='utf-8'))
    if not cambios:
        texto, cambios = re.subn(r'("revision":\s*")[^"]+(",\s*"url":\s*"index\.html")', r'\g<1>nueva-123\2', texto)
    assert cambios == 1, 'no encontré index.html en sw.js'
    sw.write_text(texto, encoding='utf-8')


class Servidor(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        # El navegador corta descargas a medias (al recargar o cerrar): no es un error de la app.
        if not isinstance(sys.exc_info()[1], (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)):
            super().handle_error(request, client_address)


servidor = Servidor(('localhost', PUERTO), partial(Archivos, directory=str(SERVIDO)))
threading.Thread(target=servidor.serve_forever, daemon=True).start()


# ---------- Ayudas ----------

def guardado(pag, clave):
    return pag.evaluate('k => JSON.parse(localStorage.getItem(k))', clave)


def todo(pag):
    return pag.evaluate('() => Object.fromEntries(Object.keys(localStorage).sort().map(k => [k, localStorage.getItem(k)]))')


def sembrar(pag, valores):
    pag.evaluate('v => { localStorage.clear(); for (const [k, x] of Object.entries(v)) localStorage.setItem(k, JSON.stringify(x)) }', valores)
    pag.reload()
    pag.wait_for_selector('[data-tu-avance]')


def iso(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def ahora_ms():
    return int(time.time() * 1000)


def intento(inicio, respondidas=3):
    ns = list(Q)[:40]
    return {'id': f'prueba-{inicio}', 'inicio': inicio, 'fin': inicio + 40 * 60 * 1000, 'preguntas': ns,
            'orden': {str(n): list(range(len(Q[n]['alts']))) for n in ns},
            'respuestas': {str(n): CLAVE[n] for n in ns[:respondidas]}, 'pos': 2}


def estado_a():
    """Avance con 3 dominadas, un simulacro entregado y uno en curso."""
    hoy = iso(ahora_ms() - 3600 * 1000)
    return {
        AV: {'version': 2, 'preguntas': {str(n): {'aciertos': 2, 'fallos': 0, 'ultima': hoy, 'diasBien': 2} for n in (1, 2, 3)}
             | {'7': {'aciertos': 0, 'fallos': 1, 'ultima': hoy, 'diasBien': 0}},
             'ejercicios': {'velocidad': True}, 'rondas': {}},
        SIM: {'version': 1, 'intento': intento(ahora_ms() - 5 * 60 * 1000),
              'historial': [{'id': 'h1', 'inicio': 1, 'termino': 1800001, 'preguntas': list(Q)[:40],
                             'respuestas': {str(n): CLAVE[n] for n in list(Q)[:36]}, 'como': 'entregado'}]},
    }


ESTADO_B = {AV: {'version': 2, 'preguntas': {'50': {'aciertos': 1, 'fallos': 0, 'ultima': '2027-01-01T15:00:00.000Z', 'diasBien': 1}},
                 'ejercicios': {}, 'rondas': {}}}


def subir(pag, contenido, nombre='copia.json'):
    pag.set_input_files('[data-archivo-copia]', files=[{'name': nombre, 'mimeType': 'application/json',
                                                        'buffer': contenido.encode('utf-8')}])


def iniciar(pag, url=URL):
    pag.goto(url)
    pag.wait_for_selector('[data-tu-avance]')


def sw_listo(pag):
    """Espera a que el service worker esté activo y controle la página."""
    pag.evaluate('navigator.serviceWorker.ready')
    if not pag.evaluate('!!navigator.serviceWorker.controller'):
        pag.reload()
        pag.wait_for_function('!!navigator.serviceWorker.controller')


# setItem falla para una clave mientras sessionStorage tenga 'fallar' = esa clave.
FALLAR = """{
  const original = Storage.prototype.setItem
  window.fallarEn = (k) => original.call(sessionStorage, 'fallar', k || '')
  Storage.prototype.setItem = function (k, v) {
    if (this === localStorage && k === sessionStorage.getItem('fallar')) throw new DOMException('Lleno', 'QuotaExceededError')
    return original.call(this, k, v)
  }
}"""

# Cuenta las veces que la app pide almacenamiento persistente.
PERSIST = """{
  window.pedidos = 0
  Object.defineProperty(navigator, 'storage', { configurable: true, value: {
    persisted: () => Promise.resolve(false),
    persist: () => { window.pedidos++; return Promise.resolve(true) },
    estimate: () => Promise.resolve({ usage: 0, quota: 1e9 }),
  } })
}"""


def responder_una(pag, familia='velocidad'):
    pag.goto(URL + f'#/{familia}/preguntas')
    pag.wait_for_selector('[data-alt]')
    pag.locator('[data-alt]').first.click()
    pag.wait_for_selector('#siguiente')


with sync_playwright() as p:
    nav = p.chromium.launch()
    for ancho, alto, nombre in ((390, 844, 'celular'), (1280, 800, 'pc')):
        publicar()
        nuevo = lambda **kw: nav.new_context(viewport={'width': ancho, 'height': alto}, timezone_id='America/Lima', **kw)
        errores = []

        def pagina(ctx):
            pag = ctx.new_page()
            pag.on('pageerror', lambda e: errores.append(str(e)))
            return pag

        # ---------- 1. Subcarpeta, manifest e iconos ----------
        ctx = nuevo()
        pag = pagina(ctx)
        iniciar(pag)
        man_url = pag.evaluate('document.querySelector("link[rel=manifest]").href')
        assert man_url == URL + 'manifest.webmanifest', man_url
        man = pag.evaluate('u => fetch(u).then(r => r.json())', man_url)
        assert man['name'] == 'Practica tu balotario A-I' and man['short_name'] == 'Balotario A-I', man
        assert man['start_url'] == './' and man['scope'] == './' and man['theme_color'] == '#ffc20e', man
        tamanos = {(i['sizes'], i.get('purpose', 'any')) for i in man['icons']}
        assert {('192x192', 'any'), ('512x512', 'any'), ('512x512', 'maskable')} <= tamanos, tamanos
        assert 'mtc' not in json.dumps(man).lower(), 'sin MTC en el manifest'
        for src in [i['src'] for i in man['icons']] + ['apple-touch-icon.png']:
            lado = pag.evaluate('async u => { const b = await (await fetch(u)).blob(); const i = await createImageBitmap(b); return [i.width, b.type] }', URL + src)
            assert lado[1] == 'image/png' and lado[0] in (180, 192, 512), (src, lado)
        assert pag.evaluate('document.querySelector("link[rel=apple-touch-icon]").href') == URL + 'apple-touch-icon.png'
        sw_listo(pag)
        alcance = pag.evaluate('navigator.serviceWorker.getRegistration().then(r => r.scope)')
        assert alcance == URL, alcance
        pag.goto(URL + '#/velocidad/ficha')
        pag.wait_for_selector('main h2')
        assert pag.locator('#familias').count()
        pag.click('#familias')
        pag.wait_for_selector('[data-tu-avance]')
        assert pag.url.startswith(URL)
        # Vista previa al compartir: dirección absoluta de la imagen, que existe y mide 1200 x 630
        og = pag.evaluate("() => Object.fromEntries([...document.querySelectorAll('meta[property^=og]')].map(m => [m.getAttribute('property'), m.content]))")
        assert og['og:image'] == 'https://andrerhz.github.io/mtc-preguntas-app/compartir.png', og
        assert og['og:url'] == 'https://andrerhz.github.io/mtc-preguntas-app/' and og['og:title'] and og['og:description'], og
        tam = pag.evaluate("async () => { const i = new Image(); i.src = 'compartir.png'; await i.decode(); return [i.naturalWidth, i.naturalHeight] }")
        assert tam == [1200, 630], tam
        # Para Google: título, descripción de hasta 155 caracteres, sitemap y la frase del inicio.
        # El nombre de la app instalada no cambia (se comprueba en el manifest, arriba).
        assert pag.title() == 'Simulacro de examen de manejo A1 Perú: 200 preguntas del balotario', pag.title()
        desc = pag.get_attribute('meta[name=description]', 'content')
        assert len(desc) <= 155 and all(t in desc for t in ('examen de conocimientos', 'brevete A-I', 'gratis')), desc
        assert 'oficial' not in desc.lower()
        assert pag.get_attribute('meta[name=google-site-verification]', 'content') == '3yPMjIeM5Eeku8-jitKW2O2_URjNOLPmRMmRPs0k5JQ'
        mapa = pag.evaluate("fetch('sitemap.xml').then(r => r.text())")
        assert re.findall(r'<loc>(.*?)</loc>', mapa) == ['https://andrerhz.github.io/mtc-preguntas-app/'], mapa
        pag.goto(URL)
        assert pag.inner_text('[data-que-es]') == 'Simulacro y práctica gratis del examen de conocimientos para el brevete A1 (A-I) en Perú.'
        assert pag.locator('[data-que-es]').is_visible()
        print(nombre, 'OK subcarpeta: rutas, manifest, iconos (192, 512, maskable, iPhone) alcance del service worker, vista previa al compartir, título, descripción, sitemap y verificación de Google')

        # ---------- 2. Todo sin conexión ----------
        ctx.set_offline(True)
        pag.reload()
        pag.wait_for_selector('[data-tu-avance]')
        # Todo lo compilado, menos el propio service worker (el navegador lo guarda aparte)
        # y lo que solo leen las redes sociales y Google: la imagen para compartir (globIgnores) y sitemap.xml
        archivos = sorted(str(f.relative_to(DIST)).replace('\\', '/') for f in DIST.rglob('*')
                          if f.is_file() and not re.fullmatch(r'sw\.js|workbox-[\w-]+\.js|compartir\.png|sitemap\.xml', f.name))
        fallan = pag.evaluate('async l => { const m = []; for (const f of l) { try { const r = await fetch(f); if (!r.ok) m.push(f) } catch { m.push(f) } } return m }', archivos)
        assert not fallan, ('sin conexión no cargan', fallan)
        assert len([a for a in archivos if a.startswith('img/')]) == 67
        pag.evaluate('document.fonts.ready')
        assert pag.evaluate('[...document.fonts].some(f => f.family.includes("Overpass") && f.status === "loaded")'), 'fuente Overpass'
        # Las 39 fichas, con sus imágenes y dibujos
        pag.goto(URL)
        abrir_temas(pag)
        ids = pag.locator('[data-familia]').evaluate_all('e => e.map(b => b.dataset.familia)')
        assert len(ids) == 39
        for fid in ids:
            pag.goto(URL + f'#/{fid}/ficha')
            pag.wait_for_selector('main h2')
            pag.wait_for_function('[...document.images].every(i => i.complete)')
            rotas = pag.evaluate('[...document.images].filter(i => !i.naturalWidth).map(i => i.src)')
            assert not rotas, (fid, rotas)
        # Las 200 preguntas: cada una con su imagen
        sin = pag.evaluate('async l => { const m = []; for (const n of l) { const r = await fetch(`img/${String(n).padStart(3, "0")}.png`); if (!r.ok) m.push(n) } return m }',
                           [n for n, q in Q.items() if q['img']])
        assert not sin, sin
        # Un simulacro completo sin conexión
        pag.goto(URL + '#/simulacro')
        pag.click('[data-empezar]')
        for k in range(1, 41):
            pag.wait_for_selector(f'[data-numero]:text-is("Pregunta {k} de 40")')
            if pag.locator('main img').count():
                pag.wait_for_function('[...document.querySelectorAll("main img")].every(i => i.complete && i.naturalWidth)')
            n = int(pag.get_attribute('[data-pregunta]', 'data-pregunta'))
            pag.click(f'[data-alt="{CLAVE[n]}"]')
            if k < 40:
                pag.click('[data-siguiente]')  # no se puede saltar: una a la vez
        pag.click('[data-entregar]')
        pag.click('[data-confirmar="entregar"] [data-si]')
        pag.wait_for_selector('[data-veredicto]')
        assert pag.inner_text('[data-nota]').startswith('40 de 40')
        ctx.set_offline(False)
        pag.screenshot(path=str(CAPTURAS / f'{nombre}-1-sin-conexion.png'))
        print(nombre, 'OK sin conexión: los archivos, 39 fichas, las imágenes de las 200, fuentes y un simulacro completo')
        ctx.close()

        # ---------- 3. Versión nueva: avisa, no recarga sola, Actualizar conserva todo ----------
        ctx = nuevo()
        pag = pagina(ctx)
        iniciar(pag)
        sw_listo(pag)
        pag.goto(URL + '#/simulacro')
        pag.click('[data-empezar]')
        pag.wait_for_selector('[data-pregunta]')
        n = int(pag.get_attribute('[data-pregunta]', 'data-pregunta'))
        pag.click(f'[data-alt="{CLAVE[n]}"]')
        pag.evaluate('window.marca = "sin recargar"')
        antes = todo(pag)
        version_nueva()
        pag.evaluate('navigator.serviceWorker.getRegistration().then(r => r.update())')
        pag.wait_for_selector('[data-version-nueva]', timeout=20000)
        assert 'Hay una versión nueva' in pag.inner_text('[data-version-nueva]')
        pag.wait_for_timeout(3000)
        assert pag.evaluate('window.marca') == 'sin recargar', 'no recarga sola'
        assert pag.locator('[data-pregunta]').count(), 'el simulacro sigue en pantalla'
        assert 'nueva' not in pag.title()
        pag.screenshot(path=str(CAPTURAS / f'{nombre}-2-version-nueva.png'))
        with pag.expect_navigation():
            pag.click('[data-actualizar]')
        pag.wait_for_selector('main')
        pag.wait_for_function('document.title.includes("nueva")')
        assert pag.evaluate('window.marca') is None
        assert todo(pag) == antes, 'Actualizar no borra el avance ni el simulacro'
        pag.wait_for_selector('[data-pregunta]')
        assert not pag.locator('[data-version-nueva]').count()
        print(nombre, 'OK versión nueva: aviso durante el simulacro, sin recargar sola; Actualizar conserva todo')
        ctx.close()
        publicar()

        # ---------- 4. Guardar, borrar y restaurar deja todo igual; la pestaña se pone al día ----------
        ctx = nuevo()
        ctx.add_init_script(FALLAR)
        pag = pagina(ctx)
        iniciar(pag)
        A = estado_a()
        sembrar(pag, A)
        with pag.expect_download() as d:
            pag.click('[data-guardar-copia]')
        ruta = CAPTURAS / f'{nombre}-copia.json'
        d.value.save_as(ruta)
        assert re.fullmatch(r'balotario-a1-copia-\d{4}-\d\d-\d\d\.json', d.value.suggested_filename), d.value.suggested_filename
        copia = leer(ruta)
        assert copia['app'] == 'balotario-a1' and copia['version'] == 1 and copia['fecha']
        assert copia['avance'] == A[AV] and copia['simulacro'] == A[SIM], 'la copia trae avance y simulacro, con el intento'
        texto_copia = ruta.read_text(encoding='utf-8')
        # Borrar todo y poner otro avance (B)
        sembrar(pag, ESTADO_B)
        b = todo(pag)
        subir(pag, texto_copia)
        pag.wait_for_selector('[data-revisar-copia]')
        rev = pag.inner_text('[data-revisar-copia]')
        copia_txt, ahora_txt = rev.split('Lo que tienes ahora')
        assert 'La copia, del' in copia_txt and 'Dominas 3 de 200' in copia_txt and '1 por repasar' in copia_txt, copia_txt
        assert '1 simulacro' in copia_txt and 'en curso' in copia_txt and 'aprendida' not in copia_txt, copia_txt
        # Lo de ahora (B): 1 aprendida; sin cuentas en 0
        assert '1 aprendida' in ahora_txt and 'Dominas' not in ahora_txt and 'por repasar' not in ahora_txt, ahora_txt
        assert 'simulacro' not in ahora_txt.split('Restaurar reemplaza')[0] and ' 0 ' not in ahora_txt, ahora_txt
        assert 'reemplaza todo' in rev
        assert not pag.locator('[data-vencido]').count()
        assert todo(pag) == b, 'revisar no cambia nada'
        pag.screenshot(path=str(CAPTURAS / f'{nombre}-3-revisar.png'), full_page=True)
        pag.click('[data-revisar-copia] [data-si]')
        pag.wait_for_selector('[data-mensaje-copia="ok"]')
        assert guardado(pag, AV) == A[AV] and guardado(pag, SIM) == A[SIM], 'restaurar deja todo igual'
        # Esta pestaña se puso al día sin recargar: el inicio muestra lo restaurado
        assert 'En curso' in pag.inner_text('[data-estado-simulacro]')
        dominas = sum(int(m) for t in pag.locator('[data-estado-tema]').all_inner_texts() for m in re.findall(r'Dominas (\d+)', t))
        assert dominas == 3, ('el inicio no se puso al día', pag.locator('[data-estado-tema]').all_inner_texts())
        # Responder sin recargar no escribe encima lo restaurado
        responder_una(pag)
        g = guardado(pag, AV)
        for k in A[AV]['preguntas']:
            assert k in g['preguntas'], ('se perdió lo restaurado', k)
        assert '50' not in g['preguntas'] and g['ejercicios'] == A[AV]['ejercicios']
        assert sum(x['aciertos'] + x['fallos'] for x in g['preguntas'].values()) == 7 + 1
        assert guardado(pag, SIM)['intento'] == A[SIM]['intento']
        print(nombre, 'OK copiar, borrar y restaurar deja todo igual; responder después conserva lo restaurado')

        # ---------- 5. Deshacer: pide confirmación y vuelve a B ----------
        pag.click('#familias')
        pag.wait_for_selector('[data-deshacer]')
        pag.click('[data-deshacer]')
        conf = pag.inner_text('[data-confirmar-deshacer]')
        assert 'Se borra todo lo que practicaste después de restaurar' in conf, conf
        pag.click('[data-confirmar-deshacer] [data-no]')
        assert guardado(pag, AV) == g
        pag.click('[data-deshacer]')
        pag.click('[data-confirmar-deshacer] [data-si]')
        pag.wait_for_selector('[data-mensaje-copia="ok"]')
        assert todo(pag) == b, 'deshacer vuelve a lo de antes'
        assert not pag.locator('[data-deshacer]').count()
        assert 'En curso' not in pag.inner_text('[data-estado-simulacro]')
        responder_una(pag)
        g = guardado(pag, AV)['preguntas']
        assert '50' in g and not {'1', '2', '3', '7'} & set(g), ('esta pestaña está en B', g.keys())  # 1, 2, 3 y 7 no son de velocidad
        print(nombre, 'OK deshacer, con confirmación, vuelve a lo de antes y la pestaña se pone al día')

        # ---------- 6. Archivos que no sirven y guardado que falla a la mitad ----------
        iniciar(pag)
        antes = todo(pag)
        malos = [
            ('{"app": "balotario-a1", "version": 1, ', 'dañado'),
            ('[1, 2, 3]', 'dañado'),
            (json.dumps({'app': 'otra-app', 'version': 1}), 'no es una copia de esta app'),
            (json.dumps({**copia, 'version': 2}), 'versión más nueva'),
            (json.dumps({**copia, 'avance': {**copia['avance'], 'version': 3}}), 'versión más nueva'),
            (json.dumps({**copia, 'avance': {**copia['avance'], 'preguntas': {'999': {'aciertos': 1, 'fallos': 0, 'ultima': 'x', 'diasBien': 0}}}}), 'dañado'),
            (json.dumps({**copia, 'simulacro': {**copia['simulacro'], 'intento': {**copia['simulacro']['intento'], 'preguntas': [1, 2]}}}), 'dañado'),
            (json.dumps({**copia, 'simulacro': {**copia['simulacro'], 'intento': {**copia['simulacro']['intento'], 'modo': 'raro'}}}), 'dañado'),
            (json.dumps({**copia, 'simulacro': {**copia['simulacro'], 'historial': [{**h, 'modo': 'raro'} for h in copia['simulacro']['historial']]}}), 'dañado'),
        ]
        for contenido, motivo in malos:
            subir(pag, contenido)
            pag.wait_for_selector('[data-mensaje-copia="error"]')
            msg = pag.inner_text('[data-mensaje-copia="error"]')
            assert motivo in msg and 'No se cambió nada' in msg, (contenido[:40], msg)
            assert not pag.locator('[data-revisar-copia]').count()
            assert todo(pag) == antes, motivo
        # Falla la última clave: lo que ya se escribió vuelve a como estaba
        for clave in (SIM, AV, DESHACER):
            pag.evaluate(f'fallarEn("{clave}")')
            subir(pag, texto_copia)
            pag.click('[data-revisar-copia] [data-si]')
            pag.wait_for_selector('[data-mensaje-copia="error"]')
            assert 'No se cambió nada' in pag.inner_text('[data-mensaje-copia="error"]')
            assert todo(pag) == antes, ('falla al guardar', clave)
            pag.evaluate('fallarEn("")')
        # El modo: una copia con "equilibrado" se acepta, y una de antes del modo también
        assert all('modo' not in h for h in copia['simulacro']['historial']), 'la copia sembrada es de antes del modo'
        con_modo = {**copia, 'simulacro': {**copia['simulacro'],
                                           'intento': {**copia['simulacro']['intento'], 'modo': 'equilibrado'},
                                           'historial': [{**h, 'modo': 'equilibrado'} for h in copia['simulacro']['historial']]}}
        for contenido in (json.dumps(con_modo), texto_copia):
            subir(pag, contenido)
            pag.wait_for_selector('[data-revisar-copia]')
            pag.click('[data-revisar-copia] [data-no]')
            assert todo(pag) == antes
        print(nombre, 'OK archivo dañado, de otra app y más nuevo, modo inválido, y guardado a la mitad: no cambia nada; '
              'el modo se acepta y las copias de antes del modo también')
        ctx.close()

        # ---------- 6b. Resumen con 60 aprendidas; nombre del archivo con el día de Lima ----------
        ctx = nuevo()
        pag = pagina(ctx)
        pag.clock.install(time=datetime(2027, 3, 10, 20, 30, tzinfo=timezone(timedelta(hours=-5))))
        iniciar(pag)
        aprendidas = {str(n): {'aciertos': 1, 'fallos': 0, 'ultima': '2027-03-10T15:00:00.000Z', 'diasBien': 1} for n in list(Q)[:60]}
        sembrar(pag, {AV: {'version': 2, 'preguntas': aprendidas, 'ejercicios': {}, 'rondas': {}}})
        with pag.expect_download() as d:
            pag.click('[data-guardar-copia]')
        assert d.value.suggested_filename == 'balotario-a1-copia-2027-03-10.json', ('día de Lima, no UTC', d.value.suggested_filename)
        d.value.save_as(CAPTURAS / 'en-camino.json')
        sembrar(pag, {})
        subir(pag, (CAPTURAS / 'en-camino.json').read_text(encoding='utf-8'))
        pag.wait_for_selector('[data-revisar-copia]')
        copia_txt, ahora_txt = pag.inner_text('[data-revisar-copia]').split('Lo que tienes ahora')
        assert '60 aprendidas' in copia_txt and 'Dominas' not in copia_txt and 'por repasar' not in copia_txt, copia_txt
        assert 'Ninguna pregunta practicada' in ahora_txt, ahora_txt
        pag.screenshot(path=str(CAPTURAS / f'{nombre}-4-en-camino.png'), full_page=True)
        print(nombre, 'OK resumen con aprendidas y por repasar, sin cuentas en 0; archivo con el día de Lima a las 20:30')
        ctx.close()

        # ---------- 7. Copia con un simulacro vencido: se avisa y se anota una vez, con su hora de fin ----------
        ctx = nuevo()
        pag = pagina(ctx)
        iniciar(pag)
        viejo = intento(ahora_ms() - 50 * 60 * 1000, respondidas=3)
        vencida = {**copia, 'avance': {'version': 2, 'preguntas': {}, 'ejercicios': {}, 'rondas': {}},
                   'simulacro': {'version': 1, 'intento': viejo, 'historial': []}}
        subir(pag, json.dumps(vencida))
        pag.wait_for_selector('[data-vencido]')
        assert 'Se entregará al restaurar' in pag.inner_text('[data-vencido]')
        assert '3 de 40 respondidas' in pag.inner_text('[data-vencido]')
        pag.click('[data-revisar-copia] [data-si]')
        pag.wait_for_function(f'!JSON.parse(localStorage.getItem("{SIM}")).intento')
        pag.wait_for_timeout(500)
        h = guardado(pag, SIM)['historial']
        assert len(h) == 1 and h[0]['termino'] == viejo['fin'] and h[0]['como'] == 'tiempo', h
        g = guardado(pag, AV)['preguntas']
        assert set(g) == {str(n) for n in viejo['preguntas'][:3]}, g
        assert all(x['ultima'] == iso(viejo['fin']) and x['aciertos'] == 1 for x in g.values()), g
        pag.reload()
        pag.wait_for_selector('[data-tu-avance]')
        pag.wait_for_timeout(500)
        assert sum(x['aciertos'] for x in guardado(pag, AV)['preguntas'].values()) == 3, 'una sola vez'
        print(nombre, 'OK simulacro vencido en la copia: aviso antes, se anota una vez con su hora de fin')
        ctx.close()

        # ---------- 8. navigator.storage.persist ----------
        ctx = nuevo()
        ctx.add_init_script(PERSIST)
        pag = pagina(ctx)
        iniciar(pag)
        assert pag.evaluate('pedidos') == 0
        responder_una(pag)
        pag.wait_for_function('pedidos === 1')
        pag.click('#siguiente')
        pag.locator('[data-alt]').first.click()
        pag.wait_for_timeout(300)
        assert pag.evaluate('pedidos') == 1, 'se pide una sola vez'
        ctx.close()
        ctx = nuevo()
        ctx.add_init_script("Object.defineProperty(navigator, 'storage', { configurable: true, value: undefined })")
        pag = pagina(ctx)
        iniciar(pag)
        responder_una(pag)
        assert guardado(pag, AV)['preguntas'], 'sin navigator.storage la app sigue igual'
        ctx.close()
        print(nombre, 'OK persist: se pide tras el primer guardado; sin navigator.storage la app sigue')

        assert not errores, errores

    # ---------- 9. En "npm run dev" no hay service worker ----------
    if DEV:
        ctx = nav.new_context()
        pag = ctx.new_page()
        pag.goto(DEV)
        pag.wait_for_selector('[data-tu-avance]')
        pag.wait_for_timeout(2000)
        assert pag.evaluate('navigator.serviceWorker.getRegistrations().then(r => r.length)') == 0, 'en dev no se registra'
        ctx.close()
        print('OK en "npm run dev" no se registra el service worker')
    nav.close()
servidor.shutdown()
print('Todo bien. Capturas en', CAPTURAS)
