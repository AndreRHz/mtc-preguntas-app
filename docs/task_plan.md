# Plan: app para practicar el balotario A-I

## Objetivo
Web instalable (PWA) para aprender las 200 preguntas del balotario A-I del MTC y aprobar el examen de conocimientos. Al fallar, enseña la familia completa, no solo la respuesta correcta.

## Siguiente paso
Fase 5, segunda parte: "¿Estoy listo?" con la probabilidad de aprobar y revisión de diseño. La publicación en GitHub Pages (https://andrerhz.github.io/mtc-preguntas-app/) está preparada: falta que el usuario elija "GitHub Actions" en Settings > Pages y haga push. La copia del avance, la instalación y el uso sin internet ya están. Mientras tanto, el usuario estudia con las 39 familias y los simulacros, y dice si recuerda mejor.

## Fases
### Fase 1. Contenido base (en curso)
- [x] Extraer las 200 preguntas, alternativas y claves del PDF
- [x] Proponer familias para las 200 preguntas
- [x] Revisión del usuario: todo aprobado
- [x] Recortar las 67 imágenes
- [ ] Contrastar las 200 respuestas con el reglamento vigente

Lista cuando: cada pregunta tiene familia aprobada, imagen si le toca y nota interna en `docs/findings.md` si la norma cambió.

### Fase 2. Dos familias de prueba (en curso)
- [x] Ficha, ejercicio y 9 preguntas de "Límites de velocidad"
- [x] Ficha, ejercicio y 9 preguntas de "Ciclistas, peatones y escolares"
- [ ] El usuario estudia con ellas y opina

Lista cuando: el usuario confirma que así recuerda mejor. Si no, se cambia el método antes de seguir.

### Fase 3. Aprender
- [x] App en React con las 2 familias de prueba: ficha, comparar y preguntas
- [x] Ejercicios reutilizables: "llevar a su valor" y "ubicar en una cuadrícula"
- [x] Avance guardado por pregunta: aciertos, fallos y fecha
- [x] "Dominada": acertada a la primera del día en 2 días distintos
- [x] Continuar la ronda si se recarga o se cierra la app
- [x] Tema "Señales verticales" completo: 10 familias desde `datos/fichas/senales-verticales.json` (57 preguntas)
- [x] Ficha "senales" y ejercicio "elegir"
- [x] Inicio agrupado por tema, con el avance de cada tema
- [x] Mensajes que explican "dominada": en camino, por repasar y qué falta
- [x] Dos niveles con nombre: "aprendida" (1 día) y "dominada" (2 o más), con "repásalas mañana" o "toca repasar"
- [x] Comparar sin avanzar solo: "Correcto" y "Siguiente" (también con Enter)
- [x] Orden sin 3 seguidas en la misma posición, también entre familias
- [x] Símbolo por familia en el inicio, con leyenda
- [x] Tema "Semáforos, policía y marcas en la vía": 4 familias desde `datos/fichas/semaforos-policia-marcas.json` (27 preguntas), con dibujos propios (ilus)
- [x] Temas "Preferencia de paso" (4 familias, 16 preguntas) y "Maniobras, giros y estacionamiento" (5 familias, 19 preguntas)
- [x] Inicio con temas que se abren y cierran
- [x] Tema "Licencia, infracciones y alcohol": 4 familias desde `datos/fichas/licencia-infracciones.json` (23 preguntas)
- [ ] Pantallas: temas, familia, ficha, ejercicio y preguntas
- [ ] Practicar por tema o las 200
- [ ] Mis errores, con repaso en días distintos
- [x] Las 39 familias y las 200 preguntas, cada una en una sola familia (9 temas en `datos/fichas/` y 2 familias en `.ts`)

### Fase 4. Simulacro
- [x] 40 preguntas al azar de las 200, 40 minutos, 35 para aprobar, sin ayudas
- [x] Una pregunta a la vez, con cuadrícula del 1 al 40; se puede cambiar la respuesta hasta entregar
- [x] Tiempo con la hora de fin guardada; aviso a los 5 minutos; se entrega solo en 0, también con la app cerrada
- [x] Continuar al recargar; abandonar sin que cuente
- [x] Teclas A, B, C, D y Enter
- [x] Resultado por tema, falladas con su ficha e historial de intentos
- [x] Al entregar se anota en el avance, una sola vez, con la regla de la primera respuesta del día
- [x] Como el examen real: sin volver atrás ni pasar sin responder; "Entregar" solo en la 40
- [x] Dos modos: "Al azar" y "Equilibrado" (por tema y familia)

Fuera de esta versión:
- Aviso al salir de la página: no hace falta, el intento se guarda y se puede continuar.

### Fase 5. Cierre
- [ ] "¿Estoy listo?" con la probabilidad de aprobar
- [x] Copia del avance: guardar, restaurar con resumen y confirmación, y deshacer
- [x] Instalación (manifest e iconos propios) y uso sin internet tras la primera visita
- [x] Aviso "Hay una versión nueva" con "Actualizar", sin recargar solo
- [x] Funciona en una subcarpeta
- [x] Publicación preparada: flujo de GitHub Pages, vista previa al compartir y pie con fecha del balotario y "Reportar un error"
- [ ] Revisión de diseño, pruebas y publicación (el usuario activa Pages y hace push)

## Fuera de la primera versión
Cuentas de usuario, servidor, otras categorías de licencia y tiendas de apps.
