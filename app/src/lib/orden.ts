import type { Pregunta } from '@/datos/preguntas'

export function mezclar<T>(lista: readonly T[]): T[] {
  const a = [...lista]
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[a[i], a[j]] = [a[j], a[i]]
  }
  return a
}

/** Alternativas que nombran otras por su letra, como "a y c son correctas". */
const CITA_LETRAS = /\b[a-d] y [a-d]\b|\b[a-d]\)/i
const VA_AL_FINAL = /^(Todas|Ninguna)/i

/**
 * Orden en que se muestran las alternativas (índices de la original).
 * Si alguna cita letras, no se mezcla. "Todas…" y "Ninguna…" van al final.
 */
export function ordenAlternativas(p: Pregunta): number[] {
  const indices = p.alternativas.map((_, i) => i)
  if (p.alternativas.some((a) => CITA_LETRAS.test(a))) return indices
  const alFinal = indices.filter((i) => VA_AL_FINAL.test(p.alternativas[i]))
  return [...mezclar(indices.filter((i) => !alFinal.includes(i))), ...alFinal]
}
