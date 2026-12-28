import type { CSSProperties } from 'react'
import type { Valor } from '@/familias/tipos'

/** Señal circular de velocidad: borde rojo y número. */
export function Disco({ valor, tam = 74 }: { valor: Valor; tam?: number }) {
  return (
    <span className="disco" style={{ '--d': `${tam}px` } as CSSProperties}>
      {valor}
    </span>
  )
}
