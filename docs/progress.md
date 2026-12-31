# Avance

## 28 de diciembre de 2026
Hecho
- Extraídas las 200 preguntas con 4 alternativas y clave.
- Propuestas 39 familias en 9 temas.
- Creada la hoja de revisión.

Comprobado
- Las 200 preguntas están, sin repetidas, cada una en una sola familia.
- Todas tienen 4 alternativas y una clave de la a a la d.

Sin comprobar
- Respuestas contra el reglamento vigente, salvo la 54 y la 55.
- Clasificación en familias: es propuesta, falta la revisión del usuario.

## 28 de diciembre de 2026, segunda parte
Hecho
- El usuario aprobó las 39 familias sin cambios.
- Recortadas las 67 imágenes, cada una asociada a su pregunta.
- Creada la página de prueba con 2 familias y 18 preguntas.

Comprobado
- Recorrido completo de las dos familias en tamaño celular y computadora, sin errores.
- Una pregunta fallada vuelve hasta que se acierta.
- Límites máximos de velocidad vigentes, contrastados con notas de prensa. El mínimo (la mitad del máximo) sale solo del balotario.

Sin comprobar
- Uso en el celular real del usuario.
- Si el método ayuda a recordar.

## 28 de diciembre de 2026, tercera parte
Hecho
- La app muestra "Examen" y "Al manejar" en los límites de velocidad.
- Proyecto ordenado en una carpeta y con Git.
- Los 4 scripts se ejecutan desde el proyecto y generan los mismos datos.

Comprobado
- El simulador oficial coincide con el balotario en 6 preguntas de velocidad.
- La prueba automática pasa en tamaño celular y computadora.

## 28 de diciembre de 2026, cuarta parte
Hecho
- App en `app/` con React, TypeScript, Vite, Tailwind y shadcn/ui, con las 2 familias del prototipo y el mismo flujo: ficha, comparar y preguntas.
- Familias como datos y dos ejercicios reutilizables.
- Avance por pregunta con aciertos, fallos y fecha, y número de versión.
- `scripts/5_imagenes_app.py`: 9 señales recortadas y 58 imágenes copiadas.
- `pruebas/probar_app.py`: recorrido automático de la app.

Comprobado
- Recorrido completo de las 2 familias en celular (390 px, modo claro) y PC (1280 px, modo oscuro), en desarrollo y en la versión compilada: sin errores, sin desborde horizontal, sin imágenes rotas.
- Vite lee `../datos` en desarrollo y al compilar.
- Las 9 señales recortadas son idénticas a las del prototipo.
- Una pregunta fallada vuelve hasta que se acierta; el resultado cuenta las acertadas a la primera.
- La 19, la 27 y la 83 no se mezclan; "Todas" y "Ninguna" quedan al final en las 200.
- El botón "atrás" vuelve al paso anterior.
- Capturas revisadas a ojo: el diseño coincide con el prototipo.

Sin comprobar
- Uso en el celular real del usuario.
- Si el método ayuda a recordar.

## 28 de diciembre de 2026, quinta parte
Hecho
- "Dominada" ahora significa acertada en la primera respuesta del día en al menos 2 días. El inicio muestra dominadas y "en camino".
- Avance en versión 2, con conversión automática de la versión 1.
- La ronda en curso de cada familia se guarda y se retoma al recargar o volver.
- `pruebas/probar_dias.py`: simula días distintos en la hora de Lima, la ronda guardada y la conversión.

Comprobado
- Con fechas simuladas: fallar la primera del día vuelve a 0, acertar después el mismo día no suma, y dos días en Lima que son el mismo día en UTC cuentan como dos (y al revés).
- Si la app usara UTC, la prueba falla (lo probé cambiándolo a propósito).
- Al recargar o cerrar y volver, la ronda sigue en la misma pregunta, con la respuesta y el orden; no anota una respuesta de más.
- La versión 1 pasa a la 2 sin perder aciertos, fallos ni fechas.
- Las dos pruebas pasan en desarrollo y en la versión compilada, en celular y PC.

Sin comprobar
- Uso en el celular real del usuario, durante varios días.

