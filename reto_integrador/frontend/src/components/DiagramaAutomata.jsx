import { useMemo } from 'react';
import dagre from '@dagrejs/dagre';

/**
 * Dibuja un autómata (AFN-ε o AFD) en SVG. dagre calcula el acomodo por capas (izquierda →
 * derecha) y aquí solo pintamos círculos, flechas y etiquetas.
 *
 * props:
 *   estados: [{ id, es_final, titulo? }]
 *   transiciones: [{ origen, simbolo, destino }]
 *   inicial: id
 *   activos: Set de ids resaltados (estado actual de la traza)
 *   aristaActiva: { origen, destino } resaltada
 */
const R = 22;

function agrupar(transiciones) {
  const mapa = new Map();
  for (const t of transiciones) {
    const k = `${t.origen}→${t.destino}`;
    if (!mapa.has(k)) mapa.set(k, { origen: t.origen, destino: t.destino, simbolos: [] });
    mapa.get(k).simbolos.push(t.simbolo);
  }
  return [...mapa.values()].map((e) => ({ ...e, etiqueta: e.simbolos.join(', ') }));
}

function trayectoria(puntos) {
  if (puntos.length < 2) return '';
  let d = `M ${puntos[0].x} ${puntos[0].y}`;
  if (puntos.length === 2) return `${d} L ${puntos[1].x} ${puntos[1].y}`;
  for (let i = 1; i < puntos.length - 1; i++) {
    const p = puntos[i];
    const q = puntos[i + 1];
    const mx = (p.x + q.x) / 2;
    const my = (p.y + q.y) / 2;
    d += ` Q ${p.x} ${p.y} ${i === puntos.length - 2 ? q.x : mx} ${i === puntos.length - 2 ? q.y : my}`;
  }
  return d;
}

function recortar(desde, hacia, r) {
  const dx = hacia.x - desde.x;
  const dy = hacia.y - desde.y;
  const len = Math.hypot(dx, dy) || 1;
  return { x: hacia.x - (dx / len) * r, y: hacia.y - (dy / len) * r };
}

export default function DiagramaAutomata({ estados, transiciones, inicial, activos = new Set(), aristaActiva = null, alto = 320, idMarcador = 'flecha' }) {
  const layout = useMemo(() => {
    const g = new dagre.graphlib.Graph({ multigraph: false });
    g.setGraph({ rankdir: 'LR', nodesep: 26, ranksep: 58, marginx: 30, marginy: 30 });
    g.setDefaultEdgeLabel(() => ({}));
    for (const e of estados) g.setNode(e.id, { width: R * 2, height: R * 2 });
    const aristas = agrupar(transiciones);
    for (const a of aristas) {
      if (a.origen !== a.destino) g.setEdge(a.origen, a.destino, { label: a.etiqueta, width: 9 * a.etiqueta.length + 8, height: 18, labelpos: 'c' });
    }
    dagre.layout(g);
    const nodos = Object.fromEntries(estados.map((e) => [e.id, { ...e, ...g.node(e.id) }]));
    const lineas = aristas.map((a) => {
      if (a.origen === a.destino) return { ...a, lazo: true };
      const info = g.edge(a.origen, a.destino);
      return { ...a, puntos: info.points, lx: info.x, ly: info.y };
    });
    const { width, height } = g.graph();
    return { nodos, lineas, ancho: Math.max(width, 200), altoG: Math.max(height + 20, 120) };
  }, [estados, transiciones]);

  const esActiva = (a) => aristaActiva && a.origen === aristaActiva.origen && a.destino === aristaActiva.destino;

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-1">
      <svg
        viewBox={`0 0 ${layout.ancho} ${layout.altoG}`}
        className="mx-auto block h-auto w-full"
        style={{ maxWidth: layout.ancho * 1.4, maxHeight: alto }}
        preserveAspectRatio="xMidYMid meet"
      >
        <defs>
          <marker id={idMarcador} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b" />
          </marker>
          <marker id={`${idMarcador}-act`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#f59e0b" />
          </marker>
        </defs>

        {layout.lineas.map((a, i) => {
          const activa = esActiva(a);
          const color = activa ? '#f59e0b' : a.etiqueta === 'ε' ? '#a5b4fc' : '#64748b';
          if (a.lazo) {
            const n = layout.nodos[a.origen];
            const x = n.x;
            const y = n.y - R;
            return (
              <g key={i}>
                <path d={`M ${x - 9} ${y + 2} C ${x - 28} ${y - 38}, ${x + 28} ${y - 38}, ${x + 9} ${y + 2}`} fill="none" stroke={color} strokeWidth={activa ? 2.5 : 1.4} markerEnd={`url(#${activa ? `${idMarcador}-act` : idMarcador})`} />
                <text x={x} y={y - 31} textAnchor="middle" className="fill-slate-700 font-mono text-[14px]">{a.etiqueta}</text>
              </g>
            );
          }
          const pts = [...a.puntos];
          pts[pts.length - 1] = recortar(pts[pts.length - 2], pts[pts.length - 1], 2);
          return (
            <g key={i}>
              <path d={trayectoria(pts)} fill="none" stroke={color} strokeWidth={activa ? 2.5 : 1.4} strokeDasharray={a.etiqueta === 'ε' ? '4 3' : undefined} markerEnd={`url(#${activa ? `${idMarcador}-act` : idMarcador})`} />
              <rect x={a.lx - (5 * a.etiqueta.length + 4)} y={a.ly - 10} width={10 * a.etiqueta.length + 8} height={18} rx={4} fill="white" opacity={0.9} />
              <text x={a.lx} y={a.ly + 4} textAnchor="middle" className={`font-mono text-[14px] ${activa ? 'fill-amber-600 font-bold' : 'fill-slate-700'}`}>{a.etiqueta}</text>
            </g>
          );
        })}

        {Object.values(layout.nodos).map((n) => {
          const activo = activos.has(n.id);
          return (
            <g key={n.id}>
              <title>{n.titulo || n.id}</title>
              {n.id === inicial && (
                <path d={`M ${n.x - R - 26} ${n.y} L ${n.x - R - 2} ${n.y}`} stroke="#334155" strokeWidth={1.6} markerEnd={`url(#${idMarcador})`} />
              )}
              <circle cx={n.x} cy={n.y} r={R} fill={activo ? '#fef3c7' : '#ffffff'} stroke={activo ? '#f59e0b' : '#3b5bdb'} strokeWidth={activo ? 3 : 1.6} />
              {n.es_final && <circle cx={n.x} cy={n.y} r={R - 4} fill="none" stroke={activo ? '#f59e0b' : '#3b5bdb'} strokeWidth={1.4} />}
              <text x={n.x} y={n.y + 5} textAnchor="middle" className="fill-slate-800 font-mono text-[14px] font-semibold">{n.id}</text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
