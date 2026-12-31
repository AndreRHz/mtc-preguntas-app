# Hallazgos y decisiones

## Decisiones
| Decisión | Motivo |
|---|---|
| PWA y no app solo Android | Funciona en Android, iPhone y PC, y se publica sin tienda |
| Sin login ni servidor | No hace falta: el avance se guarda en el dispositivo |
| Solo para el examen (28 de diciembre de 2026) | Se enseña un valor: la clave del balotario. Antes se mostraba también "Al manejar"; se quitó de toda la app |
| Fichas nuevas en `datos/fichas/*.json`, cargadas tal cual | El contenido se revisa fuera del código. TypeScript revisa la forma y `pruebas/validar_fichas.py`, el contenido |
| Ficha "senales" | Grupos con título e idea; cada señal con imagen (si tiene), dibujo, significado y "ojo". `resaltar` marca una señal o un grupo entero |
| Ejercicio "elegir" | Opciones siempre mezcladas (en el JSON la correcta va primera). Al fallar: pista, otro intento y el elemento vuelve al final, mezclado otra vez. Termina cuando cada uno se acierta al primer intento |
| Imágenes anchas encima del texto | Si la imagen es 1,4 veces más ancha que alta (hoy la 32, 141 y 197), va a lo ancho; si no, pequeña a la izquierda. Se decide por la proporción, no por el número |
| Inicio por tema | Con 12 familias, filas compactas agrupadas por tema y el avance de cada tema |
| Una sola carga para todos los JSON (`familias/fichas.ts`) | Un tema nuevo es una línea: importar su JSON y sumarlo en `ARCHIVOS`. `validar_fichas.py` avisa si un JSON de `datos/fichas/` no está ahí |
| Dibujos propios ("ilus") en `datos/ilustraciones/<nombre>.svg` | Para lo que el balotario no dibuja o dibuja mal (luces, líneas). Van en señales, elementos del ejercicio y portada (un número es una imagen; un texto, un dibujo). Vite los toma de `datos/` al compilar, sin script de copia. Traen su propio fondo, así que se ven igual en claro y oscuro |
| Dibujos a 128 px en la ficha | En las líneas hay que distinguir de qué lado está cada una. La prueba exige 120 px o más |
| Grupos sin señales | Solo título e idea, sin cuadrícula vacía. Se resaltan igual que los demás |
| `build.assetsInlineLimit: 0` en Vite | Un SVG de menos de 4 KB se incrustaría en el código y perdería su nombre de archivo, que las pruebas buscan |
| Temas que se abren y cierran en el inicio | Con 25 familias la lista es larga en el celular. Cerrado, el tema muestra nombre, avance y barra. Al abrir o recargar la app se abre el primer tema con preguntas por repasar; si no hay, el primero con aprendidas; si tampoco, el primero sin terminar (si todo está dominado, el primero). Al volver de una familia se abre su tema y la pantalla queda a su altura, con el foco en ella. Qué temas abriste no se guarda |
| Enseñar por familias | Las opciones revisadas suelen mostrar solo la correcta; es el diferencial del proyecto |
| Empezar con dos familias | Probar el método antes de escribir todas las fichas |
| Stack propuesto: React, TypeScript, Vite, Tailwind, shadcn/ui | Preguntas en un JSON, sin base de datos |
| Organización con tres archivos | Método de planning-with-files, sin instalar la skill |
| La app lee `datos/preguntas.json` sin copiarlo | Una sola fuente. Vite lo incluye al compilar; en desarrollo lo permite `server.fs.allow` |
| Cada familia es solo datos (`app/src/familias/`) | Los ejercicios son componentes comunes. Una familia nueva con un ejercicio existente no necesita código |
| Dos ejercicios, por ahora | "Llevar cada elemento a su valor" (velocidad) y "ubicar en una cuadrícula" (señales) |
| Imágenes de la app con `scripts/5_imagenes_app.py` | Recorta solo una lista fija (120 a 128); otras imágenes no tienen código debajo y se dañarían |
| Fuente Overpass instalada, no desde Google | Para que funcione sin internet cuando sea PWA |
| Direcciones como `#/velocidad/preguntas` | El botón "atrás" del celular funciona sin librería de rutas |
| PWA con vite-plugin-pwa 2.0.0 | Su `peerDependencies` acepta `vite ^8.0.0` (el proyecto usa 8.4.6) y compila sin cambios. `npm audit` marca avisos moderados en `glob` y `minimatch`, que vienen de workbox-build: solo se usan al compilar y no llegan a la app |
| Iconos propios con `scripts/6_iconos.py` | El rombo amarillo con la "A" del favicon, sin logos del MTC: 192, 512, 512 maskable (fondo tinta, rombo al 72 % para que entre en el círculo) y 180 para iPhone (con fondo, porque iPhone no usa transparencia) |
| Simulacro en `#/simulacro` y `#/simulacro/resultado` | Un solo modo, al azar. El resultado se ve hasta que empieza otro intento; al ir a una ficha y volver (atrás o "Volver al resultado") sigue ahí |

