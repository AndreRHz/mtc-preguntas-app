import { Elegir } from '@/componentes/ejercicios/Elegir'
import { LlevarAValor } from '@/componentes/ejercicios/LlevarAValor'
import { UbicarEnCuadricula } from '@/componentes/ejercicios/UbicarEnCuadricula'
import type { Familia } from '@/familias/tipos'

type Props = { familia: Familia; alTerminar: () => void; irAPreguntas: () => void }

/** Elige el ejercicio según el tipo que declara la familia. */
export function Comparar({ familia, alTerminar, irAPreguntas }: Props) {
  const e = familia.ejercicio
  if (e.tipo === 'valores') return <LlevarAValor ejercicio={e} alTerminar={alTerminar} irAPreguntas={irAPreguntas} />
  if (e.tipo === 'elegir') return <Elegir ejercicio={e} alTerminar={alTerminar} irAPreguntas={irAPreguntas} />
  if (familia.ficha.tipo !== 'cuadricula') throw new Error(`${familia.id}: el ejercicio de cuadrícula necesita una ficha de cuadrícula`)
  return <UbicarEnCuadricula ficha={familia.ficha} ejercicio={e} alTerminar={alTerminar} irAPreguntas={irAPreguntas} />
}
