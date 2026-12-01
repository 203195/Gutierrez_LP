import { AlertTriangle, Loader2, X } from 'lucide-react';

export function Spinner({ texto = 'Procesando…', className = '' }) {
  return (
    <span className={`inline-flex items-center gap-2 text-sm text-slate-500 ${className}`} role="status" aria-live="polite">
      <Loader2 className="h-4 w-4 animate-spin" />
      {texto}
    </span>
  );
}

export function BotonCarga({ cargando, children, textoCarga = 'Calculando…', className = 'boton', ...props }) {
  return (
    <button className={className} disabled={cargando || props.disabled} {...props}>
      {cargando ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
      {cargando ? textoCarga : children}
    </button>
  );
}

export function MensajeError({ error, onCerrar }) {
  if (!error) return null;
  return (
    <div className="flex items-start gap-3 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-800" role="alert">
      <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
      <div className="flex-1">
        <p className="font-semibold">{error.message}</p>
        {error.detalles?.length > 0 && (
          <ul className="mt-1 list-disc space-y-0.5 pl-4">
            {error.detalles.map((d, i) => (
              <li key={i}>
                <span className="font-mono text-xs">{d.campo}</span>: {d.mensaje}
              </li>
            ))}
          </ul>
        )}
      </div>
      {onCerrar && (
        <button onClick={onCerrar} className="text-red-500 hover:text-red-700" aria-label="Cerrar">
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}

export function Metrica({ etiqueta, valor, unidad, tono = 'slate' }) {
  const tonos = {
    slate: 'bg-slate-50 text-slate-800',
    azul: 'bg-marca-50 text-marca-700',
    verde: 'bg-emerald-50 text-emerald-800',
    ambar: 'bg-amber-50 text-amber-800',
    rojo: 'bg-rose-50 text-rose-800',
  };
  return (
    <div className={`rounded-lg px-3 py-2 ${tonos[tono]}`}>
      <p className="text-[11px] font-semibold uppercase tracking-wide opacity-70">{etiqueta}</p>
      <p className="numero text-lg font-semibold">
        {valor}
        {unidad && <span className="ml-1 text-xs font-medium opacity-70">{unidad}</span>}
      </p>
    </div>
  );
}

export function Insignia({ ok, si = 'Aceptada', no = 'Rechazada' }) {
  return ok ? (
    <span className="chip bg-emerald-100 text-emerald-800">{si}</span>
  ) : (
    <span className="chip bg-rose-100 text-rose-800">{no}</span>
  );
}

export function EncabezadoModulo({ numero, titulo, descripcion, criterio }) {
  return (
    <div className="mb-5 flex flex-wrap items-end justify-between gap-3 border-b border-slate-200 pb-4">
      <div>
        <p className="text-xs font-semibold uppercase tracking-widest text-marca-500">Módulo {numero}</p>
        <h2 className="text-2xl font-bold text-tinta">{titulo}</h2>
        <p className="mt-1 max-w-3xl text-sm text-slate-600">{descripcion}</p>
      </div>
      {criterio && <span className="chip bg-slate-100 text-slate-600">Rúbrica {criterio}</span>}
    </div>
  );
}

export function Vacio({ children }) {
  return (
    <div className="flex min-h-[140px] items-center justify-center rounded-lg border border-dashed border-slate-300 p-6 text-center text-sm text-slate-500">
      {children}
    </div>
  );
}

export const fmt = (v, d = 3) => {
  if (v === null || v === undefined) return '—';
  if (typeof v !== 'number') return v;
  if (Math.abs(v) >= 1e6) return v.toLocaleString('es-MX');
  return Number(v.toFixed(d)).toLocaleString('es-MX', { maximumFractionDigits: d });
};
