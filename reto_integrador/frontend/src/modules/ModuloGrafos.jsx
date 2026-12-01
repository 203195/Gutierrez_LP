import { useEffect, useMemo, useState } from 'react';
import { Pause, Play, Shuffle, Zap } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../services/api';
import { usePeticion } from '../hooks/usePeticion';
import ExplicacionIA from '../components/ExplicacionIA';
import { BotonCarga, EncabezadoModulo, MensajeError, Vacio, fmt } from '../components/ui';

const COLORES = { a_estrella: '#7c3aed', dijkstra: '#2563eb', bfs: '#059669', dfs: '#ea580c' };
const NOMBRES = { a_estrella: 'A*', dijkstra: 'Dijkstra', bfs: 'BFS', dfs: 'DFS' };

function LienzoGrafo({ grafo, resultado, visitados, onClickNodo }) {
  const W = 560;
  const H = 420;
  const escala = (v, eje) => 20 + (v / 100) * ((eje === 'x' ? W : H) - 40);
  const pos = Object.fromEntries(grafo.nodos.map((n) => [n.id, { x: escala(n.x, 'x'), y: escala(n.y, 'y') }]));
  const enCamino = new Set();
  if (resultado?.camino) resultado.camino.forEach((v, i, arr) => i > 0 && enCamino.add([arr[i - 1], v].sort().join('|')));
  const color = resultado ? COLORES[resultado.algoritmo] : '#2563eb';

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="h-auto w-full rounded-lg border border-slate-200 bg-white">
      {grafo.aristas.map((a, i) => {
        const p = pos[a.origen];
        const q = pos[a.destino];
        const activa = enCamino.has([a.origen, a.destino].sort().join('|'));
        return (
          <g key={i}>
            <line x1={p.x} y1={p.y} x2={q.x} y2={q.y} stroke={activa ? color : '#cbd5e1'} strokeWidth={activa ? 4 : 1.5} strokeLinecap="round" />
            <text x={(p.x + q.x) / 2} y={(p.y + q.y) / 2 - 3} textAnchor="middle" className="fill-slate-400 font-mono text-[10px]">{a.peso}</text>
          </g>
        );
      })}
      {grafo.nodos.map((n) => {
        const p = pos[n.id];
        const orden = visitados.indexOf(n.id);
        const esExtremo = n.id === grafo.origen || n.id === grafo.destino;
        const fill = esExtremo ? (n.id === grafo.origen ? '#dcfce7' : '#fee2e2') : orden >= 0 ? '#fef3c7' : '#ffffff';
        return (
          <g key={n.id} onClick={(e) => onClickNodo(n.id, e.shiftKey)} className="cursor-pointer">
            <circle cx={p.x} cy={p.y} r={14} fill={fill} stroke={orden >= 0 ? color : '#475569'} strokeWidth={orden >= 0 ? 2.5 : 1.5} />
            <text x={p.x} y={p.y + 4} textAnchor="middle" className="pointer-events-none fill-slate-800 text-[11px] font-bold">{n.id}</text>
            {orden >= 0 && (
              <text x={p.x + 15} y={p.y - 11} className="pointer-events-none fill-amber-700 font-mono text-[9px] font-bold">{orden + 1}</text>
            )}
          </g>
        );
      })}
    </svg>
  );
}

