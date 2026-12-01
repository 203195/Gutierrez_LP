import { useEffect, useState } from 'react';
import { FlaskConical, ScanSearch } from 'lucide-react';
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../services/api';
import { usePeticion } from '../hooks/usePeticion';
import ExplicacionIA from '../components/ExplicacionIA';
import { BotonCarga, EncabezadoModulo, MensajeError, Metrica, Vacio, fmt } from '../components/ui';

const EJEMPLOS = {
  'Burbuja O(n²)': `def burbuja(arr):
    n = len(arr)
    for i in range(n):
        for j in range(n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr`,
  'Búsqueda binaria O(log n)': `def binaria(arr, x):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == x:
            return mid
        elif arr[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1`,
  'Triple anidado O(n³)': `def multiplicar(A, B):
    n = len(A)
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C`,
  'Fibonacci recursivo': `def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)`,
  'n · log n': `def suma_potencias(datos):
    total = 0
    for x in datos:
        p = len(datos)
        while p > 1:
            p //= 2
            total += x
    return total`,
};

const colorCota = (c) => {
  if (c.includes('!')) return 'bg-rose-200 text-rose-900';
  if (/\^[3-9]/.test(c)) return 'bg-rose-100 text-rose-800';
  if (c.includes('^2')) return 'bg-orange-100 text-orange-800';
  if (c.includes('n') && c !== 'O(1)') return 'bg-amber-50 text-amber-800';
  return 'bg-emerald-50 text-emerald-700';
};

