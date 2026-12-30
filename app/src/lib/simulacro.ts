import { useCallback, useEffect, useRef, useState } from 'react'
import { PREGUNTAS, TEMA_DE } from '@/datos/preguntas'
import { mezclar, ordenAlternativas } from '@/lib/orden'

export const CANTIDAD = 40
export const MINUTOS = 40
export const PARA_APROBAR = 35
/** Con este tiempo o menos, se avisa. */
export const AVISO_MS = 5 * 60 * 1000

/** Intento en curso. Las horas son milisegundos desde 1970 (Date.now()). */
export type Intento = {
  id: string
  inicio: number
  /** Hora de fin: el tiempo que queda se calcula con ella, no restando segundos. */
  fin: number
  preguntas: number[]
  /** Orden de las alternativas de cada pregunta (índices de la original). No cambia en el intento. */
  orden: Record<string, number[]>
  /** Alternativa elegida (índice de la original), por número de pregunta. */
  respuestas: Record<string, number>
  /** Pregunta que se está viendo (0 a 39). */
  pos: number
}

/** Intento entregado, para el resultado y el historial. */
export type Entregado = {
  id: string
  inicio: number
  /** Cuándo terminó: al entregar o al acabarse el tiempo. */
  termino: number
  preguntas: number[]
  respuestas: Record<string, number>
  /** "tiempo" si se entregó solo al llegar a 0. */
  como: 'entregado' | 'tiempo'
}

export type Simulacro = {
  version: 1
  intento: Intento | null
  /** Del más reciente al más antiguo. */
  historial: Entregado[]
}

/** Clave propia: el avance de las familias (balotario-a1-avance) no cambia. */
export const CLAVE_SIMULACRO = 'balotario-a1-simulacro'
const vacio = (): Simulacro => ({ version: 1, intento: null, historial: [] })

export function leerSimulacro(): Simulacro {
  try {
    const s = JSON.parse(localStorage.getItem(CLAVE_SIMULACRO) ?? 'null')
    return s?.version === 1 ? { ...vacio(), ...s } : vacio()
  } catch {
    return vacio()
  }
}

function guardarSimulacro(s: Simulacro) {
  try {
    localStorage.setItem(CLAVE_SIMULACRO, JSON.stringify(s))
  } catch {
    // Sin espacio o en modo privado: el intento sigue en memoria.
  }
}

export function nuevoIntento(ahora = Date.now()): Intento {
  const preguntas = mezclar(Object.keys(PREGUNTAS).map(Number)).slice(0, CANTIDAD)
  return {
    id: `${ahora}-${Math.random().toString(36).slice(2, 8)}`,
    inicio: ahora,
    fin: ahora + MINUTOS * 60 * 1000,
    preguntas,
    orden: Object.fromEntries(preguntas.map((n) => [n, ordenAlternativas(PREGUNTAS[n])])),
    respuestas: {},
    pos: 0,
  }
}

export const respondidas = (i: { preguntas: number[]; respuestas: Record<string, number> }) =>
  i.preguntas.filter((n) => i.respuestas[n] !== undefined).length

export const bien = (e: Entregado, n: number) => e.respuestas[n] === PREGUNTAS[n].clave
export const nota = (e: Entregado) => e.preguntas.filter((n) => bien(e, n)).length
export const aprobado = (e: Entregado) => nota(e) >= PARA_APROBAR
export const usado = (e: Entregado) => e.termino - e.inicio

/** Aciertos por tema, de los más flojos a los más fuertes. */
export function porTema(e: Entregado) {
  const temas = new Map<string, { tema: string; bien: number; total: number }>()
  for (const n of e.preguntas) {
    const tema = TEMA_DE[PREGUNTAS[n].familia] ?? PREGUNTAS[n].tema
    const t = temas.get(tema) ?? { tema, bien: 0, total: 0 }
    t.total++
    if (bien(e, n)) t.bien++
    temas.set(tema, t)
  }
  return [...temas.values()].sort((a, b) => a.bien / a.total - b.bien / b.total || b.total - a.total)
}

