# Guía para trabajar en este proyecto

## Al empezar
Lee `docs/task_plan.md` (siguiente paso), `docs/findings.md` (decisiones) y `docs/progress.md` (avance). Al terminar, actualízalos.

## Qué es
PWA en español para aprender las 200 preguntas del balotario A-I del MTC. Al fallar, se muestra la ficha de la familia completa con el error resaltado.

## Reglas
- La app es solo para el examen. Enseña la clave del balotario aunque la norma vigente sea otra, y no muestres valores "al manejar". Si la norma cambió, anótalo en `docs/findings.md` solo como referencia interna.
- No inventes normas. Cada ficha necesita una fuente, anotada en `docs/findings.md`.
- Las alternativas se mezclan, pero "Todas…" y "Ninguna…" van al final. Si una alternativa cita letras, no mezcles esa pregunta.
- El simulacro no da ayudas: 40 preguntas, 40 minutos, 35 para aprobar.
- Textos cortos y claros, en español de Perú.
- Sin cuentas ni servidor en la primera versión.
- No instales ni actualices paquetes en el Python o Anaconda del usuario. Si hace falta, usa un entorno virtual .venv en el proyecto y avísame antes.

## Datos
- `datos/preguntas.json`: `n`, `tema`, `familia`, `q`, `alts`, `clave`, `img`, `senal`, `fijo`, `nota`.
- `datos/familias.json`: las 39 familias, con la idea y el ejercicio.
- `datos/imagenes/NNN.png`: la imagen de la pregunta NNN.
- `datos/fichas/*.json`: contenido revisado de las fichas, un archivo por tema. La app los carga tal cual: no copies sus textos a `.ts` ni los cambies sin que lo pida el usuario.
- `datos/ilustraciones/<nombre>.svg`: dibujos propios ("ilus"), usados por nombre en los JSON de fichas. No los cambies sin que lo pida el usuario.
- No edites a mano los JSON: cambia `scripts/2_asignar_familias.py` y vuelve a ejecutarlo.

## App
React, TypeScript, Vite, Tailwind y shadcn/ui, en `app/`.
- Cada familia es solo datos, en `app/src/familias/`. Los ejercicios están en `app/src/componentes/ejercicios/`.
- Para una familia nueva con un ejercicio existente, no escribas código: agrégala a un JSON de `datos/fichas/`. Un JSON nuevo se suma con una línea en `ARCHIVOS` de `familias/fichas.ts`.
- Tipos de ficha: tabla, cuadrícula y señales. Ejercicios: llevar a su valor, ubicar en una cuadrícula y elegir.
- Las imágenes de `app/public/img/` las genera `scripts/5_imagenes_app.py`.
- Pruebas: `python pruebas/validar_fichas.py` (sin navegador). Con la app abierta: `python pruebas/probar_app.py URL` (velocidad y ciclistas), `python pruebas/probar_fichas.py URL [archivo.json] [--claro-y-oscuro]` (las familias de los JSON) `python pruebas/probar_dias.py URL` (días distintos, ronda guardada y avance) `python pruebas/probar_inicio.py URL` (qué tema se abre en el inicio y el teclado) `python pruebas/probar_simulacro.py URL` (el simulacro: tiempo, entrega, teclado y una sola anotación), `python pruebas/probar_comparar.py URL` ("Correcto" y "Siguiente" en Comparar, orden sin 3 seguidas en la misma posición y símbolos del inicio), `python pruebas/probar_sorteo.py URL_DEV` (2000 sorteos equilibrados; necesita un servidor de desarrollo, que sirve los módulos sueltos) y, tras `npm run build`, `python pruebas/probar_pwa.py [--dev URL]` (copia del avance, sin conexión, versión nueva y subcarpeta; sirve `app/dist` por su cuenta).
- En Comparar y en Preguntas, la correcta no queda 3 veces seguidas en la misma posición (`ordenSinRacha` en `lib/orden.ts`, memoria en `sessionStorage`). El simulacro usa `ordenAlternativas`, azar puro.
- El simulacro se guarda aparte, en `balotario-a1-simulacro` (`app/src/lib/simulacro.ts`). Al entregar se anota en el avance una sola vez. Como el examen: no se vuelve atrás ni se pasa sin responder. Modos "azar" y "equilibrado"; sin `modo` cuenta como "azar".
- Las alternativas cortadas en el PDF se completan en `COMPLETAR` de `scripts/2_asignar_familias.py`.
- La copia del avance está en `app/src/lib/copia.ts`. Lo de antes de restaurar queda en `balotario-a1-deshacer`. Si cambias el formato del avance o del simulacro, la copia debe seguir leyendo las versiones anteriores.
- Uso sin internet e instalación: vite-plugin-pwa en `vite.config.ts`. Nunca recargues solo: el aviso "Hay una versión nueva" espera a "Actualizar". Los iconos los genera `scripts/6_iconos.py`.
- Publicación: GitHub Pages con `.github/workflows/publicar.yml` (cada push a main). La imagen al compartir la genera `scripts/7_imagen_compartir.py`.
- Si cambias el formato del avance, sube `version` en `app/src/lib/avance.ts` y convierte lo guardado sin perder datos.

## Git
Commits pequeños, en español, que digan qué cambió. No subas claves ni archivos `.env`.