function GraficaMetrica({ titulo, datos, clave, unidad }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-3">
      <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">{titulo}</p>
      <ResponsiveContainer width="100%" height={150}>
        <BarChart data={datos} margin={{ top: 5, right: 5, left: -10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="nombre" tick={{ fontSize: 10 }} interval={0} />
          <YAxis tick={{ fontSize: 10 }} />
          <Tooltip formatter={(v) => [`${fmt(v, 4)} ${unidad}`, titulo]} />
          <Bar dataKey={clave} radius={[4, 4, 0, 0]} isAnimationActive>
            {datos.map((d) => <Cell key={d.algoritmo} fill={COLORES[d.algoritmo]} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default function ModuloGrafos() {
  const [n, setN] = useState(12);
  const [semilla, setSemilla] = useState(7);
  const [grafo, setGrafo] = useState(null);
  const gen = usePeticion(api.grafoAleatorio);
  const cmp = usePeticion(api.compararGrafo);
  const [seleccion, setSeleccion] = useState('a_estrella');
  const [pasos, setPasos] = useState(Infinity);
  const [animando, setAnimando] = useState(false);

  const generar = async (nn = n, ss = semilla) => {
    const g = await gen.ejecutar({ n: nn, semilla: ss });
    if (g) {
      setGrafo(g);
      comparar(g);
    }
  };

  const comparar = (g = grafo) => {
    if (!g) return;
    setPasos(Infinity);
    cmp.ejecutar(g);
  };

  useEffect(() => {
    generar();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const resultado = cmp.datos?.resultados.find((r) => r.algoritmo === seleccion);
  const visitados = resultado ? resultado.orden_visita.slice(0, pasos) : [];

  useEffect(() => {
    if (!animando || !resultado) return undefined;
    if (pasos >= resultado.orden_visita.length) {
      setAnimando(false);
      setPasos(Infinity);
      return undefined;
    }
    const t = setTimeout(() => setPasos((p) => p + 1), 350);
    return () => clearTimeout(t);
  }, [animando, pasos, resultado]);

  const cambiarExtremo = (id, esDestino) => {
    if (!grafo) return;
    const nuevo = esDestino ? { ...grafo, destino: id } : { ...grafo, origen: id };
    if (nuevo.origen === nuevo.destino) return;
    setGrafo(nuevo);
    comparar(nuevo);
  };

  const datosGrafica = useMemo(
    () => cmp.datos?.resultados.map((r) => ({ ...r, nombre: NOMBRES[r.algoritmo], costo: r.costo ?? 0 })) || [],
    [cmp.datos],
  );

  return (
    <section>
      <EncabezadoModulo
        numero={2}
        titulo="Grafos: A* vs Dijkstra vs BFS vs DFS"
        descripcion="Los cuatro algoritmos buscan la ruta del origen (verde) al destino (rojo) sobre el mismo grafo. Se comparan en vivo el costo del camino, los nodos expandidos, el tiempo (ms) y la memoria (KB)."
        criterio="2.2"
      />

      <div className="grid gap-5 xl:grid-cols-[1fr,420px]">
        <div className="tarjeta space-y-3">
          <div className="flex flex-wrap items-end gap-3">
            <div className="w-24">
              <label className="etiqueta">Nodos</label>
              <input type="number" min={4} max={26} className="campo" value={n} onChange={(e) => setN(Number(e.target.value))} />
            </div>
            <div className="w-28">
              <label className="etiqueta">Semilla</label>
              <input type="number" min={0} className="campo" value={semilla} onChange={(e) => setSemilla(Number(e.target.value))} />
            </div>
            <BotonCarga cargando={gen.cargando} className="boton-sec" onClick={() => generar()}>
              <Shuffle className="h-4 w-4" /> Generar grafo
            </BotonCarga>
            {grafo && (
              <>
                <div>
                  <label className="etiqueta">Origen</label>
                  <select className="campo" value={grafo.origen} onChange={(e) => cambiarExtremo(e.target.value, false)}>
                    {grafo.nodos.map((x) => <option key={x.id}>{x.id}</option>)}
                  </select>
                </div>
                <div>
                  <label className="etiqueta">Destino</label>
                  <select className="campo" value={grafo.destino} onChange={(e) => cambiarExtremo(e.target.value, true)}>
                    {grafo.nodos.map((x) => <option key={x.id}>{x.id}</option>)}
                  </select>
                </div>
                <BotonCarga cargando={cmp.cargando} onClick={() => comparar()}>
                  <Zap className="h-4 w-4" /> Comparar
                </BotonCarga>
              </>
            )}
          </div>
          <MensajeError error={gen.error || cmp.error} onCerrar={() => { gen.limpiarError(); cmp.limpiarError(); }} />
          {grafo ? (
            <>
              <div className="flex flex-wrap items-center gap-2">
                {Object.entries(NOMBRES).map(([k, v]) => (
                  <button
                    key={k}
                    onClick={() => { setSeleccion(k); setPasos(Infinity); setAnimando(false); }}
                    className={`chip border px-3 py-1 text-sm ${seleccion === k ? 'text-white' : 'bg-white text-slate-700'}`}
                    style={{ borderColor: COLORES[k], background: seleccion === k ? COLORES[k] : undefined }}
                  >
                    {v}
                  </button>
                ))}
                <button className="boton-sec ml-auto" disabled={!resultado} onClick={() => { if (!animando) setPasos(0); setAnimando((a) => !a); }}>
                  {animando ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />} Animar exploración
                </button>
              </div>
              <LienzoGrafo grafo={grafo} resultado={pasos === Infinity ? resultado : null} visitados={visitados} onClickNodo={cambiarExtremo} />
              <p className="text-xs text-slate-500">Clic en un nodo = nuevo origen · Shift + clic = nuevo destino · Los números junto a los nodos indican el orden de expansión.</p>
            </>
          ) : (
            <Vacio>{gen.cargando ? 'Generando grafo…' : 'Genera un grafo para comenzar.'}</Vacio>
          )}
        </div>

        <div className="space-y-4">
          {cmp.datos && (
            <>
              <div className="tarjeta overflow-x-auto p-0">
                <table className="tabla">
                  <thead>
                    <tr><th>Algoritmo</th><th>Costo</th><th>Expandidos</th><th>ms</th><th>KB</th></tr>
                  </thead>
                  <tbody>
                    {cmp.datos.resultados.map((r) => (
                      <tr key={r.algoritmo} className={r.algoritmo === seleccion ? 'bg-marca-50' : ''}>
                        <td className="font-semibold" style={{ color: COLORES[r.algoritmo] }}>
                          {r.nombre} {r.es_optimo ? <span title="Óptimo" className="text-emerald-600">✓</span> : <span title="No óptimo" className="text-rose-500">✗</span>}
                        </td>
                        <td className="numero">{fmt(r.costo, 1)}</td>
                        <td className="numero">{r.nodos_expandidos}</td>
                        <td className="numero">{fmt(r.tiempo_ms, 4)}</td>
                        <td className="numero">{fmt(r.memoria_kb, 2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="px-3 py-2 text-xs text-slate-500">
                  ✓ = costo óptimo ({fmt(cmp.datos.costo_optimo, 1)}). Heurística de A* (distancia euclidiana):{' '}
                  {cmp.datos.heuristica_admisible ? <span className="font-semibold text-emerald-700">admisible</span> : <span className="font-semibold text-rose-700">no admisible</span>}.
                  Tiempo = mediana de {cmp.datos.resultados[0]?.repeticiones} corridas.
                </p>
              </div>
              {resultado && (
                <div className="tarjeta text-sm">
                  <p className="font-semibold" style={{ color: COLORES[resultado.algoritmo] }}>{resultado.nombre} · {resultado.complejidad}</p>
                  <p className="mt-1 font-mono text-xs">{resultado.camino.join(' → ') || 'sin camino'}</p>
                  <p className="mt-1 text-xs text-slate-500">Orden de expansión: {resultado.orden_visita.join(', ')}</p>
                </div>
              )}
              <div className="grid grid-cols-2 gap-3">
                <GraficaMetrica titulo="Tiempo" datos={datosGrafica} clave="tiempo_ms" unidad="ms" />
                <GraficaMetrica titulo="Memoria" datos={datosGrafica} clave="memoria_kb" unidad="KB" />
                <GraficaMetrica titulo="Costo del camino" datos={datosGrafica} clave="costo" unidad="" />
                <GraficaMetrica titulo="Nodos expandidos" datos={datosGrafica} clave="nodos_expandidos" unidad="" />
              </div>
            </>
          )}
          {cmp.cargando && !cmp.datos && <Vacio>Comparando algoritmos…</Vacio>}
        </div>
      </div>

      {cmp.datos && (
        <div className="mt-5">
          <ExplicacionIA modulo="grafos" traza={cmp.datos} />
        </div>
      )}
    </section>
  );
}
