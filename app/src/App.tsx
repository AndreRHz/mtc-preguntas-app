import { useEffect, useRef, useState } from 'react'
import { Button } from '@/components/ui/button'
import { AvisoVersion } from '@/componentes/AvisoVersion'
import { Pasos } from '@/componentes/Pasos'
import { buscarFamilia } from '@/familias'
import { RESTAURADO, useAvance } from '@/lib/avance'
import { ir, irSimulacro, useRuta } from '@/lib/ruta'
import { useSimulacro } from '@/lib/simulacro'
import { Comparar } from '@/pantallas/Comparar'
import { Ficha } from '@/pantallas/Ficha'
import { Inicio } from '@/pantallas/Inicio'
import { Preguntas } from '@/pantallas/Preguntas'
import { Simulacro } from '@/pantallas/Simulacro'

const bloque = 'px-[max(5vw,16px)] *:mx-auto *:max-w-[860px]'

export default function App() {
  const ruta = useRuta()
  const { avance, responder, responderVarias, terminarEjercicio, guardarRonda } = useAvance()
  // El simulacro vive aquí: al llegar a 0 se entrega en cualquier pantalla.
  const sim = useSimulacro(responderVarias)
  const main = useRef<HTMLElement>(null)
  // Al restaurar o deshacer una copia, se descarta lo que esté abierto (una ronda).
  const [restauraciones, setRestauraciones] = useState(0)
  useEffect(() => {
    const alRestaurar = () => setRestauraciones((n) => n + 1)
    addEventListener(RESTAURADO, alRestaurar)
    return () => removeEventListener(RESTAURADO, alRestaurar)
  }, [])
  const familia = ruta.familia ? buscarFamilia(ruta.familia) : undefined
  // Última familia abierta: al volver al inicio, se abre su tema. Al abrir o
  // recargar la app no hay ninguna.
  const [ultima, setUltima] = useState<string>()
  if (familia && familia.id !== ultima) setUltima(familia.id)
  if (ruta.simulacro && ultima) setUltima(undefined)
  const desde = familia ? undefined : ultima
  // Si se llegó a la ficha desde el resultado del simulacro, la cabecera ofrece volver.
  const [desdeResultado, setDesdeResultado] = useState(false)
  if (desdeResultado && !familia && !ruta.simulacro) setDesdeResultado(false) // en el inicio se olvida

  const arriba = () => {
    scrollTo(0, 0)
    main.current?.focus({ preventScroll: true })
  }
  // Cada cambio de pantalla empieza arriba, salvo al volver al inicio desde una
  // familia: ahí el inicio deja la pantalla a la altura de esa familia.
  useEffect(() => {
    if (!desde) arriba()
  }, [ruta.vez]) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <>
      <header className={`${bloque} bg-senal py-[18px] text-tinta`}>
        <div className="flex flex-wrap items-center gap-3">
          <b className="flex-1 text-[19px] font-extrabold">Practica tu balotario A-I</b>
          {familia && desdeResultado && (
            <Button variant="cabecera" id="volver-resultado" onClick={() => irSimulacro('resultado')}>
              Volver al resultado
            </Button>
          )}
          {(familia || ruta.simulacro) && (
            <Button variant="cabecera" id="familias" onClick={() => ir(null)}>
              Familias
            </Button>
          )}
        </div>
      </header>
      <main ref={main} tabIndex={-1} className={`${bloque} pt-[26px] pb-11 outline-0`}>
        {ruta.simulacro ? (
          <div className="grid gap-4">
            <Simulacro
              vista={ruta.simulacro}
              {...sim}
              verFicha={(id) => {
                setDesdeResultado(true)
                ir(id)
              }}
              irAlInicio={() => ir(null)}
            />
          </div>
        ) : !familia ? (
          <Inicio
            avance={avance}
            abrir={(id) => ir(id)}
            desde={desde}
            simulacro={sim.simulacro}
            ahora={sim.ahora}
          />
        ) : (
          <div>
            <Pasos actual={ruta.paso} ir={(p) => ir(familia.id, p)} />
            {/* key: cada navegación empieza el paso de cero */}
            <div className="grid gap-4" key={`${ruta.vez}-${restauraciones}`}>
              {ruta.paso === 'ficha' && <Ficha familia={familia} seguir={() => ir(familia.id, 'comparar')} />}
              {ruta.paso === 'comparar' && (
                <Comparar
                  familia={familia}
                  alTerminar={() => terminarEjercicio(familia.id)}
                  irAPreguntas={() => ir(familia.id, 'preguntas')}
                />
              )}
              {ruta.paso === 'preguntas' && (
                <Preguntas
                  familia={familia}
                  responder={responder}
                  avance={avance.preguntas}
                  guardada={avance.rondas[familia.id]}
                  guardarRonda={guardarRonda}
                  irAlInicio={() => ir(null)}
                  arriba={arriba}
                />
              )}
            </div>
          </div>
        )}
      </main>
      <footer className={`${bloque} border-t pt-[18px] pb-8`}>
        <div className="grid gap-2 text-[15px] text-muted-foreground" data-pie>
          <p>
            Las 200 preguntas del balotario A-I. Proyecto independiente: no es una página del MTC. Preguntas del balotario
            publicado en gob.pe (versión de enero de 2018).
          </p>
          <p>Tu avance se guarda solo en este navegador.</p>
          <p>
            <a
              href="https://github.com/AndreRHz/mtc-preguntas-app/issues"
              target="_blank"
              rel="noopener noreferrer"
              className="font-semibold text-foreground underline underline-offset-4"
              data-reportar
            >
              Reportar un error
            </a>
          </p>
        </div>
      </footer>
      <AvisoVersion />
    </>
  )
}
