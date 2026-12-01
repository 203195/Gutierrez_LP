import { useEffect, useState } from 'react';
import { Gauge, Scissors } from 'lucide-react';
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../services/api';
import { usePeticion } from '../hooks/usePeticion';
import ExplicacionIA from '../components/ExplicacionIA';
import { BotonCarga, EncabezadoModulo, MensajeError, Metrica, Vacio, fmt } from '../components/ui';

const PRECIOS_CLRS = [1, 5, 8, 9, 10, 17, 17, 20, 24, 30];
const PALETA = ['#3b5bdb', '#0ca678', '#f59f00', '#e8590c', '#ae3ec9', '#1098ad', '#d6336c', '#5c940d'];

function VarillaCortada({ cortes, precios }) {
  const total = cortes.reduce((a, b) => a + b, 0);
  return (
    <div className="flex h-12 w-full overflow-hidden rounded-lg border-2 border-slate-700">
      {cortes.map((c, i) => (
        <div
          key={i}
          className="flex flex-col items-center justify-center border-r-2 border-dashed border-white text-xs font-semibold text-white last:border-r-0"
          style={{ width: `${(c / total) * 100}%`, background: PALETA[(c - 1) % PALETA.length] }}
          title={`Pieza de ${c} → $${precios[c - 1]}`}
        >
          <span>{c}</span>
          <span className="text-[10px] opacity-90">${precios[c - 1]}</span>
        </div>
      ))}
    </div>
  );
}