## Avance guardado
- Clave `balotario-a1-avance` en el navegador, con `version: 2`.
- Por pregunta: `aciertos`, `fallos`, `ultima` (fecha y hora ISO) y `diasBien`. Se cuentan todas las respuestas, también las repeticiones dentro de una ronda.
- `diasBien`: días en que la primera respuesta del día fue correcta. Si la primera respuesta de un día es incorrecta, vuelve a 0. Las demás respuestas del día no lo cambian.
- El día es el del reloj del celular (fecha local), no UTC. En Lima, una respuesta a las 10 p. m. es del mismo día aunque en UTC ya sea el siguiente.
- Dos niveles: dominada, `diasBien` de 2 o más; aprendida, 1 (antes se llamaba "en camino"; solo cambió el nombre, no la regla ni lo guardado). Por repasar: ya respondida, con `diasBien` 0. Sin responder: no está en el avance.
- Mensajes (la regla no cambia, solo se explica):
  - El inicio dice: "Aprendida: la aciertas a la primera. Dominada: la aciertas a la primera también otro día." Debajo, la leyenda de los símbolos.
  - Familia y tema: "Dominas X de N" (o "N preguntas" si no domina ninguna), "Y aprendidas" y "Z por repasar". No se muestran cuentas en 0.
  - En la fila de la familia y en el resultado, las aprendidas llevan qué hacer: si todas se acertaron hoy, "repásalas mañana"; si alguna fue otro día, "toca repasar". El día sale de `ultima`: en una aprendida, la última respuesta es del día en que se acertó. La línea del tema y la copia solo cuentan.
  - Resultado con fallos: hoy ya no cuentan aunque las acierte al repetir; mañana debe acertarlas a la primera. "Repetir solo las que fallé" es práctica: no cambia el avance de hoy.
  - Resultado sin fallos: cuántas están dominadas, aprendidas y por repasar, y qué le falta a cada grupo. "Dominas toda la familia" solo si las N lo están.
  - Si la pregunta fallada sigue con días a favor (`diasBien` > 0), el fallo no fue la primera respuesta del día: el resultado dice que fue práctica y que su avance se mantiene. Si se mezclan los dos casos, cada fallo de práctica lleva "Fue práctica". Se deduce del avance, sin guardar nada nuevo.
  - En Overpass el "·" queda pegado a lo que sigue: lleva un margen propio (`componentes/Separados.tsx`).
