import type { Familia } from './tipos'

// Fuentes en docs/findings.md (señales P-46, P-48 y P-49 del balotario).
const QUIEN = ['Ciclistas', 'Peatones', 'Escolares']
const DIBUJO = ['Sin líneas', 'Con líneas', 'Con flecha']
const SIGNIFICA = ['están en la zona', 'te acercas al cruce', 'el cruce está aquí']
const SENALES = [
  'Ciclistas en la vía',
  'Proximidad a un cruce de ciclovía',
  'Ubicación de un cruce de ciclistas',
  'Zona con presencia de peatones',
  'Proximidad a un cruce peatonal',
  'Ubicación de un cruce peatonal',
  'Zona escolar',
  'Proximidad a un cruce escolar',
  'Ubicación de un cruce escolar',
]
const POR_COLUMNA = [
  'No tiene líneas: avisa que están en la zona, no que haya un cruce.',
  'Tiene líneas en el dibujo, pero no flecha: el cruce está más adelante.',
  'La flecha señala el lugar exacto: el cruce está aquí.',
]
const mayuscula = (s: string) => s[0].toUpperCase() + s.slice(1)

// Pregunta 120 + i corresponde a la celda i.
const NUMEROS = SENALES.map((_, i) => 120 + i)

export const ciclistas: Familia = {
  id: 'ciclistas',
  nombre: 'Ciclistas, peatones y escolares',
  portada: [
    { img: 120, alto: 110 },
    { img: 128, alto: 150 },
    { img: 123, alto: 110 },
  ],
  intro: 'Son 9 señales, pero solo 2 ideas: quién aparece y dónde está el cruce.',
  recordar:
    'primero mira quién aparece y luego busca líneas y flecha. No necesitas el código: el dibujo te da la respuesta.',
  ficha: {
    tipo: 'cuadricula',
    columnas: DIBUJO.map((d, i) => ({ titulo: `${d}: ${SIGNIFICA[i]}`, corto: mayuscula(SIGNIFICA[i]) })),
    filas: QUIEN,
    celdas: SENALES.map((texto, i) => ({
      id: String(NUMEROS[i]),
      img: NUMEROS[i],
      alt: `${QUIEN[Math.floor(i / 3)]}, ${DIBUJO[i % 3].toLowerCase()}`,
      texto,
    })),
  },
  ejercicio: {
    tipo: 'cuadricula',
    pregunta: '¿En qué casilla va esta señal?',
    fin: 'Las 9 señales en su sitio',
    pistasFila: [
      'Mira quién aparece: es una bicicleta.',
      'Mira quién aparece: es una persona sola.',
      'Mira quién aparece: son dos escolares.',
    ],
    pistasColumna: [
      'No tiene líneas ni flecha. Prueba otra columna.',
      'Tiene líneas, pero no flecha. Prueba otra columna.',
      'Tiene flecha. Prueba otra columna.',
    ],
  },
  explicaciones: Object.fromEntries(NUMEROS.map((n, i) => [n, POR_COLUMNA[i % 3]])),
  resaltar: Object.fromEntries(NUMEROS.map((n) => [n, [String(n)]])),
}
