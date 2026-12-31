import type { Pregunta } from '@/datos/preguntas'

export function mezclar<T>(lista: readonly T[]): T[] {
  const a = [...lista]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

/** Alternativas que nombran otras por su letra, como "a y c son correctas". Con \p{L} y la bandera u, porque \b no reconoce las tildes ("vía y a los" no es "a y a"). */
const CITA_LETRAS = /(?<!\p{L})[a-d] y [a-d](?!\p{L})|(?<!\p{L})[a-d]\)/iu
const VA_AL_FINAL = /^(Todas|Ninguna)/i

/**
 * Orden de unas alternativas (índices de la original), con azar puro.
 * Si alguna cita letras, no se mezcla. "Todas…" y "Ninguna…" van al final.
 */
function ordenTextos(textos: readonly string[]): { orden: number[]; movibles: number } {
  const indices = textos.map((_, i) => i)
  if (textos.some((a) => CITA_LETRAS.test(a))) return { orden: indices, movibles: 0 }
  const alFinal = indices.filter((i) => VA_AL_FINAL.test(textos[i]))
  const resto = indices.filter((i) => !alFinal.includes(i))
  return { orden: [...mezclar(resto), ...alFinal], movibles: resto.length }
}

/** Orden de las alternativas de una pregunta, con azar puro (lo usa el simulacro). */
export const ordenAlternativas = (p: Pregunta): number[] => ordenTextos(p.alternativas).orden

// ---------- Sin 3 seguidas en la misma posición ----------

/** Cada serie recuerda dónde quedó la correcta en las últimas preguntas que se mostraron. */
export type Serie = 'preguntas' | 'comparar'
type Vista = { clave: string; pos: number }
const CLAVE_POSICIONES = 'balotario-a1-posiciones'
const MAX_SEGUIDAS = 2

/** Se guarda en sessionStorage: dura mientras la pestaña siga abierta, entre una familia y otra. */
function leer(): Record<Serie, Vista[]> {
  try {
    const g = JSON.parse(sessionStorage.getItem(CLAVE_POSICIONES) ?? 'null')
    if (g && Array.isArray(g.preguntas) && Array.isArray(g.comparar)) return g
  } catch {
    // sin sessionStorage: se recuerda solo en memoria
  }
  return memoria
}
let memoria: Record<Serie, Vista[]> = { preguntas: [], comparar: [] }

/**
 * Anota dónde quedó la correcta de lo que se está mostrando. La clave distingue
 * cada aparición; si llega dos veces seguida (React la anota dos veces en desarrollo), cuenta una.
 */
export function anotarPosicion(serie: Serie, clave: string, pos: number) {
  const todo = leer()
  const lista = todo[serie]
  if (lista.at(-1)?.clave === clave) return
  memoria = { ...todo, [serie]: [...lista, { clave, pos }].slice(-MAX_SEGUIDAS) }
  try {
    sessionStorage.setItem(CLAVE_POSICIONES, JSON.stringify(memoria))
  } catch {
    // queda en memoria
  }
}

/**
 * Mezcla como ordenTextos, pero si la correcta quedaría por tercera vez seguida en
 * la misma posición, la cambia de lugar con otra mezclable. Si la correcta no se
 * puede mover (orden fijo, o es "Todas…"/"Ninguna…"), se deja donde está.
 */
export function ordenSinRacha(serie: Serie, textos: readonly string[], correcta: number): number[] {
  const { orden, movibles } = ordenTextos(textos)
  const ultimas = leer()[serie].map((v) => v.pos)
  const pos = orden.indexOf(correcta)
  const racha = ultimas.length === MAX_SEGUIDAS && ultimas.every((u) => u === pos)
  if (racha && pos < movibles && movibles > 1) {
    const otras = [...Array(movibles).keys()].filter((i) => i !== pos)
    const otra = otras[Math.floor(Math.random() * otras.length)]
    ;[orden[pos], orden[otra]] = [orden[otra], orden[pos]]
  }
  return orden
}

/** Orden de una pregunta en la práctica: azar, sin 3 seguidas en la misma posición. */
export const ordenPregunta = (p: Pregunta): number[] => ordenSinRacha('preguntas', p.alternativas, p.clave)