- Conversión de la versión 1: se conservan aciertos, fallos y fecha. La v1 no sabía en cuántos días se acertó, así que `alPrimero` pasa a 1 día y lo demás a 0. Se guarda convertido al abrir la app.
- `rondas`: la ronda sin terminar de cada familia (preguntas pendientes, resueltas, falladas, orden de las alternativas y respuesta elegida). Se retoma al recargar o volver a la familia, con el aviso "Sigues la ronda que dejaste" y la opción "Empezar de nuevo". Se borra al terminarla o al empezar otra.
- Varias pestañas: cada cambio parte de lo último guardado en el dispositivo, no de lo que la pestaña leyó al abrirse. Si otra pestaña guarda, esta se pone al día sola (evento `storage`). Si guardar falla (sin espacio), se sigue con lo que hay en memoria.
- Dos pestañas con la misma familia comparten una sola ronda guardada: queda la última que respondió.
- El avance del prototipo no se traslada: estaba en otra dirección y con otro formato.

## Simulacro
- Clave propia `balotario-a1-simulacro`, con `version: 1`: el intento en curso (`intento`) y los entregados (`historial`, del más reciente al más antiguo). El avance (`balotario-a1-avance`) no cambia de formato.
- Intento: `id`, `modo`, `inicio`, `fin` (inicio + 40 minutos), las 40 `preguntas`, el `orden` de las alternativas de cada una, las `respuestas` (índice de la alternativa original) y `pos` (la pregunta que se ve). Las horas son milisegundos. Lo entregado también guarda `modo`.
- Dos modos, a elegir en las reglas, cada uno con una frase:
  - "Al azar": 40 distintas, mezclando las 200.
  - "Equilibrado" (`sortearEquilibrado`): mezcla los temas, las familias dentro de cada tema y las preguntas dentro de cada familia, y las pone en una sola lista. Elige un inicio al azar de 0 a 4 y toma una de cada 5; después mezcla las 40, para que no salgan agrupadas. Como cada tema y cada familia quedan juntos en la lista, de cada uno salen su tamaño ÷ 5, redondeado hacia arriba o hacia abajo.
  - `modo` es un campo nuevo sin subir `version`: lo guardado antes, y las copias antiguas, no lo traen y cuentan como "Al azar". La copia acepta `azar` o `equilibrado`, y rechaza otro valor como dañado.
  - Las reglas dejan marcado el modo del último intento. El modo se ve en el resultado y en "Tus intentos". El orden de las alternativas sale de `ordenAlternativas` al empezar y se guarda: no cambia aunque se recargue.
