import { useCallback, useEffect, useRef, useState } from 'react'

/** Lo que se guarda de cada pregunta. */
export type AvancePregunta = {
  aciertos: number
  fallos: number
  /** Fecha y hora de la última respuesta, en formato ISO. */
  ultima: string
  /**
   * Días seguidos de práctica en que la primera respuesta del día fue correcta.
   * Vuelve a 0 si la primera respuesta de un día es incorrecta.
   */
  diasBien: number
}

/** Ronda de preguntas sin terminar, para continuarla al volver. */
export type Ronda = {
  cola: number[]
  total: number
  resueltas: number[]
  /** Falladas en esta ronda, en orden. */
  malas: number[]
  /** Orden en que se muestran las alternativas de la pregunta actual. */
  orden: number[]
  /** Alternativa elegida en la pregunta actual, si ya respondió. */
  elegida: number | null
}

export type Avance = {
  version: 2
  preguntas: Record<string, AvancePregunta>
  /** Familias cuyo ejercicio de comparar se completó. */
  ejercicios: Record<string, true>
  /** Ronda en curso de cada familia. */
  rondas: Record<string, Ronda>
}

/** Día según el reloj del celular (no UTC), como "2026-12-28". */
export function diaLocal(fecha: Date = new Date()): string {
  const dos = (n: number) => String(n).padStart(2, '0')
  return `${fecha.getFullYear()}-${dos(fecha.getMonth() + 1)}-${dos(fecha.getDate())}`
}

export const CLAVE_AVANCE = 'balotario-a1-avance'
const CLAVE = CLAVE_AVANCE
/** Evento de esta pestaña al restaurar o deshacer una copia (el evento storage solo llega a las otras). */
export const RESTAURADO = 'balotario-a1-restaurado'
const vacio = (): Avance => ({ version: 2, preguntas: {}, ejercicios: {}, rondas: {} })

type PreguntaV1 = { aciertos: number; fallos: number; ultima: string; alPrimero: boolean }

/**
 * Convierte lo guardado por versiones anteriores.
 * v1 no sabía en cuántos días se acertó: si la última vez la acertó al primer
 * intento cuenta como 1 día ("en camino"); si no, 0.
 */
export function migrar(guardado: unknown): Avance {
  const a = guardado as { version?: number } | null
  if (a?.version === 2) return { ...vacio(), ...(a as Avance) }
  if (a?.version === 1) {
    const v1 = a as { preguntas?: Record<string, PreguntaV1>; ejercicios?: Record<string, true> }
    const preguntas = Object.fromEntries(
      Object.entries(v1.preguntas ?? {}).map(([n, p]) => [
        n,
        { aciertos: p.aciertos, fallos: p.fallos, ultima: p.ultima, diasBien: p.alPrimero ? 1 : 0 },
      ]),
    )
    return { ...vacio(), preguntas, ejercicios: v1.ejercicios ?? {} }
  }
  return vacio()
}

export function leerAvance(): Avance {
  try {
    const crudo = JSON.parse(localStorage.getItem(CLAVE) ?? 'null')
    const avance = migrar(crudo)
    if (crudo && crudo.version !== avance.version) guardar(avance) // queda convertido
    return avance
  } catch {
    return vacio() // Si está dañado, se empieza de cero.
  }
}

/** Si el último intento de guardar falló, lo guardado está desactualizado. */
let guardadoAlDia = true
let persistenciaPedida = false

/**
 * Tras el primer guardado, pide al navegador que no borre lo guardado por
 * falta de espacio. Si no existe o lo niega, la app sigue igual.
 */
function pedirPersistencia() {
  if (persistenciaPedida) return
  persistenciaPedida = true
  try {
    const s = navigator.storage
    if (!s?.persist) return
    void (s.persisted ? s.persisted() : Promise.resolve(false))
      .then((ya) => ya || s.persist())
      .catch(() => {})
  } catch {
    // Sin navigator.storage: nada que hacer.
  }
}

