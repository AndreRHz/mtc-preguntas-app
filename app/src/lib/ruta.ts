import { useEffect, useState } from 'react'

export const PASOS = [
  ['ficha', 'Ficha'],
  ['comparar', 'Comparar'],
  ['preguntas', 'Preguntas'],
] as const
export type Paso = (typeof PASOS)[number][0]

/** vez: cambia en cada navegación, aunque se repita la dirección. */
export type Ruta = { familia: string | null; paso: Paso; vez: number }

/** Lee direcciones como #/velocidad/preguntas. Así funciona el botón "atrás". */
let veces = 0
function leer(): Ruta {
  const [familia, paso] = location.hash.replace(/^#\/?/, '').split('/')
  const valido = PASOS.some(([id]) => id === paso)
  return { familia: familia || null, paso: valido ? (paso as Paso) : 'ficha', vez: veces++ }
}

export const ir = (familia: string | null, paso: Paso = 'ficha') => {
  const destino = familia ? `/${familia}/${paso}` : '/'
  // Volver al mismo paso lo empieza de cero, como en el prototipo.
  if (location.hash.replace(/^#/, '') === destino) dispatchEvent(new HashChangeEvent('hashchange'))
  else location.hash = destino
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