- Sin ayudas hasta entregar: no se ve si acertó, ni explicación, ficha, tema o familia. La alternativa elegida se marca en amarillo, no en verde ni rojo.
- Tiempo: lo que queda es `fin` menos la hora actual, recalculado cada segundo y al volver a la app. Sigue bien si se recarga o se bloquea el celular. A los 5 minutos o menos sale un aviso (`role="alert"`).
- En 0 se entrega solo, en cualquier pantalla de la app: el simulacro vive en `App.tsx`. Si el tiempo terminó con la app cerrada, se entrega al abrirla.
- Como el examen real: una a la vez, sin volver atrás ni pasar sin responder. No hay "Anterior" y la cuadrícula ("Tu avance en el simulacro", separada por una línea) solo informa: no son botones. "Siguiente" está desactivado hasta elegir. La respuesta se puede cambiar hasta pulsar "Siguiente".
- "Entregar" aparece solo en la 40, ya respondida, y pide confirmación: "¿Seguro que quieres entregar? Después no podrás cambiar tus respuestas.", con "Sí, entregar" y "No, volver a la pregunta 40". Abandonar: "No, seguir con el simulacro".
- El avance que se ve (barra, "N de 40 respondidas", celdas marcadas y la tarjeta del inicio) cuenta las preguntas ya pasadas con "Siguiente" (`pos`): en la 1 está en 0 y en la 40 muestra 39 hasta entregar. La respuesta elegida se guarda al instante: si se recarga o se acaba el tiempo, cuenta igual. Si se acaba el tiempo, las que faltan cuentan como error y no cambian el avance.
- Al recargar sigue en `pos`. Un intento de la versión anterior con preguntas saltadas antes de `pos` sigue en la primera sin responder (`sinSaltos`, al leer; no cambia el formato).
- Resultado, en este orden: nota (y modo), por tema, para repasar, "Tus intentos", "Hacer otro simulacro" (lleva a las reglas, para elegir el modo) y "Ver las familias".
- Abandonar pide confirmación y borra el intento sin que cuente.
- Teclado: A, B, C y D eligen y Enter pasa a la siguiente, solo si ya hay respuesta. Enter mantenido pasa una sola. Si el foco está en la alternativa ya elegida, Enter también pasa a la siguiente. En los demás botones (otra alternativa…), Enter solo activa ese botón. Ninguna tecla vuelve atrás. Al cambiar de pregunta el foco sale de las alternativas, para que otro Enter no elija una sin querer. En la 40, Enter no entrega. Con una confirmación abierta, las letras no cambian la respuesta y el foco va al texto de la confirmación.
- Al entregar, cada respondida pasa por `anotar` con la hora del fin del intento (al entregar, o `fin` si se acabó el tiempo). Así cuenta en el día del examen, no en el día en que se abre la app.
- Si una pregunta ya tiene una respuesta posterior a esa hora (`ultima` más reciente), solo suma el acierto o el fallo: no cambia `diasBien` ni pone una fecha anterior en `ultima` (`anotarEn` en `lib/avance.ts`).
- Una sola anotación: antes de anotar se vuelve a leer lo guardado; si el intento ya no está en curso, no se hace nada. Primero se pasa al historial y después se anota: si algo falla en medio, no se anota, pero nunca dos veces. Con `navigator.locks` dos pestañas no entregan a la vez. `navigator.locks` solo existe en HTTPS y localhost: abierta por la red de la casa (`http://192.168…`) se entrega sin candado, con la misma lectura previa.
- Si localStorage no guarda (sin espacio o modo privado), el intento sigue en memoria, como el avance: cada cambio parte de lo que hay en memoria y no de lo guardado. Se avisa: "Este navegador no está guardando. Si cierras la app, pierdes el intento."
- Al entregar, solo se anota en el avance si, al leer de nuevo, el intento ya está en el historial guardado y ya no en curso. Si guardar falló, se muestra el resultado con el aviso de que no queda en el historial ni contó para el avance, y no sale en "Tus intentos". El intento sigue guardado como estaba: al recargar reaparece y, al entregarlo, cuenta una sola vez.
- Inicio: una tarjeta arriba de los temas. Sin intento, las reglas en una línea y la nota del último; con uno en curso, el tiempo que queda y "Continuar el simulacro".

## Copia del avance
- "Tu avance", al final del inicio: "Guardar una copia" y "Restaurar una copia".
- El archivo `balotario-a1-copia-AAAA-MM-DD.json`, con el día del reloj del celular (`diaLocal`), no el de UTC, trae `app: "balotario-a1"`, `version: 1`, `fecha`, `avance` (tal cual, v2) y `simulacro` (tal cual, con el intento en curso si hay). Se copia lo que tiene la app en memoria, así sirve aunque el navegador no esté guardando.
- Restaurar revisa el archivo antes de cambiar nada (`lib/copia.ts`): que sea JSON, de esta app, de una versión que la app entiende, y que cada pregunta, respuesta, ronda e intento tenga la forma correcta.
- Si no sirve, dice por qué y no cambia nada: dañado, de otra app o de una versión más nueva. Una copia con avance v1 se convierte con `migrar`.
- Antes de confirmar, muestra la fecha de la copia y, de la copia y de lo de ahora, lo mismo que el inicio: "Dominas X de 200", "Y aprendidas" y "Z por repasar", sin cuentas en 0 ("Ninguna pregunta practicada" si no hay nada). Además, los simulacros y si hay uno en curso. Avisa que reemplaza todo.
- Si la copia trae un simulacro con el tiempo vencido, lo dice: se entrega al restaurar, con su hora de fin, y se anota una sola vez (la misma entrega de siempre).
- Restaurar escribe `balotario-a1-deshacer` (lo de antes), el avance y el simulacro. Vuelve a leerlos y, si algo falla o no quedó igual, devuelve las tres claves a como estaban.
- La pestaña que restaura también se pone al día: el evento `balotario-a1-restaurado` hace que `useAvance` y `useSimulacro` vuelvan a leer lo guardado, y App descarta lo abierto (una ronda). El evento `storage` solo llega a las otras pestañas.
- "Deshacer la última restauración" pide confirmación y avisa que se borra lo practicado después de restaurar. Usa la misma escritura segura y borra `balotario-a1-deshacer`.
- Tras el primer guardado del avance se pide `navigator.storage.persist()`, una vez, para que el navegador no lo borre por falta de espacio. Si no existe o lo niega, la app sigue igual.

