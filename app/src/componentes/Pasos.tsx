import { Button } from '@/components/ui/button'
import { cn } from 'cn'
import { PASOS, type Paso } from '@/lib/ruta'


export function Pasos({ actual, ir }: { actual: Paso; ir: (p: Paso) => void }) {
  return (
    <nav className="mb-[22px] flex gap-2" aria-label="Pasos">
      {PASOS.map(([id, texto]) => (
        <Button
          key={id}
          aria-current={actual === id ? 'step' : undefined}
          onClick={() => ir(id)}
          className={cn(
            'flex-1 justify-center px-1.5 text-center max-[520px]:text-[15px]',
            actual === id && 'border-senal bg-senal text-tinta enabled:hover:border-senal',
          )}
        >
          {texto}
        </Button>
      ))}
    </nav>
  )
}
