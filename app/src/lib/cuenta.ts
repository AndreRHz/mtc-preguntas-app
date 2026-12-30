import { diaLocal, type AvancePregunta } from '@/lib/avance'

export type Estado = 'dominada' | 'aprendida' | 'por repasar' | 'sin responder'

/**
 * Dos niveles. Aprendida: acertada en la primera respuesta del día en 1 día.
 * Dominada: en 2 días o más. Por repasar: ya respondida, pero la primera
 * respuesta del último día de práctica fue incorrecta.
 * (Lo guardado no cambia: es diasBien de avance.ts.)
 */
export const estado = (p: AvancePregunta | undefined): Estado =>
  !p ? 'sin responder' : p.diasBien >= 2 ? 'dominada' : p.diasBien === 1 ? 'aprendida' : 'por repasar'

export type Cuenta = {
  total: number
  dominadas: number
  aprendidas: number
  /** Aprendidas cuyo día de práctica fue hoy: se repasan mañana. Las otras ya toca repasarlas. */
  aprendidasHoy: number
  porRepasar: number
  sinResponder: number
}

export function contar(preguntas: Record<string, AvancePregunta>, ns: number[], hoy = diaLocal()): Cuenta {
  const de = (e: Estado) => ns.filter((n) => estado(preguntas[n]) === e)
  const aprendidas = de('aprendida')
  return {
    total: ns.length,
    dominadas: de('dominada').length,
    aprendidas: aprendidas.length,
    aprendidasHoy: aprendidas.filter((n) => diaLocal(new Date(preguntas[n].ultima)) === hoy).length,
    porRepasar: de('por repasar').length,
    sinResponder: de('sin responder').length,
  }
}

export const empezada = (c: Cuenta) => c.sinResponder < c.total

const plural = (n: number, singular: string, varias: string) => (n === 1 ? singular : varias)

/** "N aprendidas". */
export const aprendidas = (n: number) => `${n} ${plural(n, 'aprendida', 'aprendidas')}`

/**
 * Qué hacer con las aprendidas: si todas se acertaron hoy, "repásalas mañana";
 * si alguna fue otro día, "toca repasar".
 */
export const avisoAprendidas = (c: Cuenta) =>
  c.aprendidasHoy === c.aprendidas ? `${plural(c.aprendidas, 'repásala', 'repásalas')} mañana` : 'toca repasar'

/** "N aprendidas · N por repasar", sin las cuentas en 0. */
export const resto = (c: Cuenta) =>
  [c.aprendidas && aprendidas(c.aprendidas), c.porRepasar && `${c.porRepasar} por repasar`].filter(Boolean) as string[]

/** Como resto, con el aviso: "N aprendidas: repásalas mañana · N por repasar". */
export const restoConAviso = (c: Cuenta) =>
  [
    c.aprendidas && `${aprendidas(c.aprendidas)}: ${avisoAprendidas(c)}`,
    c.porRepasar && `${c.porRepasar} por repasar`,
  ].filter(Boolean) as string[]

/** "Dominas X de N", o "N preguntas" si aún no domina ninguna. */
export const principal = (c: Cuenta) => (c.dominadas ? `Dominas ${c.dominadas} de ${c.total}` : `${c.total} preguntas`)

// ---------- Símbolo de cada familia en el inicio ----------

export type Simbolo = 'repasar' | 'pendiente' | 'dominada' | 'respondida'

/**
 * Por prioridad: alguna por repasar; sin empezar o alguna sin responder;
 * todas dominadas; todas respondidas y ninguna por repasar.
 */
export const simbolo = (c: Cuenta): Simbolo =>
  c.porRepasar > 0 ? 'repasar' : c.sinResponder > 0 ? 'pendiente' : c.dominadas === c.total ? 'dominada' : 'respondida'
