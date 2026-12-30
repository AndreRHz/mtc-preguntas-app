import { useRegisterSW } from 'virtual:pwa-register/react'
import { Button } from '@/components/ui/button'

/**
 * Registra el service worker (uso sin internet) y avisa cuando hay una versión
 * nueva. Nunca recarga solo, tampoco durante un simulacro: espera a "Actualizar".
 * El avance y el simulacro están en localStorage, así que no se pierden.
 */
export function AvisoVersion() {
  const {
    needRefresh: [hayNueva],
    updateServiceWorker,
  } = useRegisterSW({
    // Si la app queda abierta mucho tiempo, busca versiones nuevas cada hora.
    onRegisteredSW(_url, registro) {
      if (registro) setInterval(() => void registro.update(), 60 * 60 * 1000)
    },
  })
  if (!hayNueva) return null
  return (
    <>
      {/* Espacio para que la franja no tape el final de la página */}
      <div className="h-20" aria-hidden />
      <div
      role="status"
      data-version-nueva
      className="fixed inset-x-0 bottom-0 z-20 flex flex-wrap items-center justify-center gap-x-4 gap-y-2 border-t-2 border-tinta bg-senal px-4 py-3 text-tinta"
    >
      <b>Hay una versión nueva</b>
      <Button variant="cabecera" data-actualizar onClick={() => void updateServiceWorker(true)}>
        Actualizar
      </Button>
      </div>
    </>
  )
}
