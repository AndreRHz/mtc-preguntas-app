import type { Familia } from './tipos'

// Fuentes en docs/findings.md. "examen" es la clave del balotario;
// "manejar" es el límite vigente (D.S. 025-2021-MTC) cuando cambió.
const LIMITES = [
  { id: 'esc', via: 'Zona escolar', examen: 30 },
  { id: 'cal', via: 'Calles y jirones', examen: 40, manejar: 30 },
  { id: 'ave', via: 'Avenidas', examen: 60, manejar: 50 },
  { id: 'exp', via: 'Vías expresas', examen: 80 },
  { id: 'car', via: 'Carretera, en auto, camioneta o moto', examen: 100 },
]

export const velocidad: Familia = {
  id: 'velocidad',
  nombre: 'Límites de velocidad',
  portada: [
    { disco: 30, tam: 78 },
    { disco: 50, tam: 104 },
    { disco: 80, tam: 78 },
  ],
  intro:
    'Máximos en km/h cuando no hay una señal. En calles y avenidas, el simulador oficial todavía usa los límites antiguos.',
  recordar:
    'mientras más gente a pie hay cerca, más bajo es el límite. Para el examen: escolar 30, calle 40, avenida 60, vía expresa 80, carretera 100. Al manejar, calle y avenida bajan 10.',
  ficha: {
    tipo: 'tabla',
    columnas: ['Examen', 'Al manejar'],
    filas: [
      ...LIMITES.map((l) => ({
        id: l.id,
        titulo: l.via,
        detalle: l.manejar ? 'Cambia: la norma bajó 10' : undefined,
        valores: [l.examen, l.manejar ?? l.examen],
      })),
      {
        id: 'min',
        icono: '½',
        titulo: 'Límite mínimo: la mitad del máximo',
        detalle: 'En una vía expresa de 80, el mínimo es 40',
      },
      {
        id: 'sen',
        titulo: 'Si hay una señal, manda la señal',
        detalle: 'Esta tabla se usa cuando no hay señal de velocidad',
      },
    ],
  },
  ejercicio: {
    tipo: 'valores',
    pregunta: '¿Qué límite le toca en el examen?',
    fin: 'Todas en su sitio',
    unidad: 'kilómetros por hora',
    valores: [30, 40, 50, 60, 80, 100],
    elementos: [
      ...LIMITES.map((l) => ({
        texto: l.via,
        valor: l.examen,
        nota: l.manejar ? `Al manejar, hoy es ${l.manejar}.` : undefined,
      })),
      { texto: 'Mínimo en una vía expresa de 80', valor: 40, pista: 'El mínimo es la mitad del máximo.' },
      { texto: 'Mínimo en una carretera de 100', valor: 50, pista: 'El mínimo es la mitad del máximo.' },
    ],
  },
  explicaciones: {
    21: 'Existen los dos límites: el máximo de cada vía y el mínimo, que es la mitad del máximo.',
    54: 'En el examen marca 40: es la clave del balotario y del simulador del MTC. Al manejar, el límite vigente es 30.',
    55: 'En el examen marca 60: es la clave del balotario y del simulador del MTC. Al manejar, el límite vigente es 50.',
    56: 'La vía expresa es la más rápida de la ciudad: 80. El 100 es de carretera.',
    57: 'Donde hay escolares, el límite baja a 30.',
    58: 'En carretera, autos, camionetas y motos llegan a 100. Los buses de pasajeros, a 90.',
    59: 'El mínimo no es un número fijo: es la mitad del máximo de esa vía.',
    74: 'En zona escolar siempre bajas a 30, aunque no veas una señal.',
    160: 'La señal instalada manda sobre el límite general. La tabla solo se usa cuando no hay señal.',
  },
  resaltar: {
    21: ['min'],
    54: ['cal'],
    55: ['ave'],
    56: ['exp'],
    57: ['esc'],
    58: ['car'],
    59: ['min'],
    74: ['esc'],
    160: ['sen'],
  },
  avisos: {
    54: { alternativa: 'a', titulo: '30 es lo que cumples al manejar, pero el examen usa 40' },
  },
}
