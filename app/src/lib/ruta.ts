import { useEffect, useState } from 'react'

export const PASOS = [
  ['ficha', 'Ficha'],
  ['comparar', 'Comparar'],
  ['preguntas', 'Preguntas'],
] as const
export type Paso = (typeof PASOS)[number][0]

export type VistaSimulacro = 'examen' | 'resultado'

/** vez: cambia en cada navegación, aunque se repita la dirección. */
export type Ruta = { familia: string | null; paso: Paso; vez: number; simulacro?: VistaSimulacro }

/** Lee direcciones como #/velocidad/preguntas. Así funciona el botón "atrás". */
let veces = 0
function leer(): Ruta {
  const [familia, paso] = location.hash.replace(/^#\/?/, '').split('/')
  if (familia === 'simulacro')
    return { familia: null, paso: 'ficha', vez: veces++, simulacro: paso === 'resultado' ? 'resultado' : 'examen' }
  const valido = PASOS.some(([id]) => id === paso)
  return { familia: familia || null, paso: valido ? (paso as Paso) : 'ficha', vez: veces++ }
}

export const ir = (familia: string | null, paso: Paso = 'ficha') => {
  const destino = familia ? `/${familia}/${paso}` : '/'
  // Volver al mismo paso lo empieza de cero, como en el prototipo.
  if (location.hash.replace(/^#/, '') === destino) dispatchEvent(new HashChangeEvent('hashchange'))
  else location.hash = destino
}

/** #/simulacro (reglas o intento en curso) y #/simulacro/resultado. */
export const irSimulacro = (vista: VistaSimulacro = 'examen') => {
  location.hash = vista === 'resultado' ? '/simulacro/resultado' : '/simulacro'
}

export function useRuta() {
  const [ruta, setRuta] = useState(leer)
  useEffect(() => {
    const cambio = () => setRuta(leer())
    addEventListener('hashchange', cambio)
    return () => removeEventListener('hashchange', cambio)
  }, [])
  return ruta
}
