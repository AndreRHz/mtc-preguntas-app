import { useRef, useState } from 'react'
import { Button } from '@/components/ui/button'
import { Separados } from '@/componentes/Separados'
import type { Avance } from '@/lib/avance'
import { type Copia, descargar, deshacer, hacerCopia, leerCopia, paraDeshacer, restaurar, resumir, type Resumen } from '@/lib/copia'
import { principal, resto } from '@/lib/cuenta'
import { CANTIDAD, reloj, type Simulacro } from '@/lib/simulacro'

type Estado =
  | { paso: 'nada' }
  | { paso: 'revisar'; copia: Copia }
  | { paso: 'deshacer' }
  | { paso: 'mensaje'; texto: string; error?: boolean }

const fecha = (iso: string) =>
  new Date(iso).toLocaleString('es-PE', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' })

/** Guardar y restaurar una copia del avance y del simulacro, al final del inicio. */
export function TuAvance({ avance, simulacro }: { avance: Avance; simulacro: Simulacro }) {
  const [estado, setEstado] = useState<Estado>({ paso: 'nada' })
  const archivo = useRef<HTMLInputElement>(null)
  const hayDeshacer = paraDeshacer()

  async function elegir(f: File | undefined) {
    if (!f) return
    const lectura = leerCopia(await f.text().catch(() => ''))
    if (archivo.current) archivo.current.value = '' // para poder elegir el mismo archivo otra vez
    setEstado(lectura.ok ? { paso: 'revisar', copia: lectura.copia } : { paso: 'mensaje', texto: lectura.motivo, error: true })
  }

  function confirmar(copia: Copia) {
    setEstado(
      restaurar(copia)
        ? { paso: 'mensaje', texto: `Listo: restauraste la copia del ${fecha(copia.fecha)}.` }
        : { paso: 'mensaje', texto: 'Este navegador no pudo guardar la copia. No se cambió nada.', error: true },
    )
  }

  function volver() {
    setEstado(
      deshacer()
        ? { paso: 'mensaje', texto: 'Listo: volviste a tu avance de antes de restaurar.' }
        : { paso: 'mensaje', texto: 'Este navegador no pudo guardar. No se cambió nada.', error: true },
    )
  }

  return (
    <section className="mt-10 grid gap-3 border-t-2 pt-6" data-tu-avance>
      <h2 className="text-[25px]">Tu avance</h2>
      <p className="text-muted-foreground">
        Se guarda solo en este navegador. Guarda una copia para pasarlo a otro celular o no perderlo.
      </p>
      <div className="grid gap-2.5 min-[700px]:grid-cols-2">
        <Button data-guardar-copia onClick={() => descargar(hacerCopia(avance, simulacro))}>
          Guardar una copia
        </Button>
        <Button data-restaurar-copia onClick={() => archivo.current?.click()}>
          Restaurar una copia
        </Button>
      </div>
      <input
        ref={archivo}
        type="file"
        accept=".json,application/json"
        className="hidden"
        data-archivo-copia
        onChange={(e) => void elegir(e.target.files?.[0])}
      />

      {estado.paso === 'revisar' && (
        <Revisar
          copia={estado.copia}
          antes={resumir(avance, simulacro)}
          despues={resumir(estado.copia.avance, estado.copia.simulacro)}
          confirmar={() => confirmar(estado.copia)}
          cancelar={() => setEstado({ paso: 'nada' })}
        />
      )}
      {estado.paso === 'mensaje' && (
        <p
          role={estado.error ? 'alert' : 'status'}
          data-mensaje-copia={estado.error ? 'error' : 'ok'}
          className={estado.error ? 'rounded-[10px] bg-no px-4 py-3 font-semibold text-no-texto' : 'font-semibold'}
        >
          {estado.texto}
        </p>
      )}
      {hayDeshacer && estado.paso !== 'revisar' && (
        estado.paso === 'deshacer' ? (
          <div className="grid gap-3 rounded-xl bg-card p-4" data-confirmar-deshacer>
            <p className="font-semibold">
              Vuelves a tu avance de antes de restaurar (el {fecha(hayDeshacer.fecha)}). Se borra todo lo que practicaste
              después de restaurar. ¿Deshaces la restauración?
            </p>
            <Button variant="default" data-si onClick={volver}>
              Deshacer la restauración
            </Button>
            <Button data-no onClick={() => setEstado({ paso: 'nada' })}>
              Cancelar
            </Button>
          </div>
        ) : (
          <button
            type="button"
            data-deshacer
            onClick={() => setEstado({ paso: 'deshacer' })}
            className="cursor-pointer justify-self-start py-2 font-semibold underline"
          >
            Deshacer la última restauración
          </button>
        )
      )}
    </section>
  )
}

/** Como en el inicio: "Dominas X de 200 · Y aprendidas · Z por repasar", sin cuentas en 0. */
function partes(r: Resumen) {
  const c = r.cuenta
  const lista = [...(c.dominadas ? [principal(c)] : []), ...resto(c)]
  if (!lista.length) lista.push('Ninguna pregunta practicada')
  if (r.simulacros) lista.push(`${r.simulacros} ${r.simulacros === 1 ? 'simulacro' : 'simulacros'}`)
  if (r.intento && !r.intento.vencido) lista.push(`un simulacro en curso (quedan ${reloj(r.intento.quedaMs)})`)
  return lista
}

function Linea({ titulo, r }: { titulo: string; r: Resumen }) {
  return (
    <li className="grid gap-0.5">
      <b>{titulo}</b>
      <span>
        <Separados
          partes={partes(r)}
        />
      </span>
    </li>
  )
}

function Revisar({
  copia,
  antes,
  despues,
  confirmar,
  cancelar,
}: {
  copia: Copia
  antes: Resumen
  despues: Resumen
  confirmar: () => void
  cancelar: () => void
}) {
  return (
    <div className="grid gap-3 rounded-xl bg-card p-4" data-revisar-copia>
      <ul className="grid gap-2.5">
        <Linea titulo={`La copia, del ${fecha(copia.fecha)}`} r={despues} />
        <Linea titulo="Lo que tienes ahora" r={antes} />
      </ul>
      {despues.intento?.vencido && (
        <p data-vencido>
          La copia trae un simulacro cuyo tiempo ya terminó ({despues.intento.respondidas} de {CANTIDAD} respondidas). Se
          entregará al restaurar y sus respuestas contarán para tu avance.
        </p>
      )}
      <p className="font-semibold text-no-texto">
        Restaurar reemplaza todo tu avance y tus simulacros por los de la copia. ¿Restauras la copia?
      </p>
      <Button variant="default" data-si onClick={confirmar}>
        Restaurar la copia
      </Button>
      <Button data-no onClick={cancelar}>
        Cancelar
      </Button>
    </div>
  )
}
