import { Button } from '@/components/ui/button'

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

/** Línea que anuncia si acertó o qué revisar. */
export const Mensaje = ({ texto }: { texto: string }) => (
  <p className="min-h-7 font-semibold" aria-live="polite">
    {texto}
  </p>
)
