import { useCallback, useState } from 'react'

/** Lo que se guarda de cada pregunta. */
export type AvancePregunta = {
  aciertos: number
  fallos: number
  /** Fecha y hora de la última respuesta, en formato ISO. */
  ultima: string
  /** Si la última vez que se practicó la acertó al primer intento. */
  alPrimero: boolean
}

export type Avance = {
  version: 1
  preguntas: Record<string, AvancePregunta>
  /** Familias cuyo ejercicio de comparar se completó. */
  ejercicios: Record<string, true>
}

const CLAVE = 'balotario-a1-avance'
const vacio = (): Avance => ({ version: 1, preguntas: {}, ejercicios: {} })

export function leerAvance(): Avance {
  try {
    const a = JSON.parse(localStorage.getItem(CLAVE) ?? 'null')
    if (a?.version === 1) return { ...vacio(), ...a }
  } catch {
    // Si está dañado, se empieza de cero.
  }
  return vacio()
}

function guardar(a: Avance) {
  try {
    localStorage.setItem(CLAVE, JSON.stringify(a))
  } catch {
    // Sin espacio o en modo privado: la app sigue, sin guardar.
  }
}

export function useAvance() {
  const [avance, setAvance] = useState(leerAvance)

  const cambiar = useCallback((f: (a: Avance) => Avance) => {
    setAvance((antes) => {
      const despues = f(antes)
      guardar(despues)
      return despues
    })
  }, [])

  /** Anota una respuesta. primerIntento: es la primera vez que sale en esta ronda. */
  const responder = useCallback(
    (n: number, bien: boolean, primerIntento: boolean) =>
      cambiar((a) => {
        const p = a.preguntas[n] ?? { aciertos: 0, fallos: 0, ultima: '', alPrimero: false }
        const nueva: AvancePregunta = {
          aciertos: p.aciertos + (bien ? 1 : 0),
          fallos: p.fallos + (bien ? 0 : 1),
          ultima: new Date().toISOString(),
          alPrimero: primerIntento ? bien : bien ? p.alPrimero : false,
        }
        return { ...a, preguntas: { ...a.preguntas, [n]: nueva } }
      }),
    [cambiar],
  )

  const terminarEjercicio = useCallback(
    (familia: string) => cambiar((a) => ({ ...a, ejercicios: { ...a.ejercicios, [familia]: true } })),
    [cambiar],
  )

  return { avance, responder, terminarEjercicio }
}