## 28 de diciembre de 2026, sexta parte
Hecho
- La app es solo para el examen: se quitó "Al manejar" de la ficha, el ejercicio, las explicaciones y el aviso de la 54. Cada vía tiene un solo valor, con el disco a la izquierda y sin encabezado.
- El ejercicio pregunta "¿Qué límite le toca?". La portada muestra 30, 60 y 80 (antes 50, que era el valor al manejar).
- Con la app abierta en dos pestañas, una ya no borra el avance de la otra.
- Pruebas actualizadas y prueba nueva de dos pestañas.

Comprobado
- Ninguna pantalla dice "manejar" ni "norma", en celular y PC.
- Dos pestañas a la vez: se guardan las respuestas y rondas de ambas, y una ve el avance de la otra sin recargar.
- Un cambio guardado del que la pestaña aún no recibió aviso no se pierde. Con la forma anterior de guardar, la prueba falla (lo probé a propósito).
- El formato del avance no cambió (sigue en la versión 2).
- Las dos pruebas pasan en desarrollo y en la versión compilada.

## 28 de diciembre de 2026, séptima parte
Hecho
- 10 familias de señales verticales (57 preguntas) cargadas de `datos/fichas/senales-verticales.json`, sin copiar los textos. La app tiene 12 de 39 familias.
- Ficha "senales" y ejercicio "elegir". Velocidad y ciclistas siguen igual.
- Inicio agrupado por tema, con filas compactas y el avance de cada tema.
- `pruebas/validar_fichas.py` valida el JSON; `pruebas/probar_senales.py` recorre las 10 familias.

Comprobado
- El JSON: 57 preguntas con explicación y resaltado, ids e imágenes existentes y cada respuesta correcta entre sus opciones. El validador detecta errores sembrados en una copia.
- Las 57 explicaciones coinciden con la clave del balotario (revisadas una por una).
- Las 10 familias completas en celular (390 px) y PC, en la versión compilada: ficha, ejercicio y preguntas, sin errores ni desborde.
- En el ejercicio, un elemento fallado vuelve al final con nueva aparición, incluso si se falla otra vez. La correcta sale en distintas posiciones.
- Al fallar una pregunta se resalta lo indicado en el JSON y se muestra su explicación.
- Las imágenes 32, 141 y 197 salen a lo ancho, encima del texto (revisadas en capturas de 390 px).
- Las pruebas anteriores (`probar_app.py` y `probar_dias.py`) pasan. El formato del avance no cambió.

Sin comprobar
- Uso en el celular real del usuario.

## 29 de diciembre de 2026
Hecho
- La regla de "dominada" no cambió; ahora la app la explica.
- Inicio: una línea con la regla y, por familia y por tema, "N por repasar" (respondidas pero no dominadas ni en camino). Sin cuentas en 0.
- Resultado con fallos: explica que hoy ya no cuentan y que mañana debe acertarlas a la primera. "Repetir solo las que fallé" queda como práctica.
- Resultado sin fallos: ya no dice "Dominaste esta familia hoy". Muestra dominadas, en camino y por repasar, y qué falta.
- El espacio tras el "·" ya se ve (la fuente lo pegaba).

Comprobado
- Acierta ayer, falla hoy y acierta al repetir: queda "por repasar". Al día siguiente, si acierta, "en camino"; al otro, dominada (`probar_dias.py`).
- Todas las pruebas pasan en la versión compilada. El formato del avance no cambió.

## 29 de diciembre de 2026, segunda parte
Hecho
- 4 familias de `datos/fichas/semaforos-policia-marcas.json` (27 preguntas): semáforo, policía, líneas y otras marcas. La app tiene 16 de 39 familias y 102 preguntas.
- Una sola carga para todos los JSON de `datos/fichas/` (`familias/fichas.ts`).
- Dibujos propios ("ilus") en señales, ejercicio y portada, a 128 px en la ficha.
- Grupos sin señales: solo título e idea, y se pueden resaltar.
- Resultado: si hoy ya la acertó a la primera y la falla al repetir, dice que fue práctica y que su avance se mantiene.
- `validar_fichas.py` revisa todos los JSON; `probar_senales.py` pasa a ser `probar_fichas.py` y sirve para cualquier JSON.

