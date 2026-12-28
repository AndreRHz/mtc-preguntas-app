import { Button } from '@/components/ui/button'
import { FichaVista } from '@/componentes/FichaVista'
import type { Familia } from '@/familias/tipos'

export function Ficha({ familia, seguir }: { familia: Familia; seguir: () => void }) {
  return (
    <>
      <h2>{familia.nombre}</h2>
      <p>{familia.intro}</p>
      <FichaVista ficha={familia.ficha} />
      <p className="rounded-[10px] bg-card px-4 py-3.5">
        <b>Para recordarlo:</b> {familia.recordar}
      </p>
      <Button variant="default" onClick={seguir}>
        Ya la vi, a comparar
      </Button>
    </>
  )
}
