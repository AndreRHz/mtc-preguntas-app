import { useCallback, useEffect, useRef, useState } from 'react'
import { PREGUNTAS, TEMA_DE } from '@/datos/preguntas'
import { RESTAURADO } from '@/lib/avance'
import { mezclar, ordenAlternativas } from '@/lib/orden'

export const CANTIDAD = 40
export const MINUTOS = 40
export const PARA_APROBAR = 35
/** Con este tiempo o menos, se avisa. */
export const AVISO_MS = 5 * 60 * 1000

/**
 * Al azar: 40 cualquiera de las 200. Equilibrado: repartidas según el tamaño de cada
 * tema y familia. Lo guardado sin modo (antes de que existiera) cuenta como "azar".
 */
export type Modo = 'azar' | 'equilibrado'
export const MODOS: Modo[] = ['azar', 'equilibrado']
export const NOMBRE_MODO: Record<Modo, string> = { azar: 'Al azar', equilibrado: 'Equilibrado' }
export const modoDe = (x: { modo?: Modo }): Modo => x.modo ?? 'azar'

/** Intento en curso. Las horas son milisegundos desde 1970 (Date.now()). */
export type Intento = {
  id: string
  modo?: Modo
  inicio: number
  /** Hora de fin: el tiempo que queda se calcula con ella, no restando segundos. */
  fin: number
  preguntas: number[]
  /** Orden de las alternativas de cada pregunta (índices de la original). No cambia en el intento. */
  orden: Record<string, number[]>
  /** Alternativa elegida (índice de la original), por número de pregunta. */
  respuestas: Record<string, number>
  /** Pregunta que se está viendo (0 a 39). No se vuelve atrás ni se salta. */
  pos: number
}

