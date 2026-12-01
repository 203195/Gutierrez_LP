import { useMemo, useState } from 'react';
import { Dice5, Timer } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ErrorBar,
  Legend,
  Line,
  ComposedChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { api } from '../services/api';
import { usePeticion } from '../hooks/usePeticion';
import ExplicacionIA from '../components/ExplicacionIA';
import { BotonCarga, EncabezadoModulo, Insignia, MensajeError, Metrica, Vacio, fmt } from '../components/ui';

const EJEMPLOS_N = [
  ['97', 'primo'],
  ['561', 'Carmichael'],
  ['8911', 'muchos mentirosos'],
  ['3215031751', 'pseudoprimo fuerte (2,3,5,7)'],
  ['170141183460469231731687303715884105727', 'Mersenne 2¹²⁷−1'],
];

function PruebaMillerRabin() {
  const [n, setN] = useState('8911');
  const [k, setK] = useState(3);
  const [semilla, setSemilla] = useState(2026);
  const { datos, cargando, error, ejecutar, limpiarError } = usePeticion(api.millerRabin);
  const correr = () => ejecutar({ n: n.trim(), k: Number(k), semilla: Number(semilla) });

  return (
    <div className="grid gap-5 lg:grid-cols-[340px,1fr]">
      <div className="tarjeta space-y-3">
        <h3 className="titulo-seccion">Miller-Rabin paso a paso</h3>
        <div>
          <label className="etiqueta">n (entero, se envía como texto)</label>
          <input className="campo font-mono" value={n} onChange={(e) => setN(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && correr()} />
          <div className="mt-1.5 flex flex-wrap gap-1">
            {EJEMPLOS_N.map(([v, t]) => (
              <button key={v} className="chip bg-slate-100 text-slate-700 hover:bg-marca-100" onClick={() => setN(v)} title={v}>{t}</button>
            ))}
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="etiqueta">Rondas k</label>
            <input type="number" min={1} max={64} className="campo" value={k} onChange={(e) => setK(e.target.value)} />
          </div>
          <div>
            <label className="etiqueta">Semilla</label>
            <input type="number" min={0} className="campo" value={semilla} onChange={(e) => setSemilla(e.target.value)} />
          </div>
        </div>
        <BotonCarga cargando={cargando} onClick={correr}>
          <Dice5 className="h-4 w-4" /> Probar primalidad
        </BotonCarga>
        <MensajeError error={error} onCerrar={limpiarError} />
      </div>

      <div className="space-y-4">
        {!datos ? (
          <Vacio>{cargando ? 'Probando…' : 'Prueba un número; cambia la semilla para ver cómo cambian las bases aleatorias.'}</Vacio>
        ) : (
          <>
            <div className="tarjeta space-y-3">
              <div className="flex flex-wrap items-center gap-3">
                <span className={`chip text-sm ${datos.veredicto === 'compuesto' ? 'bg-rose-100 text-rose-800' : 'bg-emerald-100 text-emerald-800'}`}>{datos.veredicto.toUpperCase()}</span>
                {datos.correcto !== null && <Insignia ok={datos.correcto} si="Coincide con la verificación determinista" no="¡Error del Monte Carlo!" />}
                <span className="text-sm text-slate-500">n − 1 = 2<sup>{datos.s}</sup> · {datos.d.length > 30 ? `${datos.d.slice(0, 30)}…` : datos.d}</span>
              </div>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                <Metrica etiqueta="Rondas usadas" valor={`${datos.rondas.length}/${datos.k}`} />
                <Metrica etiqueta="Cota de error" valor={datos.cota_error ? datos.cota_error.toExponential(2) : '0'} tono="ambar" />
                <Metrica etiqueta="Tiempo" valor={fmt(datos.tiempo_ms, 4)} unidad="ms" tono="verde" />
                <Metrica etiqueta="Memoria" valor={fmt(datos.memoria_kb, 2)} unidad="KB" tono="azul" />
              </div>
              <p className="text-sm text-slate-600">{datos.nota}</p>
              {datos.rondas.length > 0 && (
                <div className="max-h-56 overflow-auto">
                  <table className="tabla">
                    <thead><tr><th>Ronda</th><th>Base a</th><th>x = a^d mod n, x², …</th><th>¿Testigo?</th></tr></thead>
                    <tbody>
                      {datos.rondas.map((r) => (
                        <tr key={r.ronda}>
                          <td className="numero">{r.ronda}</td>
                          <td className="numero max-w-[140px] truncate" title={r.base}>{r.base}</td>
                          <td className="max-w-[320px] truncate font-mono text-xs" title={r.secuencia.join(' → ')}>{r.secuencia.join(' → ')}</td>
                          <td>{r.testigo ? <span className="chip bg-rose-100 text-rose-800">Sí: compuesto</span> : <span className="chip bg-slate-100 text-slate-600">No</span>}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
            <ExplicacionIA modulo="miller_rabin" traza={datos} />
          </>
        )}
      </div>
    </div>
  );
}

function histograma(valores, cubetas = 12) {
  if (!valores?.length) return [];
  const min = Math.min(...valores);
  const max = Math.max(...valores);
  const ancho = (max - min) / cubetas || 1;
  const conteo = Array.from({ length: cubetas }, (_, i) => ({ rango: `${fmt(min + i * ancho, 3)}`, desde: min + i * ancho, ejecuciones: 0 }));
  for (const v of valores) conteo[Math.min(cubetas - 1, Math.floor((v - min) / ancho))].ejecuciones += 1;
  return conteo;
}

function Benchmark() {
  const [ensayos, setEnsayos] = useState(400);
  const [nQs, setNQs] = useState(2000);
  const [entrada, setEntrada] = useState('ordenada');
  const { datos, cargando, error, ejecutar, limpiarError } = usePeticion(api.benchmarkProbabilista);
  const correr = () =>
    ejecutar({ ensayos: Number(ensayos), n_quicksort: Number(nQs), ensayos_quicksort: 60, entrada_quicksort: entrada, ks: [1, 2, 3, 4, 5, 6, 8] });

  const serieMC = useMemo(
    () =>
      datos?.monte_carlo.map((f) => ({
        k: `k=${f.k}`,
        empirico: f.error_empirico > 0 ? f.error_empirico : null,
        teorica: f.cota_teorica,
        ic: f.error_empirico > 0 ? [f.error_empirico - Math.max(f.ic95_inferior, 1e-6), f.ic95_superior - f.error_empirico] : undefined,
        tiempo: f.tiempo_medio_ms,
      })) || [],
    [datos],
  );
  const hist = useMemo(() => histograma(datos?.las_vegas.tiempos_ms), [datos]);

  return (
    <div className="space-y-4">
      <div className="tarjeta space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h3 className="titulo-seccion">Benchmark en vivo: Monte Carlo vs Las Vegas</h3>
            <p className="max-w-3xl text-sm text-slate-600">
              <b>Monte Carlo</b> (Miller-Rabin): tiempo fijo, la respuesta puede fallar. <b>Las Vegas</b> (Quicksort aleatorizado): respuesta siempre correcta, el tiempo varía.
            </p>
          </div>
          <div className="flex flex-wrap items-end gap-3">
            <div className="w-28">
              <label className="etiqueta">Ensayos MR</label>
              <input type="number" className="campo" value={ensayos} onChange={(e) => setEnsayos(e.target.value)} />
            </div>
            <div className="w-28">
              <label className="etiqueta">n quicksort</label>
              <input type="number" className="campo" value={nQs} onChange={(e) => setNQs(e.target.value)} />
            </div>
            <div>
              <label className="etiqueta">Entrada</label>
              <select className="campo" value={entrada} onChange={(e) => setEntrada(e.target.value)}>
                <option value="ordenada">ya ordenada (peor caso)</option>
                <option value="aleatoria">aleatoria</option>
              </select>
            </div>
            <BotonCarga cargando={cargando} onClick={correr} textoCarga="Ejecutando benchmark…">
              <Timer className="h-4 w-4" /> Ejecutar benchmark
            </BotonCarga>
          </div>
        </div>
        <MensajeError error={error} onCerrar={limpiarError} />
        {!datos ? (
          <Vacio>{cargando ? 'Corriendo miles de pruebas de Miller-Rabin y decenas de quicksorts…' : 'Ejecuta el benchmark (tarda unos segundos).'}</Vacio>
        ) : (
          <div className="grid gap-5 xl:grid-cols-2">
            <div className="space-y-2">
              <p className="font-semibold text-tinta">Monte Carlo · probabilidad de error vs k</p>
              <p className="text-xs text-slate-500">
                Compuestos con muchos “mentirosos” ({Object.entries(datos.proporcion_mentirosos).map(([n, p]) => `${n}: ${fmt(p * 100, 1)}%`).join(', ')}). Barras de error: IC 95 % (Wilson). Eje Y logarítmico; k sin errores no se dibuja.
              </p>
              <ResponsiveContainer width="100%" height={260}>
                <ComposedChart data={serieMC} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="k" />
                  <YAxis scale="log" domain={[1e-5, 1]} allowDataOverflow tickFormatter={(v) => v.toExponential(0)} />
                  <Tooltip formatter={(v, k) => [Array.isArray(v) ? '' : Number(v).toExponential(3), k]} />
                  <Legend />
                  <Bar dataKey="empirico" name="Error empírico" fill="#7c3aed" radius={[4, 4, 0, 0]}>
                    <ErrorBar dataKey="ic" width={6} stroke="#4c1d95" />
                  </Bar>
                  <Line dataKey="teorica" name="Cota teórica 4⁻ᵏ" stroke="#e11d48" strokeWidth={2.5} strokeDasharray="5 4" />
                </ComposedChart>
              </ResponsiveContainer>
              <table className="tabla">
                <thead><tr><th>k</th><th>Errores</th><th>Empírico</th><th>IC 95 %</th><th>4⁻ᵏ</th><th>ms/prueba</th></tr></thead>
                <tbody>
                  {datos.monte_carlo.map((f) => (
                    <tr key={f.k}>
                      <td className="numero">{f.k}</td>
                      <td className="numero">{f.errores}/{f.ensayos}</td>
                      <td className="numero">{f.error_empirico.toExponential(2)}</td>
                      <td className="numero text-xs">[{f.ic95_inferior.toExponential(1)}, {f.ic95_superior.toExponential(1)}]</td>
                      <td className="numero">{f.cota_teorica.toExponential(2)}</td>
                      <td className="numero">{fmt(f.tiempo_medio_ms, 5)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="space-y-2">
              <p className="font-semibold text-tinta">Las Vegas · distribución del tiempo (n = {datos.las_vegas.n}, {datos.las_vegas.ensayos} ejecuciones)</p>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                <Metrica etiqueta="Correctas" valor={`${fmt(datos.las_vegas.porcentaje_correcto, 0)}%`} tono="verde" />
                <Metrica etiqueta="Media" valor={fmt(datos.las_vegas.tiempo.media, 3)} unidad="ms" />
                <Metrica etiqueta="Mín – Máx" valor={`${fmt(datos.las_vegas.tiempo.minimo, 2)}–${fmt(datos.las_vegas.tiempo.maximo, 2)}`} unidad="ms" tono="ambar" />
                <Metrica etiqueta="Memoria" valor={fmt(datos.las_vegas.memoria_kb, 1)} unidad="KB" tono="azul" />
              </div>
              <ResponsiveContainer width="100%" height={200}>
                <BarChart data={hist} margin={{ top: 5, right: 10, left: -10, bottom: 15 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="rango" tick={{ fontSize: 10 }} label={{ value: 'tiempo (ms)', position: 'insideBottom', offset: -10, fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="ejecuciones" fill="#0ca678" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
              <div className="rounded-lg bg-slate-50 p-3 text-sm">
                <p className="font-semibold">Comparaciones: aleatorizado vs determinista (pivote fijo)</p>
                <p className="mt-1 text-slate-600">
                  Aleatorizado: media <span className="numero font-semibold">{fmt(datos.las_vegas.comparaciones_resumen.media, 0)}</span> (±{fmt(datos.las_vegas.comparaciones_resumen.desviacion, 0)}) ·
                  Determinista: <span className="numero font-semibold text-rose-700">{datos.las_vegas.determinista.comparaciones.toLocaleString('es-MX')}</span> en{' '}
                  <span className="numero">{fmt(datos.las_vegas.determinista.tiempo_ms, 2)} ms</span>
                </p>
                <p className="mt-1 text-xs text-slate-500">Con entrada ya ordenada el pivote fijo produce particiones vacías → n(n−1)/2 comparaciones, O(n²). El pivote aleatorio lo evita en esperanza.</p>
              </div>
              <p className="text-xs text-slate-500">Tiempo total del benchmark: {fmt(datos.tiempo_total_ms / 1000, 2)} s</p>
            </div>
          </div>
        )}
      </div>
      {datos && <ExplicacionIA modulo="benchmark_probabilista" traza={datos} titulo="Explicación del benchmark" />}
    </div>
  );
}

export default function ModuloProbabilistas() {
  return (
    <section className="space-y-6">
      <EncabezadoModulo
        numero={5}
        titulo="Algoritmos probabilistas: Monte Carlo y Las Vegas"
        descripcion="Miller-Rabin decide primalidad con k rondas de bases aleatorias (puede equivocarse con probabilidad ≤ 4⁻ᵏ). Quicksort aleatorizado siempre ordena bien, pero su tiempo es una variable aleatoria."
        criterio="3.2"
      />
      <PruebaMillerRabin />
      <Benchmark />
    </section>
  );
}