## Instalación y uso sin internet
- vite-plugin-pwa con `registerType: 'prompt'`: nunca recarga solo. Si hay una versión nueva, una franja fija abajo dice "Hay una versión nueva" con "Actualizar", también durante un simulacro. Solo al tocar "Actualizar" se recarga. El avance y el simulacro están en localStorage y no se pierden. La app busca versiones nuevas al abrirse y cada hora.
- Precache de todo lo compilado: el código (con las 200 preguntas y las fichas), las imágenes de `img/`, los dibujos, las fuentes Overpass, los iconos y el manifest. Unos 3,4 MB. Tras la primera visita con internet, todo funciona sin conexión.
- En `npm run dev` no se activa (`devOptions.enabled: false`).
- Manifest: "Practica tu balotario A-I", nombre corto "Balotario A-I", amarillo `#ffc20e`. `start_url` y `scope` son `./` y `base` es `./`: funciona en una subcarpeta, como `usuario.github.io/mtc-preguntas-app/`.
- iPhone: `apple-touch-icon.png` y `apple-mobile-web-app-title`.

## Orden de las alternativas
- El campo `fijo` marca 96 preguntas, pero incluye frases con "todas las" en medio (85, 87). La app no lo usa.
- La app sigue la regla de CLAUDE.md: si una alternativa cita letras ("a y c son correctas"), no se mezcla. Pasa solo en la 19, 27 y 83. La expresión usa límites con `\p{L}` y la bandera `u`: con `\b`, JavaScript no reconoce las tildes y en la 96 leía "vía y a los peatones" como "a y a", así que no se mezclaba. `probar_comparar.py` lo comprueba en la app: tras varias visitas a cada una de las 200, solo esas 3 mantienen su orden, y todas las opciones de "elegir" se mezclan.
- "Todas…" y "Ninguna…" al inicio de la alternativa van al final; el resto se mezcla.

## Comparar, orden de las alternativas y símbolos del inicio
- Comparar (los 3 ejercicios): al acertar no se avanza solo. La opción queda en verde, con un ✓, el mensaje dice "Correcto" (o "Correcto. Esta vuelve al final." si falló antes en "elegir") y aparece "Siguiente", que toma el foco. Enter también pasa. Mientras se ve "Correcto", las otras opciones quedan desactivadas. Al pasar, no queda el mensaje anterior ni la pista.
- El último acierto ya guarda el ejercicio como hecho, antes de "Siguiente": si se cierra la app viendo "Correcto", queda hecho.
- Enter mantenido: se ignoran las repeticiones de tecla (`e.repeat`), en Comparar y en Preguntas. Así no se elige y se salta "Siguiente" de golpe (`componentes/ejercicios/teclas.ts`).
- Mensaje: una sola región `aria-live` que cambia de la pista a "Correcto", para que el lector de pantalla la lea.
- Elementos de "elegir" con `pregunta` propia: se muestra en lugar de la pregunta del ejercicio. El validador revisa que no esté vacía y avisa de campos desconocidos.
- Orden: en Comparar ("elegir") y en Preguntas, la correcta no queda más de 2 veces seguidas en la misma posición. Se mezcla con azar y, si repetiría por tercera vez, se cambia con otra mezclable. Las que no se pueden mover (orden fijo porque citan letras, o la correcta es "Todas…"/"Ninguna…") pueden repetir.
- La memoria de las 2 últimas posiciones va en `sessionStorage` (`balotario-a1-posiciones`), una para Comparar y otra para Preguntas: sirve entre una familia y otra, y no toca el avance. Se anota al mostrar cada pregunta. El simulacro sigue con azar puro.
- Las opciones de "elegir" siguen la regla de las preguntas: "Todas…" y "Ninguna…" al final (hoy solo "Ninguna: no hay prueba", en alcohol).
- Símbolo de cada familia en el inicio, a la derecha y centrado en vertical, por prioridad:
  1. X roja: alguna por repasar.
  2. Reloj naranja: sin empezar o con alguna sin responder.
  3. Doble check verde: todas dominadas.
  4. Check verde: todas respondidas y ninguna por repasar.
