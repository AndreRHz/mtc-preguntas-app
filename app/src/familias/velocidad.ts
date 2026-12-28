import type { Familia } from './tipos'

// La app es solo para el examen: valores del balotario. Fuentes en docs/findings.md.
const LIMITES = [
  { id: 'esc', via: 'Zona escolar', limite: 30 },
  { id: 'cal', via: 'Calles y jirones', limite: 40 },
  { id: 'ave', via: 'Avenidas', limite: 60 },
  { id: 'exp', via: 'Vías expresas', limite: 80 },
  { id: 'car', via: 'Carretera, en auto, camioneta o moto', limite: 100 },
]

export const velocidad: Familia = {
  id: 'velocidad',
  nombre: 'Límites de velocidad',
  portada: [
    { disco: 30, tam: 78 },
    { disco: 60, tam: 104 },
    { disco: 80, tam: 78 },
  ],
  intro: 'Máximos en km/h cuando no hay una señal.',
  recordar:
    'mientras más gente a pie hay cerca, más bajo es el límite: escolar 30, calle 40, avenida 60, vía expresa 80, carretera 100.',
  ficha: {
    tipo: 'tabla',
    filas: [
      ...LIMITES.map((l) => ({ id: l.id, titulo: l.via, valor: l.limite })),
      {
        id: 'min',
        valor: '½',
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
    pregunta: '¿Qué límite le toca?',
    fin: 'Todas en su sitio',
    unidad: 'kilómetros por hora',
    valores: [30, 40, 50, 60, 80, 100],
    elementos: [
      ...LIMITES.map((l) => ({ texto: l.via, valor: l.limite })),
      { texto: 'Mínimo en una vía expresa de 80', valor: 40, pista: 'El mínimo es la mitad del máximo.' },
      { texto: 'Mínimo en una carretera de 100', valor: 50, pista: 'El mínimo es la mitad del máximo.' },
    ],
  },
  explicaciones: {
    21: 'Existen los dos límites: el máximo de cada vía y el mínimo, que es la mitad del máximo.',
    54: 'En calles y jirones, el límite es 40: más que en zona escolar (30) y menos que en avenidas (60).',
    55: 'En avenidas, el límite es 60: más que en calles (40) y menos que en vías expresas (80).',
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
}