function guardar(a: Avance) {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(a))
    guardadoAlDia = true
    pedirPersistencia()
  } catch {
    guardadoAlDia = false // Sin espacio o en modo privado: la app sigue, sin guardar.
  }
}

/** Suma una respuesta. Solo la primera del día cambia `diasBien`. */
export function anotar(p: AvancePregunta | undefined, bien: boolean, ahora = new Date()): AvancePregunta {
  const primeraDelDia = !p?.ultima || diaLocal(new Date(p.ultima)) !== diaLocal(ahora)
  const dias = p?.diasBien ?? 0
  return {
    aciertos: (p?.aciertos ?? 0) + (bien ? 1 : 0),
    fallos: (p?.fallos ?? 0) + (bien ? 0 : 1),
    ultima: ahora.toISOString(),
    diasBien: primeraDelDia ? (bien ? dias + 1 : 0) : dias,
  }
}

/**
 * Anota una respuesta dada en `cuando` (por ejemplo, el fin de un simulacro).
 * Si la pregunta ya tiene una respuesta posterior, solo suma el acierto o el
 * fallo: no cambia `diasBien` ni pone en `ultima` una fecha anterior.
 */
export function anotarEn(p: AvancePregunta | undefined, bien: boolean, cuando: Date): AvancePregunta {
  if (p?.ultima && new Date(p.ultima) > cuando)
    return { ...p, aciertos: p.aciertos + (bien ? 1 : 0), fallos: p.fallos + (bien ? 0 : 1) }
  return anotar(p, bien, cuando)
}

export function useAvance() {
  const [avance, setAvance] = useState(leerAvance)
  const memoria = useRef(avance)

  // Cada cambio parte de lo último guardado, no de lo que esta pestaña leyó al
  // abrirse: así una pestaña no borra lo que guardó otra.
  const cambiar = useCallback((f: (a: Avance) => Avance) => {
    const base = guardadoAlDia ? leerAvance() : memoria.current
    const despues = f(base)
    guardar(despues)
    memoria.current = despues
    setAvance(despues)
  }, [])

  // Si otra pestaña guarda, o esta restaura una copia, se pone al día.
  useEffect(() => {
    const releer = () => {
      guardadoAlDia = true
      memoria.current = leerAvance()
      setAvance(memoria.current)
    }
    const alCambiar = (e: StorageEvent) => {
      if (e.key === CLAVE || e.key === null) releer()
    }
    addEventListener('storage', alCambiar)
    addEventListener(RESTAURADO, releer)
    return () => {
      removeEventListener('storage', alCambiar)
      removeEventListener(RESTAURADO, releer)
    }
  }, [])

  const responder = useCallback(
    (n: number, bien: boolean) =>
      cambiar((a) => ({ ...a, preguntas: { ...a.preguntas, [n]: anotar(a.preguntas[n], bien) } })),
    [cambiar],
  )

  const terminarEjercicio = useCallback(
    (familia: string) => cambiar((a) => ({ ...a, ejercicios: { ...a.ejercicios, [familia]: true } })),
    [cambiar],
  )

  /** Guarda la ronda en curso de una familia, o la borra con null. */
  const guardarRonda = useCallback(
    (familia: string, ronda: Ronda | null) =>
      cambiar((a) => {
        const rondas = { ...a.rondas }
        if (ronda) rondas[familia] = ronda
        else delete rondas[familia]
        return { ...a, rondas }
      }),
    [cambiar],
  )

  /** Anota varias respuestas a la vez, todas con la misma hora. */
  const responderVarias = useCallback(
    (respuestas: { n: number; bien: boolean }[], cuando: Date) =>
      cambiar((a) => {
        const preguntas = { ...a.preguntas }
        for (const { n, bien } of respuestas) preguntas[n] = anotarEn(preguntas[n], bien, cuando)
        return { ...a, preguntas }
      }),
    [cambiar],
  )

  return { avance, responder, responderVarias, terminarEjercicio, guardarRonda }
}