export default function ModuloVarillas() {
  const [precios, setPrecios] = useState(PRECIOS_CLRS.join(', '));
  const [longitud, setLongitud] = useState(8);
  const [nMax, setNMax] = useState(18);
  const resolver = usePeticion(api.varilla);
  const bench = usePeticion(api.benchmarkVarilla);
  const [errorLocal, setErrorLocal] = useState(null);

  const parsearPrecios = () => {
    const lista = precios.split(',').map((p) => p.trim()).filter(Boolean).map(Number);
    if (lista.some((x) => Number.isNaN(x))) {
      setErrorLocal({ message: 'Los precios deben ser números separados por coma.', detalles: [] });
      return null;
    }
    setErrorLocal(null);
    return lista;
  };

  const calcular = () => {
    const lista = parsearPrecios();
    if (lista) resolver.ejecutar({ precios: lista, longitud: Number(longitud), comparar_recursion: true });
  };
  const correrBench = () => {
    const lista = parsearPrecios();
    if (lista) bench.ejecutar({ precios: lista, n_max: Number(nMax) });
  };

  useEffect(() => {
    calcular();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const d = resolver.datos;
  // Longitudes visitadas al reconstruir: n, n - s[n], ...
  const ruta = new Set();
  if (d) {
    let k = d.longitud;
    while (k > 0) {
      ruta.add(k);
      k -= d.tabla[k].primer_corte;
    }
  }

  return (
    <section className="space-y-6">
      <EncabezadoModulo
        numero={4}
        titulo="Corte de varillas: tabulación O(n²) vs recursión O(2ⁿ)"
        descripcion="Dada una tabla de precios por longitud, ¿cómo cortar una varilla para ganar lo máximo? La programación dinámica resuelve cada subproblema una sola vez y reconstruye los cortes exactos; la recursión ingenua repite el mismo trabajo una y otra vez."
        criterio="3.1"
      />

      <div className="grid gap-5 lg:grid-cols-[340px,1fr]">
        <div className="tarjeta space-y-4">
          <div>
            <label className="etiqueta">Precios p[1], p[2], … (separados por coma)</label>
            <textarea rows={2} className="campo font-mono" value={precios} onChange={(e) => setPrecios(e.target.value)} />
            <p className="mt-1 text-xs text-slate-500">Por defecto: tabla de Cormen et al. (CLRS, cap. 15).</p>
          </div>
          <div>
            <label className="etiqueta">Longitud de la varilla (n)</label>
            <input type="number" min={1} max={500} className="campo" value={longitud} onChange={(e) => setLongitud(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && calcular()} />
            <p className="mt-1 text-xs text-slate-500">La recursión ingenua solo se ejecuta si n ≤ 20.</p>
          </div>
          <BotonCarga cargando={resolver.cargando} onClick={calcular} textoCarga="Resolviendo…">
            <Scissors className="h-4 w-4" /> Calcular cortes
          </BotonCarga>
          <MensajeError error={errorLocal || resolver.error} onCerrar={() => { setErrorLocal(null); resolver.limpiarError(); }} />
        </div>

        <div className="space-y-4">
          {!d ? (
            <Vacio>{resolver.cargando ? 'Calculando…' : 'Calcula una varilla.'}</Vacio>
          ) : (
            <>
              <div className="tarjeta space-y-3">
                <div className="flex items-baseline justify-between">
                  <h3 className="titulo-seccion">Solución óptima para n = {d.longitud}</h3>
                  <span className="numero text-2xl font-bold text-emerald-700">${fmt(d.tabulacion.ingreso, 2)}</span>
                </div>
                <VarillaCortada cortes={d.tabulacion.cortes} precios={d.precios} />
                <p className="text-sm text-slate-600">Cortes: <span className="font-mono">{d.tabulacion.cortes.join(' + ')}</span> = {d.longitud}</p>
              </div>
              <div className="grid gap-4 md:grid-cols-2">
                <div className="tarjeta space-y-2 border-emerald-200">
                  <p className="font-semibold text-emerald-800">Tabulación (bottom-up) · {d.tabulacion.complejidad}</p>
                  <div className="grid grid-cols-2 gap-2">
                    <Metrica etiqueta="Tiempo" valor={fmt(d.tabulacion.tiempo_ms, 4)} unidad="ms" tono="verde" />
                    <Metrica etiqueta="Memoria" valor={fmt(d.tabulacion.memoria_kb, 2)} unidad="KB" tono="verde" />
                    <Metrica etiqueta="Subproblemas" valor={d.tabulacion.subproblemas} />
                    <Metrica etiqueta="Operaciones" valor={d.tabulacion.operaciones.toLocaleString('es-MX')} />
                  </div>
                </div>
                <div className="tarjeta space-y-2 border-rose-200">
                  <p className="font-semibold text-rose-800">Recursión ingenua · O(2ⁿ)</p>
                  {d.recursion ? (
                    <>
                      <div className="grid grid-cols-2 gap-2">
                        <Metrica etiqueta="Tiempo" valor={fmt(d.recursion.tiempo_ms, 4)} unidad="ms" tono="rojo" />
                        <Metrica etiqueta="Memoria" valor={fmt(d.recursion.memoria_kb, 2)} unidad="KB" tono="rojo" />
                        <Metrica etiqueta="Llamadas" valor={d.recursion.llamadas.toLocaleString('es-MX')} />
                        <Metrica etiqueta="Mismo resultado" valor={d.coinciden ? 'Sí ✓' : 'No ✗'} tono={d.coinciden ? 'verde' : 'rojo'} />
                      </div>
                      <p className="text-xs text-slate-500">
                        Tabulación {fmt(d.recursion.tiempo_ms / Math.max(d.tabulacion.tiempo_ms, 1e-6), 0)}× más rápida.
                      </p>
                    </>
                  ) : (
                    <p className="rounded bg-amber-50 p-2 text-sm text-amber-800">{d.aviso}</p>
                  )}
                </div>
              </div>
              <div className="tarjeta">
                <h3 className="titulo-seccion mb-2">Tabla de programación dinámica</h3>
                <p className="mb-2 text-xs text-slate-500">r[j] = ingreso óptimo para longitud j · s[j] = primer corte óptimo. En amarillo, las celdas que se recorren para reconstruir la solución (n → n − s[n] → …).</p>
                <div className="max-h-64 overflow-auto">
                  <table className="tabla">
                    <thead><tr><th>j</th><th>r[j]</th><th>s[j]</th><th>p[j]</th></tr></thead>
                    <tbody>
                      {d.tabla.map((f) => (
                        <tr key={f.longitud} className={ruta.has(f.longitud) ? 'bg-amber-50 font-semibold' : ''}>
                          <td className="numero">{f.longitud}</td>
                          <td className="numero">{fmt(f.ingreso_optimo, 2)}</td>
                          <td className="numero">{f.primer_corte || '—'}</td>
                          <td className="numero text-slate-400">{d.precios[f.longitud - 1] ?? '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
              <ExplicacionIA modulo="varillas" traza={d} />
            </>
          )}
        </div>
      </div>

      <div className="tarjeta space-y-3">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h3 className="titulo-seccion">Benchmark: crecimiento del tiempo con n</h3>
            <p className="text-sm text-slate-600">Ejecuta ambos enfoques para n = 1…n<sub>máx</sub>. Eje Y logarítmico: la recursión es una recta (exponencial), la tabulación casi plana.</p>
          </div>
          <div className="flex items-end gap-3">
            <div>
              <label className="etiqueta">n máximo: <span className="numero text-marca-600">{nMax}</span></label>
              <input type="range" min={5} max={20} value={nMax} onChange={(e) => setNMax(Number(e.target.value))} className="w-40 accent-marca-500" />
            </div>
            <BotonCarga cargando={bench.cargando} onClick={correrBench} textoCarga="Midiendo…">
              <Gauge className="h-4 w-4" /> Ejecutar benchmark
            </BotonCarga>
          </div>
        </div>
        <MensajeError error={bench.error} onCerrar={bench.limpiarError} />
        {bench.datos ? (
          <div className="grid gap-4 lg:grid-cols-2">
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={bench.datos.filas} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="n" />
                <YAxis scale="log" domain={['auto', 'auto']} allowDataOverflow tickFormatter={(v) => fmt(v, 3)} label={{ value: 'ms', angle: -90, position: 'insideLeft', fontSize: 11 }} />
                <Tooltip formatter={(v, k) => [`${fmt(v, 4)} ms`, k]} />
                <Legend />
                <Line dataKey="recursion_ms" name="Recursión O(2ⁿ)" stroke="#e11d48" strokeWidth={2.5} />
                <Line dataKey="tabulacion_ms" name="Tabulación O(n²)" stroke="#059669" strokeWidth={2.5} />
              </LineChart>
            </ResponsiveContainer>
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={bench.datos.filas} margin={{ top: 5, right: 20, left: 10, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="n" />
                <YAxis scale="log" domain={['auto', 'auto']} allowDataOverflow tickFormatter={(v) => v.toLocaleString('es-MX')} />
                <Tooltip formatter={(v, k) => [v.toLocaleString('es-MX'), k]} />
                <Legend />
                <Line dataKey="llamadas_recursion" name="Llamadas recursivas" stroke="#e11d48" strokeWidth={2.5} />
                <Line dataKey="operaciones_tabulacion" name="Operaciones tabulación" stroke="#059669" strokeWidth={2.5} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <Vacio>{bench.cargando ? 'Midiendo…' : 'Ejecuta el benchmark para graficar.'}</Vacio>
        )}
      </div>
    </section>
  );
}