Comprobado
- Contenido revisado: sin errores. El validador detecta errores sembrados en una copia (id de familia repetido entre archivos, dibujo inexistente, elemento con imagen y dibujo, familia del tema que falta).
- Las 4 familias completas en 390 px y PC, en claro y oscuro, en la versión compilada: dibujos de 120 px o más, grupos sin señales sin hueco y resaltados al fallar.
- Las 10 de señales verticales, `probar_app.py` y `probar_dias.py` (con el caso nuevo de práctica) pasan. El formato del avance no cambió.

## 29 de diciembre de 2026, tercera parte
Hecho
- 9 familias de `datos/fichas/preferencia-de-paso.json` (16 preguntas) y `datos/fichas/maniobras.json` (19 preguntas), con sus 27 dibujos. La app tiene 25 de 39 familias y 137 preguntas.
- En `maniobras.json`, a pedido del usuario, una sola frase del grupo "pro": "Cerca de un paso peatonal también está prohibido: dejar 1 metro no basta."
- `build.assetsInlineLimit: 0` en `vite.config.ts`.
- Inicio con temas que se abren y cierran. Al abrir o recargar, se abre el primero con preguntas por repasar, luego en camino, luego sin terminar. Al volver de una familia, su tema, a su altura.
- `pruebas/probar_inicio.py` y `pruebas/comun.py` (abre los temas en las demás pruebas).

Comprobado
- Contenido revisado contra la clave y los dibujos: sin errores.
- `validar_fichas.py`: 4 archivos, 23 familias y 119 preguntas, en orden.
- En la versión compilada, en 390 px y PC: las 23 familias de los JSON completas (`probar_fichas.py`), `probar_inicio.py` (cada caso de la regla, al volver con el botón y con "atrás", al recargar y con teclado), `probar_app.py` y `probar_dias.py`.
- El formato del avance no cambió.

## 29 de diciembre de 2026, cuarta parte
Hecho
- 4 familias de `datos/fichas/licencia-infracciones.json` (23 preguntas), con 9 dibujos nuevos. La app tiene 29 de 39 familias y 160 preguntas. Solo cambió una línea en `familias/fichas.ts`.

Comprobado
- Contenido revisado contra la clave y los dibujos. Aviso: `mototaxi.svg` no parece una mototaxi.
- `validar_fichas.py`: 5 archivos, 27 familias y 142 preguntas, en orden.
- En la versión compilada, en 390 px y PC: las 27 familias de los JSON (`probar_fichas.py`), `probar_inicio.py`, `probar_app.py` y `probar_dias.py`. El formato del avance no cambió.

## 29 de diciembre de 2026, quinta parte
Hecho
- Las últimas 10 familias (40 preguntas): `luces.json`, `conduccion-segura.json`, `documentos-soat-accidentes.json` y `partes-de-la-via.json`, con 18 dibujos nuevos. La app tiene las 39 familias y las 200 preguntas.
- `mototaxi.svg` reemplazado por el usuario: ahora se reconoce. Quitado el pendiente de findings.md.
- El pie dice "Las 200 preguntas del balotario A-I", con el aviso de que no es una página del MTC.
- `probar_dias.py` cuenta las familias y preguntas de "Velocidad y luces" desde los datos.
- Nueva comprobación: cada una de las 200 preguntas está en una sola familia (`validar_fichas.py`, y en el navegador `probar_inicio.py` suma las 200 y cuenta las 39 familias).

Comprobado
- Contenido revisado contra la clave y los dibujos: sin errores. El validador detecta una pregunta en dos familias (probado en memoria, sin tocar los datos).
- En la versión compilada, en 390 px y PC: las 37 familias de los JSON (`probar_fichas.py`), `probar_inicio.py`, `probar_app.py` y `probar_dias.py`. El formato del avance no cambió.

## 29 de diciembre de 2026, sexta parte
Hecho
- Fase 4, Simulacro, en `#/simulacro`:
  - 40 preguntas distintas al azar, 40 minutos y 35 para aprobar, sin ayudas;
  - una pregunta a la vez, Anterior y Siguiente, una cuadrícula del 1 al 40 y teclas A–D y Enter;
  - el tiempo sale de la hora de fin guardada, con aviso a los 5 minutos, y se entrega solo en 0 en cualquier pantalla o al abrir la app;
  - continuar al recargar y abandonar sin que cuente.
