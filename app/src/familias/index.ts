import { ciclistas } from './ciclistas'
import type { Familia } from './tipos'
import { velocidad } from './velocidad'

/** Familias que ya tienen ficha, en el orden del inicio. */
export const FAMILIAS: Familia[] = [velocidad, ciclistas]

export const buscarFamilia = (id: string) => FAMILIAS.find((f) => f.id === id)