- Las prioridades 3 y 4 van en ese orden porque "todas dominadas" también cumple la regla del check simple.
- Cada símbolo tiene otra forma, así no depende solo del color, y un texto para lectores de pantalla dentro del botón. Los colores tienen contraste de 4,5 o más sobre la fila, en claro y oscuro (`--simbolo-*` en `index.css`).

## Sobre el balotario
- El PDF es de enero de 2018 y es el que publica gob.pe.
- Las 200 preguntas tienen el mismo "tema" en el PDF. Los 9 temas y 39 familias son propuesta nuestra.
- 67 preguntas tienen imagen. La 140 y la 141 tienen el mismo enunciado y se distinguen solo por la imagen.
- La 87 (alternativa c) y la 153 (alternativa b) están cortadas en el PDF. Se completaron con otras fuentes, no con el PDF, en `COMPLETAR` de `scripts/2_asignar_familias.py` (así no se pierden al regenerar `preguntas.json`): 153 b) "…siempre y cuando sea por un breve período de tiempo." y 87 c) "…a una velocidad no mayor a 20 km/h.". En la 87 una fuente dice 30 km/h; no cambia la clave (d). El script comprueba que el texto completo empiece con lo que trae el PDF.
- El simulador menciona primeros auxilios, pero no hay preguntas de eso.
- En 96 preguntas no se puede mezclar libremente el orden, por alternativas como "todas" o "ninguna".

## Señales verticales
- Fuente: Balotario A-I y Manual de Dispositivos de Control de Tránsito Automotor para Calles y Carreteras, R.D. 26-2024-MTC/18 (secciones 2.10.1, 2.10.2 e informativas). Está en el campo `fuente` de `datos/fichas/senales-verticales.json`.
- Las preguntas 28 (P-22C) y 50 (P-17A) dicen "señal vertical reglamentaria", pero las dos son preventivas (código P). La app respeta la clave del balotario y las enseña en "Forma y estado de la vía", con las preventivas.
- Muchas imágenes traen el código impreso (P-60, R-30F…). Se dejan así porque también aparecen en las preguntas del balotario.