- Resultado: aprobado o no, nota, tiempo, aciertos por tema (los más flojos primero), falladas y sin responder con la correcta, la explicación y su ficha, e historial.
- Al entregar se anota en el avance una sola vez, con la hora del fin del intento. Se guarda en su propia clave (`balotario-a1-simulacro`); el formato del avance no cambió.
- El modo equilibrado y el aviso al salir de la página quedan fuera de esta versión.

Comprobado
- `probar_simulacro.py`, en la versión compilada, en 390 px y PC:
  - 40 sin repetir, sin ayudas visibles, recarga y salir sin perder nada;
  - 35 aprueba y 34 no, y una sin responder es error y no cambia el avance;
  - teclado: Enter en un botón, en la 40 y con una confirmación abierta;
  - abandonar;
  - tiempo moviendo el reloj: el aviso, 0 en otra pantalla y 0 con la app cerrada;
  - la regla de la primera respuesta del día y una respuesta posterior al fin;
  - una sola anotación al recargar y con dos pestañas, con `navigator.locks` y sin él;
  - ir a la ficha y volver al resultado.
- También pasan `validar_fichas.py`, `probar_fichas.py`, `probar_inicio.py`, `probar_app.py` y `probar_dias.py`.

## 29 de diciembre de 2026, séptima parte
Hecho
- Simulacro, tres correcciones:
  - Si localStorage falla, el intento sigue en memoria (antes se perdía al responder la primera) y sale el aviso "Este navegador no está guardando. Si cierras la app, pierdes el intento."
  - Si guardar falla al entregar, no se anota en el avance: solo se anota cuando el intento ya está en el historial guardado. Se muestra el resultado y se avisa que no se guardó ni contó. Al recargar, el intento reaparece y cuenta una sola vez.
  - Enter en la alternativa ya elegida pasa a la siguiente. En los demás botones solo activa ese botón.

Comprobado
- `probar_simulacro.py`, con `setItem` que falla, en la versión compilada, en 390 px y PC:
  - falla desde el principio: el intento sigue y se ve el aviso; al entregar, el avance y el historial previos quedan intactos;
  - falla solo al entregar: no se anota; al volver a guardar y recargar, el intento se entrega y cuenta una vez;
  - teclado: Enter en la elegida, en otra alternativa, en Anterior y en la 40.
- También pasan `validar_fichas.py`, `probar_fichas.py`, `probar_inicio.py`, `probar_app.py` y `probar_dias.py`.

## 30 de diciembre de 2026
Hecho
- Fase 5, primera parte:
  - "Tu avance", al final del inicio: guardar una copia (avance y simulacro, con el intento en curso) y restaurarla. Antes de restaurar se revisa el archivo y se muestra un resumen. Se puede deshacer la última restauración.
  - Instalación: manifest e iconos propios (192, 512, maskable y iPhone), de `scripts/6_iconos.py`.
  - Uso sin internet tras la primera visita (vite-plugin-pwa 2.0.0, compatible con Vite 8).
  - Aviso "Hay una versión nueva" con "Actualizar", sin recargar solo.
  - Funciona en una subcarpeta.
  - Se pide `navigator.storage.persist()` tras el primer guardado.
- No se publicó nada.

Comprobado
- `probar_pwa.py`, en la versión compilada servida en `/mtc-preguntas-app/`, en 390 px y PC:
  - rutas, manifest, iconos y alcance del service worker en la subcarpeta;
  - sin conexión: todos los archivos, las 39 fichas, las imágenes de las 200, las fuentes y un simulacro completo;
  - versión nueva: el aviso durante un simulacro, sin recargar sola; "Actualizar" conserva todo;
  - guardar, borrar y restaurar deja todo igual; la pestaña se pone al día y responder después conserva lo restaurado;
  - deshacer, con confirmación;
  - archivo dañado, de otra app, de una versión más nueva, y guardado que falla a la mitad: no cambia nada;
  - copia con un simulacro vencido: aviso antes y se anota una vez, con su hora de fin;
  - `persist` se pide una vez; sin `navigator.storage` la app sigue.
- En `npm run dev` no se registra el service worker.
- También pasan `validar_fichas.py`, `probar_simulacro.py`, `probar_fichas.py`, `probar_inicio.py`, `probar_app.py` y `probar_dias.py`, en la versión compilada.

## 30 de diciembre de 2026, segunda parte
Hecho
- Copia del avance, dos arreglos:
  - El nombre del archivo usa el día de Lima (`diaLocal`). Antes, después de las 7 p. m., salía el día siguiente.
  - El resumen al restaurar muestra también "en camino" y "por repasar", como el inicio, sin cuentas en 0.