function Auditoria() {
  const [codigo, setCodigo] = useState(EJEMPLOS['Burbuja O(n²)']);
  const { datos, cargando, error, ejecutar, limpiarError } = usePeticion(api.auditar);

  useEffect(() => {
    ejecutar({ codigo });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="space-y-4">
      <div className="grid gap-5 lg:grid-cols-2">
        <div className="tarjeta space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="titulo-seccion">Auditoría estática (AST)</h3>
            <select className="campo w-auto" onChange={(e) => setCodigo(EJEMPLOS[e.target.value])} defaultValue="">
              <option value="" disabled>Cargar ejemplo…</option>
              {Object.keys(EJEMPLOS).map((k) => <option key={k}>{k}</option>)}
            </select>
          </div>
          <textarea
            rows={14}
            spellCheck={false}
            className="campo bg-slate-900 font-mono text-[13px] leading-5 text-emerald-300"
            value={codigo}
            onChange={(e) => setCodigo(e.target.value)}
          />
          <div className="flex flex-wrap items-center gap-3">
            <BotonCarga cargando={cargando} onClick={() => ejecutar({ codigo })} textoCarga="Analizando…">
              <ScanSearch className="h-4 w-4" /> Auditar código
            </BotonCarga>
            <span className="text-xs text-slate-500">El código se analiza con <code>ast.parse</code>; nunca se ejecuta.</span>
          </div>
          <MensajeError error={error} onCerrar={limpiarError} />
        </div>

        <div className="tarjeta space-y-3">
          {!datos ? (
            <Vacio>{cargando ? 'Analizando…' : 'Audita un fragmento de Python.'}</Vacio>
          ) : (
            <>
              <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
                <Metrica etiqueta="Peor caso" valor={datos.complejidad_global.split(' + ')[0]} tono="rojo" />
                <Metrica etiqueta="Anidamiento" valor={datos.anidamiento_max} />
                <Metrica etiqueta="Nodos AST" valor={datos.nodos_ast} tono="azul" />
                <Metrica etiqueta="Análisis" valor={fmt(datos.metricas.tiempo_ms, 3)} unidad="ms" tono="verde" />
              </div>
              {datos.complejidad_global.includes('+') && (
                <p className="rounded bg-rose-50 px-3 py-2 text-xs text-rose-800">⚠ {datos.complejidad_global}</p>
              )}
              <div className="max-h-72 overflow-auto rounded-lg border border-slate-200">
                <table className="w-full font-mono text-[12px]">
                  <tbody>
                    {datos.lineas.map((l) => (
                      <tr key={l.numero} className="border-b border-slate-100">
                        <td className="w-8 select-none px-2 text-right text-slate-400">{l.numero}</td>
                        <td className="whitespace-pre px-2">{l.codigo}</td>
                        <td className="w-28 px-2 text-right">
                          {l.codigo.trim() && <span className={`chip ${colorCota(l.complejidad)}`}>{l.complejidad}</span>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {datos.bucles.length > 0 && (
                <ul className="space-y-1 text-xs text-slate-600">
                  {datos.bucles.map((b, i) => (
                    <li key={i}>
                      <span className="font-mono font-semibold">L{b.linea}</span> {b.tipo} (nivel {b.anidamiento}) → <span className="font-mono">{b.factor}</span>: {b.razon}
                    </li>
                  ))}
                </ul>
              )}
              {datos.funciones.map((f) => (
                <p key={f.nombre + f.linea} className="text-xs">
                  <span className="font-mono font-semibold">{f.nombre}()</span>: {f.complejidad}
                  {f.advertencia && <span className="ml-1 text-rose-700">— {f.advertencia}</span>}
                </p>
              ))}
            </>
          )}
        </div>
      </div>
      {datos && <ExplicacionIA modulo="complejidad" traza={datos} titulo="Explicación de la auditoría" />}
    </div>
  );
}

function RutaSVG({ ciudades, ruta, color }) {
  if (!ruta?.length) return null;
  const p = (i) => ciudades[i];
  const d = ruta.map((c, i) => `${i ? 'L' : 'M'} ${p(c).x * 2 + 10} ${p(c).y * 2 + 10}`).join(' ');
  return <path d={d} fill="none" stroke={color} strokeWidth={2} strokeLinejoin="round" opacity={0.85} />;
}

function ExperimentoTSP() {
  const [nMax, setNMax] = useState(9);
  const { datos, cargando, error, ejecutar, limpiarError } = usePeticion(api.tsp);
  const correr = () => ejecutar({ n_min: 3, n_max: nMax, semilla: 42, repeticiones: 3 });

  const serie = datos?.filas.map((f) => ({
    n: f.n,
    exacto: f.exacto.tiempo_ms,
    voraz: f.voraz.tiempo_ms,
    exacto_kb: f.exacto.memoria_kb,
    voraz_kb: f.voraz.memoria_kb,
  }));
  const ultima = datos?.filas[datos.filas.length - 1];

  return (
    <div className="space-y-4">
      <div className="tarjeta space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h3 className="titulo-seccion">Prueba empírica: TSP exacto O(n!) vs TSP voraz O(n²)</h3>
            <p className="text-sm text-slate-600">Se generan ciudades aleatorias (semilla 42) para n = 3…n<sub>máx</sub> y se miden ambos algoritmos.</p>
          </div>
          <div className="flex items-end gap-3">
            <div>
              <label className="etiqueta">n máximo: <span className="numero text-marca-600">{nMax}</span></label>
              <input type="range" min={4} max={10} value={nMax} onChange={(e) => setNMax(Number(e.target.value))} className="w-40 accent-marca-500" />
            </div>
            <BotonCarga cargando={cargando} onClick={correr} textoCarga="Ejecutando (n! crece rápido)…">
              <FlaskConical className="h-4 w-4" /> Ejecutar experimento
            </BotonCarga>
          </div>
        </div>
        <MensajeError error={error} onCerrar={limpiarError} />
        {!datos ? (
          <Vacio>{cargando ? 'Probando todas las permutaciones…' : 'Ejecuta el experimento para ver cómo explota O(n!).'}</Vacio>
        ) : (
          <div className="grid gap-5 lg:grid-cols-[1fr,260px]">
            <div className="space-y-3">
              <p className="text-xs text-slate-500">
                Auditoría AST del código real del backend: exacto <span className="font-mono font-semibold">{datos.auditoria_estatica.tsp_exacto}</span>, voraz{' '}
                <span className="font-mono font-semibold">{datos.auditoria_estatica.tsp_voraz}</span>. Eje Y en escala logarítmica.
              </p>
              <ResponsiveContainer width="100%" height={260}>
                <LineChart data={serie} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="n" label={{ value: 'n (ciudades)', position: 'insideBottom', offset: -2, fontSize: 11 }} />
                  <YAxis scale="log" domain={['auto', 'auto']} allowDataOverflow tickFormatter={(v) => fmt(v, 3)} label={{ value: 'ms', angle: -90, position: 'insideLeft', fontSize: 11 }} />
                  <Tooltip formatter={(v, k) => [`${fmt(v, 4)} ms`, k]} />
                  <Legend />
                  <Line type="monotone" dataKey="exacto" name="Exacto O(n!)" stroke="#e11d48" strokeWidth={2.5} dot />
                  <Line type="monotone" dataKey="voraz" name="Voraz O(n²)" stroke="#2563eb" strokeWidth={2.5} dot />
                </LineChart>
              </ResponsiveContainer>
              <div className="overflow-x-auto">
                <table className="tabla">
                  <thead>
                    <tr><th>n</th><th>Rutas evaluadas</th><th>Exacto ms</th><th>Exacto KB</th><th>Voraz ms</th><th>Voraz KB</th><th>Costo ex./voraz</th><th>Razón</th></tr>
                  </thead>
                  <tbody>
                    {datos.filas.map((f) => (
                      <tr key={f.n}>
                        <td className="numero">{f.n}</td>
                        <td className="numero">{f.exacto.operaciones.toLocaleString('es-MX')}</td>
                        <td className="numero">{fmt(f.exacto.tiempo_ms, 4)}</td>
                        <td className="numero">{fmt(f.exacto.memoria_kb, 2)}</td>
                        <td className="numero">{fmt(f.voraz.tiempo_ms, 4)}</td>
                        <td className="numero">{fmt(f.voraz.memoria_kb, 2)}</td>
                        <td className="numero">{fmt(f.exacto.costo, 1)} / {fmt(f.voraz.costo, 1)}</td>
                        <td className={`numero ${f.voraz_es_optimo ? 'text-emerald-700' : 'text-rose-700'}`}>{fmt(f.razon_aproximacion, 3)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
            <div>
              <p className="etiqueta">Rutas para n = {ultima.n}</p>
              <svg viewBox="0 0 220 220" className="w-full rounded-lg border border-slate-200 bg-white">
                <RutaSVG ciudades={datos.ciudades} ruta={ultima.voraz.ruta} color="#2563eb" />
                <RutaSVG ciudades={datos.ciudades} ruta={ultima.exacto.ruta} color="#e11d48" />
                {datos.ciudades.map((c) => (
                  <g key={c.id}>
                    <circle cx={c.x * 2 + 10} cy={c.y * 2 + 10} r={5} fill={c.id === 0 ? '#16a34a' : '#0f172a'} />
                    <text x={c.x * 2 + 16} y={c.y * 2 + 7} className="fill-slate-500 text-[8px]">{c.id}</text>
                  </g>
                ))}
              </svg>
              <p className="mt-2 text-xs text-slate-500"><span className="font-semibold text-rose-600">Rojo</span>: óptimo (exacto). <span className="font-semibold text-blue-600">Azul</span>: voraz. Verde: ciudad inicial.</p>
            </div>
          </div>
        )}
      </div>
      {datos && <ExplicacionIA modulo="tsp" traza={datos} titulo="Explicación del experimento TSP" />}
    </div>
  );
}

export default function ModuloComplejidad() {
  return (
    <section className="space-y-6">
      <EncabezadoModulo
        numero={3}
        titulo="Complejidad y P vs NP"
        descripcion="Auditoría estática de bucles anidados con el árbol de sintaxis de Python, y prueba empírica de un problema NP-difícil: el agente viajero (TSP) exacto contra una heurística voraz."
        criterio="2.3"
      />
      <Auditoria />
      <ExperimentoTSP />
    </section>
  );
}