/** "12:05": minutos y segundos. */
export function reloj(ms: number) {
  const s = Math.max(0, Math.ceil(ms / 1000))
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`
}

type Anotar = (respuestas: { n: number; bien: boolean }[], cuando: Date) => void

/**
 * Estado del simulacro, guardado en su propia clave.
 * Al llegar a 0 se entrega solo, en cualquier pantalla de la app, y también al
 * abrirla si el tiempo terminó con la app cerrada.
 */
export function useSimulacro(anotar: Anotar) {
  const [s, setS] = useState(leerSimulacro)
  const [ahora, setAhora] = useState(Date.now)
  const anotarRef = useRef(anotar)
  useEffect(() => {
    anotarRef.current = anotar
  }, [anotar])

  /** Cambia el intento en curso, partiendo de lo último guardado. */
  const cambiarIntento = useCallback((f: (i: Intento) => Intento) => {
    const base = leerSimulacro()
    if (!base.intento) return setS(base)
    const despues = { ...base, intento: f(base.intento) }
    guardarSimulacro(despues)
    setS(despues)
  }, [])

  const empezar = useCallback(() => {
    const base = leerSimulacro()
    if (base.intento) return setS(base) // ya hay uno (quizás de otra pestaña): se continúa
    const despues = { ...base, intento: nuevoIntento() }
    guardarSimulacro(despues)
    setS(despues)
  }, [])

  const abandonar = useCallback(() => {
    const despues = { ...leerSimulacro(), intento: null }
    guardarSimulacro(despues)
    setS(despues)
  }, [])

  /**
   * Entrega el intento `id` una sola vez. Antes de anotar vuelve a leer lo
   * guardado: si ya no está en curso (lo entregó otra pestaña o una recarga),
   * no hace nada. Primero lo pasa al historial y después anota: si algo falla en
   * medio, no se anota, pero nunca dos veces. Con navigator.locks (solo en HTTPS
   * y localhost), además, dos pestañas no entregan a la vez.
   */
  const entregar = useCallback(async (id: string, como: Entregado['como']) => {
    const hacer = () => {
      const base = leerSimulacro()
      const i = base.intento
      if (!i || i.id !== id) return setS(base)
      const termino = Math.min(Date.now(), i.fin)
      const entregado: Entregado = {
        id: i.id,
        inicio: i.inicio,
        termino,
        preguntas: i.preguntas,
        respuestas: i.respuestas,
        como,
      }
      const despues: Simulacro = { ...base, intento: null, historial: [entregado, ...base.historial] }
      guardarSimulacro(despues)
      setS(despues)
      // Las sin responder no cambian el avance.
      const lista = i.preguntas
        .filter((n) => i.respuestas[n] !== undefined)
        .map((n) => ({ n, bien: i.respuestas[n] === PREGUNTAS[n].clave }))
      anotarRef.current(lista, new Date(termino))
    }
    if (typeof navigator !== 'undefined' && navigator.locks) await navigator.locks.request('balotario-a1-entrega', hacer)
    else hacer()
  }, [])

  // Reloj: avanza mientras hay un intento, y al volver a la app (celular bloqueado).
  const enCurso = s.intento
  useEffect(() => {
    if (!enCurso) return
    const tic = () => setAhora(Date.now())
    tic()
    const t = setInterval(tic, 1000)
    document.addEventListener('visibilitychange', tic)
    return () => {
      clearInterval(t)
      document.removeEventListener('visibilitychange', tic)
    }
  }, [enCurso])

  // En 0, se entrega solo.
  useEffect(() => {
    if (enCurso && ahora >= enCurso.fin) void entregar(enCurso.id, 'tiempo')
  }, [enCurso, ahora, entregar])

  // Si otra pestaña cambia el simulacro, esta se pone al día.
  useEffect(() => {
    const alCambiar = (e: StorageEvent) => {
      if (e.key === CLAVE_SIMULACRO || e.key === null) setS(leerSimulacro())
    }
    addEventListener('storage', alCambiar)
    return () => removeEventListener('storage', alCambiar)
  }, [])

  return { simulacro: s, ahora, empezar, cambiarIntento, abandonar, entregar }
}