Comprobado
- `probar_pwa.py`, en 390 px y PC:
  - con el reloj a las 20:30 de Lima, el archivo lleva ese día;
  - una copia con 60 en camino se resume como "60 en camino" y, sin avance, sale "Ninguna pregunta practicada".
- También pasan las demás pruebas en la versión compilada.

## 30 de diciembre de 2026, tercera parte
Hecho
- Cambios por la prueba de uso:
  - Se incluyen los textos revisados de Comparar en los 9 JSON de `datos/fichas`.
  - Los elementos de "elegir" pueden traer su `pregunta`, que se muestra en lugar de la del ejercicio. Está en los tipos y en el validador.
  - Comparar, en los 3 ejercicios: al acertar ya no avanza solo. Muestra la opción en verde, "Correcto" (y "Esta vuelve al final" si falló antes) y "Siguiente", que también funciona con Enter.
  - El último acierto guarda el ejercicio como hecho, sin esperar a "Siguiente". Enter mantenido no salta de golpe.
  - Orden: en Comparar y en Preguntas, la correcta no queda más de 2 veces seguidas en la misma posición, también entre familias. El simulacro sigue con azar puro.
  - "En camino" pasa a llamarse "aprendida", con "repásalas mañana" o "toca repasar". La regla y el formato guardado no cambian. Nueva línea del inicio.
  - Símbolo por familia en el inicio (X, reloj, check y doble check), con texto para lectores de pantalla y una leyenda.

Comprobado
- `probar_comparar.py` (nuevo), en 390 px y PC:
  - mensaje en verde que no queda en la pregunta nueva, foco en "Siguiente", Enter, y Enter mantenido;
  - el último acierto guarda el ejercicio aunque se recargue viendo "Correcto";
  - las 200 preguntas y 199 elementos de "elegir" seguidos, sin 3 seguidas en la misma posición, salvo las fijas; posiciones repartidas, sin patrón;
  - la pregunta propia en los 37 elementos que la traen;
  - los 4 símbolos con sus prioridades, posición y contraste en claro y oscuro, y la leyenda;
  - los textos nuevos, y el avance guardado no cambia.
- Pasan también, en la versión compilada: `validar_fichas.py`, `probar_app.py`, `probar_fichas.py`, `probar_dias.py`, `probar_inicio.py`, `probar_simulacro.py` y `probar_pwa.py`. Se ajustaron a "Siguiente" y a los textos nuevos.

## 30 de diciembre de 2026, cuarta parte
Hecho
- La pregunta 96 no se mezclaba: `CITA_LETRAS` usaba `\b`, que en JavaScript no reconoce las tildes, y "vía y a los peatones" se leía como "a y a". Ahora usa límites con `\p{L}` y la bandera `u`. Solo quedan sin mezclar la 19, 27 y 83.
- `probar_comparar.py` ya no decide con una expresión de Python qué preguntas son fijas: visita cada una de las 200 al menos 4 veces en la app (y cada elemento de "elegir"), y comprueba que solo la 19, 27 y 83 mantienen siempre el mismo orden y que todas las opciones de "elegir" se mezclan.
- `probar_simulacro.py` fallaba a veces: comparaba la alternativa cruda ("80km/h") con la que muestra la app ("80 km/h"). Ahora aplica la misma limpieza que `datos/preguntas.ts`.

Comprobado
- `probar_comparar.py` y `probar_simulacro.py`, 5 veces seguidas cada una, en 390 px y PC.
- Las demás pruebas, una vez, en la versión compilada.

## 31 de diciembre de 2026
Hecho
- Completadas las alternativas cortadas de la 153 (b) y la 87 (c) en `scripts/2_asignar_familias.py`, con otras fuentes. Al regenerar `preguntas.json` solo cambian esos dos textos.
- Simulacro como el examen real:
  - no se vuelve atrás ni se pasa sin responder; no hay "Anterior";
  - la cuadrícula solo informa, separada y con el título "Tu avance en el simulacro";
  - "Entregar" aparece solo en la 40 respondida;
  - las reglas lo explican.
