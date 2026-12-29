import type { AvancePregunta } from '@/lib/avance'

export type Estado = 'dominada' | 'en camino' | 'por repasar' | 'sin responder'

/**
 * Dominada: acertada en la primera respuesta del día en 2 días o más.
 * En camino: en 1 día. Por repasar: ya respondida, pero la primera respuesta
 * del último día de práctica fue incorrecta.
 */
export const estado = (p: AvancePregunta | undefined): Estado =>
  !p ? 'sin responder' : p.diasBien >= 2 ? 'dominada' : p.diasBien === 1 ? 'en camino' : 'por repasar'

export type Cuenta = {
  total: number
  dominadas: number
  enCamino: number
  porRepasar: number
  sinResponder: number
}

export function contar(preguntas: Record<string, AvancePregunta>, ns: number[]): Cuenta {
  const de = (e: Estado) => ns.filter((n) => estado(preguntas[n]) === e).length
  return {
    total: ns.length,
    dominadas: de('dominada'),
    enCamino: de('en camino'),
    porRepasar: de('por repasar'),
    sinResponder: de('sin responder'),
  }
}

export const empezada = (c: Cuenta) => c.sinResponder < c.total

/** "N en camino · N por repasar", sin las cuentas en 0. */
export const resto = (c: Cuenta) =>
  [c.enCamino && `${c.enCamino} en camino`, c.porRepasar && `${c.porRepasar} por repasar`].filter(Boolean) as string[]

/** "Dominas X de N", o "N preguntas" si aún no domina ninguna. */
export const principal = (c: Cuenta) => (c.dominadas ? `Dominas ${c.dominadas} de ${c.total}` : `${c.total} preguntas`)
