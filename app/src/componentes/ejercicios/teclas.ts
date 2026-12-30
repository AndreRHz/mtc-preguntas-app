import { useEffect } from 'react'

/** Clases de lo acertado: verde, con borde, también en modo oscuro. */
export const VERDE = 'border-current bg-ok text-ok-texto disabled:opacity-100'

/**
 * Enter repetido (la tecla mantenida) no hace nada: así no elige y salta
 * "Siguiente" de golpe. Si `siguiente` existe, un Enter nuevo lo llama.
 */
export function useEnter(siguiente: (() => void) | null) {
  useEffect(() => {
    function tecla(e: KeyboardEvent) {
      if (e.key !== 'Enter') return
      if (e.repeat) {
        e.preventDefault()
        e.stopPropagation()
        return
      }
      if (!siguiente || e.ctrlKey || e.metaKey || e.altKey) return
      e.preventDefault()
      e.stopPropagation()
      siguiente()
    }
    addEventListener('keydown', tecla, true)
    return () => removeEventListener('keydown', tecla, true)
  }, [siguiente])
}