- Un intento de antes con preguntas saltadas sigue en la primera sin responder.
- Resultado en orden: nota, por tema, para repasar, "Tus intentos", "Hacer otro simulacro" y "Ver las familias". "Hacer otro simulacro" lleva a las reglas, con el último modo marcado.
- Dos modos: "Al azar" y "Equilibrado". El modo se guarda en el intento y se ve en el resultado, el historial y la copia.

Comprobado
- `probar_sorteo.py` (nuevo), con el código de la app en un servidor de desarrollo propio: 2000 sorteos equilibrados, cada uno con 40 sin repetir y cada tema y familia en su proporción, redondeada. Además salen mezcladas, salen las 200 y cambian de un sorteo a otro.
- `probar_simulacro.py`, en 390 px y PC:
  - no se avanza sin responder ni se vuelve atrás, con botones, cuadrícula, teclado ni Enter mantenido; "Entregar" solo en la 40;
  - el orden del resultado, "Hacer otro simulacro" y el modo marcado;
  - el modo equilibrado desde la pantalla y un intento antiguo con saltadas;
  - dos rondas y dos simulacros nuevos se mezclan de nuevo (hasta 5 intentos), con "Todas/Ninguna" siempre al final.
- `probar_pwa.py`: un modo inválido en la copia se rechaza; "equilibrado" y las copias de antes del modo se aceptan.
- También pasan, una vez, en la versión compilada: `validar_fichas.py`, `probar_app.py`, `probar_fichas.py`, `probar_dias.py`, `probar_inicio.py` y `probar_comparar.py`.
- Para regenerar los datos se instaló `pdfplumber` 0.11.10, la última que funciona con Pillow 12.3.0 (la 0.11.11 pedía Pillow 13 y chocaba con streamlit).

## 31 de diciembre de 2026, segunda parte
Hecho
- Simulacro, confirmación al entregar: "¿Seguro que quieres entregar? Después no podrás cambiar tus respuestas.", con "Sí, entregar" y "No, volver a la pregunta 40". Ya no menciona las que faltan. Al abandonar: "No, seguir con el simulacro".
- La barra, "N de 40 respondidas" y las celdas avanzan al pulsar "Siguiente", no al elegir. La tarjeta del inicio cuenta igual. La respuesta elegida se sigue guardando al instante.

Comprobado
- `probar_simulacro.py`, en 390 px y PC:
  - el avance empieza en 0 en la 1, no cambia al elegir y muestra 39 en la 40 hasta entregar;
  - al recargar con una elegida sin "Siguiente", sigue elegida;
  - si se acaba el tiempo con una elegida sin "Siguiente", cuenta;
  - los textos nuevos de las confirmaciones.
- También pasan `probar_pwa.py` y `probar_inicio.py`.

## 31 de diciembre de 2026, publicación preparada
Hecho
- Flujo `.github/workflows/publicar.yml` para GitHub Pages, con acciones oficiales en su versión actual y permisos mínimos.
- Vista previa al compartir: título, descripción e imagen propia de 1200 x 630 (`scripts/7_imagen_compartir.py`).
- Pie: fecha del balotario, "Tu avance se guarda solo en este navegador" y "Reportar un error" (Issues).
- Docs sin el nombre del usuario. El historial de Git no se reescribió.
- README con el enlace de la app y al día: qué tiene, publicación, scripts del 1 al 7, pruebas y entorno virtual.

Comprobado
- `probar_pwa.py` y `probar_inicio.py` pasan en la versión compilada. Las etiquetas Open Graph están en el `index.html` compilado, y la imagen está en `dist/` pero no en la precarga.

Pendiente del usuario
- En GitHub: Settings > Pages > Source: "GitHub Actions". Después, push a `main`.

## 31 de diciembre de 2026, para Google
Hecho
- Título y descripción de la página pensados para buscar en Google, sin cambiar el nombre de la app.
- Frase visible arriba del inicio: qué es la app.
- `sitemap.xml` con la dirección de la app y la etiqueta de verificación de Google.

Comprobado
- `probar_pwa.py` comprueba el título, la descripción (155 caracteres como máximo, con las palabras pedidas y sin "oficial"), el sitemap, la frase del inicio y que el nombre de la app instalada no cambió. Pasa junto con `probar_inicio.py`.

Pendiente del usuario
- Tras publicar: en Search Console, verificar la propiedad y enviar `sitemap.xml`.