/** Intento entregado, para el resultado y el historial. */
export type Entregado = {
  id: string
  modo?: Modo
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

/**
 * Ahora no se puede saltar: un intento de la versión anterior con preguntas sin
 * responder antes de la que se veía sigue en la primera sin responder.
 */
export function sinSaltos(i: Intento): Intento {
  const primera = i.preguntas.findIndex((n) => i.respuestas[n] === undefined)
  return primera >= 0 && primera < i.pos ? { ...i, pos: primera } : i
}

export function leerSimulacro(): Simulacro {
  try {
    const s = JSON.parse(localStorage.getItem(CLAVE_SIMULACRO) ?? 'null')
    if (s?.version !== 1) return vacio()
    const leido: Simulacro = { ...vacio(), ...s }
    return leido.intento ? { ...leido, intento: sinSaltos(leido.intento) } : leido
  } catch {
    return vacio()
  }
}

/** Devuelve si se pudo guardar. */
function guardarSimulacro(s: Simulacro) {
  try {
    localStorage.setItem(CLAVE_SIMULACRO, JSON.stringify(s))
    return true
  } catch {
    return false // Sin espacio o en modo privado: el intento sigue en memoria.
  }
}

/**
 * Equilibrado: mezcla los temas, las familias dentro de cada tema y las preguntas
 * dentro de cada familia, y las pone en una sola lista. Toma una de cada 5 desde un
 * inicio al azar (0 a 4). Como cada tema y cada familia quedan juntos en la lista,
 * de cada uno salen su tamaño ÷ 5, redondeado hacia arriba o hacia abajo.
 * Al final mezcla las 40, para que no salgan agrupadas por tema.
 */
export function sortearEquilibrado(): number[] {
  const temas = new Map<string, Map<string, number[]>>()
  for (const p of Object.values(PREGUNTAS)) {
    const tema = TEMA_DE[p.familia] ?? p.tema
    const familias = temas.get(tema) ?? new Map<string, number[]>()
    familias.set(p.familia, [...(familias.get(p.familia) ?? []), p.n])
    temas.set(tema, familias)
  }
  const lista = mezclar([...temas.values()]).flatMap((familias) => mezclar([...familias.values()]).flatMap((ns) => mezclar(ns)))
  const paso = Math.floor(lista.length / CANTIDAD) // 200 / 40 = 5
  const inicio = Math.floor(Math.random() * paso)
  return mezclar(lista.filter((_, k) => k % paso === inicio).slice(0, CANTIDAD))
}

export const sortear = (modo: Modo): number[] =>
  modo === 'equilibrado' ? sortearEquilibrado() : mezclar(Object.keys(PREGUNTAS).map(Number)).slice(0, CANTIDAD)

export function nuevoIntento(ahora = Date.now(), modo: Modo = 'azar'): Intento {
  const preguntas = sortear(modo)
  return {
    id: `${ahora}-${Math.random().toString(36).slice(2, 8)}`,
    modo,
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
  /** false si el último guardado falló: entonces manda lo que hay en memoria. */
  const [guardando, setGuardando] = useState(true)
  /** Intento entregado que no se pudo guardar: se muestra, pero no contó. */
  const [sinGuardar, setSinGuardar] = useState<string | null>(null)
  const memoria = useRef(s)
  const alDia = useRef(true)
  const anotarRef = useRef(anotar)
  useEffect(() => {
    anotarRef.current = anotar
  }, [anotar])

  /** Lo último guardado; si guardar falla, lo que hay en memoria (como en avance.ts). */
  const base = () => (alDia.current ? leerSimulacro() : memoria.current)
  const poner = (despues: Simulacro) => {
    alDia.current = guardarSimulacro(despues)
    setGuardando(alDia.current)
    memoria.current = despues
    setS(despues)
  }
  const ponerSinGuardar = (leido: Simulacro) => {
    memoria.current = leido
    setS(leido)
  }

  /** Cambia el intento en curso, partiendo de lo último guardado. */
  const cambiarIntento = useCallback((f: (i: Intento) => Intento) => {
    const b = base()
    if (!b.intento) return ponerSinGuardar(b)
    poner({ ...b, intento: f(b.intento) })
  }, [])

  const empezar = useCallback((modo: Modo) => {
    const b = base()
    if (b.intento) return ponerSinGuardar(b) // ya hay uno (quizás de otra pestaña): se continúa
    setSinGuardar(null)
    poner({ ...b, intento: nuevoIntento(Date.now(), modo) })
  }, [])

  const abandonar = useCallback(() => poner({ ...base(), intento: null }), [])

  /**
   * Entrega el intento `id` una sola vez. Antes de anotar vuelve a leer lo
   * guardado: si otra pestaña ya lo pasó al historial, no hace nada. Solo anota
   * en el avance si, al leer de nuevo, el intento ya está en el historial
   * guardado y ya no en curso. Si guardar falla, muestra el resultado sin
   * anotar: al recargar, el intento reaparece y aún puede contar una vez.
   * Con navigator.locks (solo en HTTPS y localhost), además, dos pestañas no
   * entregan a la vez; sin él, basta la lectura previa.
   */
  const entregar = useCallback(async (id: string, como: Entregado['como']) => {
    const hacer = () => {
      const guardado = leerSimulacro()
      if (guardado.historial.some((h) => h.id === id)) return ponerSinGuardar(guardado)
      const i = (alDia.current ? guardado : memoria.current).intento
      if (!i || i.id !== id) return ponerSinGuardar(alDia.current ? guardado : memoria.current)
      const termino = Math.min(Date.now(), i.fin)
      const entregado: Entregado = {
        id: i.id,
        modo: modoDe(i),
        inicio: i.inicio,
        termino,
        preguntas: i.preguntas,
        respuestas: i.respuestas,
        como,
      }
      poner({ ...guardado, intento: null, historial: [entregado, ...guardado.historial] })
      const leido = leerSimulacro()
      if (leido.intento?.id === id || !leido.historial.some((h) => h.id === id)) {
        setSinGuardar(id) // no quedó en el historial guardado: no se anota
        return
      }
      setSinGuardar(null)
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

  // Si otra pestaña cambia el simulacro, o esta restaura una copia, se pone al día.
  useEffect(() => {
    const releer = () => {
      memoria.current = leerSimulacro()
      alDia.current = true
      setGuardando(true)
      setSinGuardar(null)
      setS(memoria.current)
    }
    const alCambiar = (e: StorageEvent) => {
      if (e.key === CLAVE_SIMULACRO || e.key === null) releer()
    }
    addEventListener('storage', alCambiar)
    addEventListener(RESTAURADO, releer)
    return () => {
      removeEventListener('storage', alCambiar)
      removeEventListener(RESTAURADO, releer)
    }
  }, [])

  return { simulacro: s, ahora, guardando, sinGuardar, empezar, cambiarIntento, abandonar, entregar }
}