## Semáforos, policía y marcas en la vía
- Fuentes (campo `fuente` de `datos/fichas/semaforos-policia-marcas.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (arts. 2, 38, 49, 57 y 58); Manual de Dispositivos de Control de Tránsito Automotor, R.D. 26-2024-MTC/18 (capítulo 3).
- El dibujo de la pregunta 200 viene incompleto en el balotario: solo muestra la parte discontinua. La ficha usa un dibujo propio (`inicio-no-adelantar`).
- Las preguntas 10, 84, 93 y 97 siguen la clave del balotario, sin confirmarla en la norma.
- La 93 también tiene imagen en el balotario, pero es muy pequeña; la ficha usa el dibujo `flechas-inclinadas`.
- Revisado contra preguntas.json, familias.json y los dibujos: sin errores. Las 27 explicaciones siguen la clave.

## Preferencia de paso
- Fuentes (campo `fuente` de `datos/fichas/preferencia-de-paso.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (arts. 125, 178, 179, 181, 183 a 187, 192 y 208).
- Revisado contra preguntas.json, familias.json y los dibujos: sin errores. Las 16 explicaciones siguen la clave.

## Maniobras, giros y estacionamiento
- Fuentes (campo `fuente` de `datos/fichas/maniobras.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (arts. 2, 24, 98, 125, 145, 149, 154, 169, 170, 198, 199, 202, 207, 215, 219, 230 y 239).
- Revisado contra preguntas.json, familias.json y los dibujos: sin errores. Las 19 explicaciones siguen la clave.
- El grupo "Dónde está prohibido estacionar" decía "A 1 metro de un paso peatonal también está prohibido", pero la pregunta 163 dice "después de 1 metro". El usuario lo cambió (29 de diciembre de 2026) a "Cerca de un paso peatonal también está prohibido: dejar 1 metro no basta".

## Licencia, infracciones y alcohol
- Fuentes (campo `fuente` de `datos/fichas/licencia-infracciones.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (arts. 94, 107, 109, 130, 132, 144, 299, 312, 313 y 317, y cuadro de infracciones M.1 a M.4, G.9, G.14, G.24, G.25, G.38, G.61, L.6 y L.7); Reglamento de Licencias, D.S. 007-2016-MTC (arts. 9, 13, 19, 22, 25 y 33).
- El plazo de 24 meses de la pregunta 47 (100 puntos en 24 meses, suspensión) sigue la clave del balotario, sin confirmarlo en la norma.
- La pregunta 19 tiene la alternativa "a y c son correctas": no se mezcla.
- Revisado contra preguntas.json, familias.json y los dibujos: las 23 explicaciones siguen la clave. `mototaxi.svg` ya muestra una mototaxi de tres ruedas (el usuario lo reemplazó el 29 de diciembre de 2026).

## Luces (tema "Velocidad y luces")
- Fuentes (campo `fuente` de `datos/fichas/luces.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (arts. 148, 152, 153, 210 y 225).
- "Límites de velocidad" sigue en `app/src/familias/velocidad.ts`; el JSON trae las otras 2 familias del tema.

## Conducción segura
- Fuentes (campo `fuente` de `datos/fichas/conduccion-segura.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (arts. 2, 85, 86, 89, 96, 97, 98, 106-G, 124, 130, 132 y 228).
- La pregunta 166 (emisiones prohibidas sobre el límite máximo) sigue la clave del balotario, sin confirmarla en la norma.
- La 83 tiene la alternativa "a y b son correctas": no se mezcla.

## Documentos, SOAT y accidentes
- Fuentes (campo `fuente` de `datos/fichas/documentos-soat-accidentes.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (art. 91); Reglamento del SOAT, TUO D.S. 024-2002-MTC; Revisión Técnica Vehicular, gob.pe/397.
- La pregunta 172 (la placa autoriza la circulación) sigue la clave del balotario, sin confirmarla en la norma.

## Partes de la vía
- Fuentes (campo `fuente` de `datos/fichas/partes-de-la-via.json`): Balotario A-I; Reglamento Nacional de Tránsito, TUO D.S. 016-2009-MTC (art. 2).

## Las 200 preguntas
- Los 4 últimos JSON (luces, conducción segura, documentos y partes de la vía) se revisaron contra la clave y los dibujos: sin errores. Las 40 explicaciones siguen la clave.
- `validar_fichas.py` comprueba que la app tenga las 39 familias de familias.json y que cada una de las 200 preguntas esté en una sola familia.

## Señales de ciclistas, peatones y escolares
- El dibujo basta, sin mirar el código. Sin líneas: zona. Con líneas: te acercas a un cruce. Con flecha: el cruce está ahí.
- Estas señales son verde limón, no amarillas. Las escolares tienen forma de casa.

## Normas que cambiaron (referencia interna, no se muestra en la app)
- D.S. 025-2021-MTC: 30 km/h en calles y jirones, 50 km/h en avenidas. El balotario marca 40 (pregunta 54) y 60 (pregunta 55), y el simulador oficial del MTC también (lo comprobó el usuario el 28 de diciembre de 2026).
- Fuente: https://www.gob.pe/26617-nuevos-limites-de-velocidad-en-zonas-urbanas-a-nivel-nacional
- La app enseña solo los valores del examen: escolar 30, calles y jirones 40, avenidas 60, vías expresas 80, carretera 100.

## Sobre el examen
- 40 preguntas, 40 minutos, 35 correctas. Fuente: https://sierdgtt.mtc.gob.pe/
- No hay un porcentaje oficial por tema; otras webs dicen que salen al azar.
- Si fallas todas las que no sabes: con 180 dominadas apruebas 82% de las veces, con 185, 95%.

## Preguntas abiertas
- ¿El examen presencial usa las mismas claves que el simulador en la 54 y la 55? El usuario lo consulta en su centro de evaluación.
- ¿Hay más respuestas desfasadas? Falta contrastar 194. Ya se revisaron los límites máximos (54 a 58 y 74), pero no el mínimo (59).
- ¿Cuándo es el examen del usuario?

## Publicación
- GitHub Pages en https://andrerhz.github.io/mtc-preguntas-app/, con `.github/workflows/publicar.yml`: en cada push a `main`, `npm ci` y `npm run build` en `app/`, y publica `app/dist`.
- Acciones oficiales, comprobadas el 31 de diciembre de 2026: `actions/checkout@v7`, `actions/setup-node@v7` (Node 26, como en el computador del usuario), `actions/upload-pages-artifact@v5` y `actions/deploy-pages@v5`. Sin `actions/configure-pages`: la app ya usa rutas relativas (`base: './'`) y no necesita leer la configuración de Pages.
- Permisos mínimos: el flujo solo lee el repositorio (`contents: read`). Solo el trabajo que publica tiene `pages: write` e `id-token: write`. `checkout` sin guardar credenciales.
- En GitHub hay que elegir una vez Settings > Pages > Source: "GitHub Actions".
- `package-lock.json` ya trae los paquetes nativos de Linux (rolldown, lightningcss, tailwind, oxlint), así que `npm ci` funciona en el servidor de GitHub.
- Vista previa al compartir (Open Graph) en `app/index.html`. La imagen es `app/public/compartir.png`, de 1200 x 630. La genera `scripts/7_imagen_compartir.py`, con el rombo de los iconos y la fuente de la app, sin logos del MTC. La dirección de la imagen es absoluta, porque las redes sociales no aceptan una relativa. No se guarda para el uso sin internet (`globIgnores`).
- Pie de todas las pantallas: la fecha del balotario (enero de 2018), "Tu avance se guarda solo en este navegador" y "Reportar un error", que abre los Issues del repositorio en otra pestaña.
- Para Google: el título de la página es "Simulacro de examen de manejo A1 Perú: 200 preguntas del balotario", y la descripción tiene 151 caracteres e incluye "examen de conocimientos", "brevete A-I" y "gratis", sin decir que sea oficial. El nombre de la app ("Practica tu balotario A-I") y el de la app instalada ("Balotario A-I") no cambian. Open Graph mantiene su título.
- Arriba del inicio, una frase dice qué es: "Simulacro y práctica gratis del examen de conocimientos para el brevete A1 (A-I) en Perú."
- `app/public/sitemap.xml` tiene la única dirección. No se guarda para el uso sin internet: es xml, fuera de `globPatterns`. No hay `robots.txt`: en una página de proyecto de GitHub Pages, Google lo busca en la raíz de andrerhz.github.io, no en la subcarpeta. El sitemap se envía a mano en Search Console.
- Verificación de Google Search Console: etiqueta `google-site-verification` en el `<head>` de `app/index.html`.
