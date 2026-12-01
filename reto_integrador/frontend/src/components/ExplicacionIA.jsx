import { useEffect } from 'react';
import { Bot, FileText, Sparkles } from 'lucide-react';
import { api } from '../services/api';
import { usePeticion } from '../hooks/usePeticion';
import { BotonCarga, MensajeError } from './ui';

/**
 * Panel de explicabilidad: manda la traza JSON determinista del módulo al backend, que la
 * traduce con el LLM o, si no está disponible, con una plantilla determinista.
 */
export default function ExplicacionIA({ modulo, traza, titulo = 'Explicación para principiantes' }) {
  const { datos, cargando, error, ejecutar, setDatos, limpiarError } = usePeticion(api.explicar);

  useEffect(() => {
    setDatos(null); // nueva traza → la explicación anterior ya no aplica
  }, [traza, setDatos]);

  if (!traza) return null;

  const esLLM = datos?.fuente === 'llm';

  return (
    <div className="rounded-xl border border-violet-200 bg-gradient-to-br from-violet-50 to-white p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Sparkles className="h-5 w-5 text-violet-600" />
          <h3 className="font-semibold text-violet-900">{titulo}</h3>
        </div>
        <BotonCarga
          cargando={cargando}
          textoCarga="Generando explicación…"
          className="boton bg-violet-600 hover:bg-violet-700"
          onClick={() => ejecutar({ modulo, traza })}
        >
          <Bot className="h-4 w-4" /> Explicar con IA
        </BotonCarga>
      </div>

      <div className="mt-3 space-y-3">
        <MensajeError error={error} onCerrar={limpiarError} />
        {datos && (
          <>
            <div className="flex flex-wrap items-center gap-2 text-xs">
              {esLLM ? (
                <span className="chip bg-violet-100 text-violet-800">
                  <Bot className="h-3 w-3" /> Generada por LLM · {datos.modelo}
                </span>
              ) : (
                <span className="chip bg-amber-100 text-amber-800">
                  <FileText className="h-3 w-3" /> Plantilla determinista (respaldo)
                </span>
              )}
              <span className="text-slate-500">{datos.tiempo_ms} ms</span>
            </div>
            {!esLLM && datos.motivo_respaldo && (
              <p className="text-xs text-amber-700">Motivo del respaldo: {datos.motivo_respaldo}</p>
            )}
            <div className="whitespace-pre-line rounded-lg bg-white p-4 text-sm leading-relaxed text-slate-700 shadow-sm">
              {datos.explicacion}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
