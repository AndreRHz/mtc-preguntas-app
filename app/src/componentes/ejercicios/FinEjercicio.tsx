import { useEffect, useRef } from 'react'
import { Button } from '@/components/ui/button'
import { useEnter } from './teclas'

export function FinEjercicio({ errores, preguntas, repetir }: { errores: number; preguntas: () => void; repetir: () => void }) {
  return (
    <>
      <p>
        {errores
          ? `Tuviste ${errores} ${errores > 1 ? 'errores' : 'error'}. Puedes repetirlo o pasar a las preguntas.`
          : 'Sin errores. Ya puedes pasar a las preguntas.'}
      </p>
      <div className="grid gap-4">
        <Button variant="default" data-go="preguntas" onClick={preguntas}>
          Ir a las preguntas
        </Button>
        <Button onClick={repetir}>Repetir el ejercicio</Button>
      </div>
    </>
  )
}

/**
 * Línea que anuncia qué revisar o, tras acertar, "Correcto" en verde.
 * Es siempre la misma región "polite", para que el lector de pantalla la lea al cambiar.
 */
export const Mensaje = ({ texto, acierto }: { texto: string; acierto?: { volvera: boolean } | null }) => (
  <div aria-live="polite" className="min-h-7" data-mensaje>
    {acierto ? (
      <p className="rounded-xl bg-ok px-4 py-3 font-semibold text-ok-texto" data-mensaje-acierto>
        {acierto.volvera ? 'Correcto. Esta vuelve al final.' : 'Correcto'}
      </p>
    ) : (
      <p className="font-semibold">{texto}</p>
    )}
  </div>
)

/** Tras acertar: el botón "Siguiente", que toma el foco y también responde a Enter. */
export function Siguiente({ siguiente }: { siguiente: () => void }) {
  const boton = useRef<HTMLButtonElement>(null)
  useEffect(() => boton.current?.focus({ preventScroll: true }), [])
  useEnter(siguiente)
  return (
    <Button variant="default" ref={boton} data-siguiente onClick={siguiente}>
      Siguiente
    </Button>
  )
}
