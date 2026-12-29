import { ORDEN_FAMILIA } from '@/datos/preguntas'
import { ciclistas } from './ciclistas'
import { SENALES_VERTICALES } from './senales'
import type { Familia } from './tipos'
import { velocidad } from './velocidad'

/** Familias que ya tienen ficha, en el orden de datos/familias.json. */
export const FAMILIAS: Familia[] = [velocidad, ciclistas, ...SENALES_VERTICALES].sort(
  (a, b) => ORDEN_FAMILIA[a.nombre] - ORDEN_FAMILIA[b.nombre],
)

export const buscarFamilia = (id: string) => FAMILIAS.find((f) => f.id === id)
