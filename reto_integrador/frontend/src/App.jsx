import { useCallback, useEffect, useState } from 'react';
import { Activity, Binary, BrainCircuit, Cpu, Dices, GitBranch, Network, Scissors, Wifi, WifiOff } from 'lucide-react';
import { api } from './services/api';
import ModuloAutomatas from './modules/ModuloAutomatas';
import ModuloGrafos from './modules/ModuloGrafos';
import ModuloComplejidad from './modules/ModuloComplejidad';
import ModuloVarillas from './modules/ModuloVarillas';
import ModuloProbabilistas from './modules/ModuloProbabilistas';
import { Spinner } from './components/ui';

const PESTANAS = [
  { id: 'automatas', titulo: 'Autómatas', icono: Binary, Componente: ModuloAutomatas },
  { id: 'grafos', titulo: 'Grafos', icono: Network, Componente: ModuloGrafos },
  { id: 'complejidad', titulo: 'Complejidad · P vs NP', icono: Cpu, Componente: ModuloComplejidad },
  { id: 'varillas', titulo: 'Corte de varillas', icono: Scissors, Componente: ModuloVarillas },
  { id: 'probabilistas', titulo: 'Probabilistas', icono: Dices, Componente: ModuloProbabilistas },
];

function PanelIA() {
  const [estado, setEstado] = useState(null);
  const [cargando, setCargando] = useState(false);

  const refrescar = useCallback(() => {
    api.estadoIA().then(setEstado).catch(() => setEstado(null));
  }, []);
  useEffect(refrescar, [refrescar]);

  const alternar = async () => {
    setCargando(true);
    try {
      setEstado(await api.conexionIA(!estado.simulando_desconexion));
    } finally {
      setCargando(false);
    }
  };

  if (!estado) return null;
  const desconectado = estado.simulando_desconexion;
  return (
    <div className="flex items-center gap-3 rounded-lg bg-white/10 px-3 py-2 text-xs">
      <BrainCircuit className="h-4 w-4" />
      <div className="leading-tight">
        <p className="font-semibold">
          IA: {estado.llm_configurado ? `${estado.proveedor} · ${estado.modelo}` : 'sin LLM configurado'}
        </p>
        <p className="opacity-80">Modo activo: {estado.modo_activo === 'llm' ? 'LLM' : 'plantillas deterministas'}</p>
      </div>
      <button
        onClick={alternar}
        disabled={cargando}
        className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1.5 font-semibold transition ${desconectado ? 'bg-amber-400 text-amber-950 hover:bg-amber-300' : 'bg-white/20 hover:bg-white/30'}`}
        title="Simula una caída del LLM para demostrar el respaldo automático"
      >
        {desconectado ? <WifiOff className="h-3.5 w-3.5" /> : <Wifi className="h-3.5 w-3.5" />}
        {desconectado ? 'LLM desconectado (simulado)' : 'Simular desconexión'}
      </button>
    </div>
  );
}

function EstadoBackend() {
  const [estado, setEstado] = useState('verificando');
  useEffect(() => {
    api.salud().then(() => setEstado('ok')).catch(() => setEstado('error'));
  }, []);
  if (estado === 'verificando') return <Spinner texto="Conectando con el backend…" className="text-white/80" />;
  return estado === 'ok' ? (
    <span className="inline-flex items-center gap-1.5 text-xs text-emerald-200"><Activity className="h-3.5 w-3.5" /> Backend en línea</span>
  ) : (
    <span className="inline-flex items-center gap-1.5 rounded bg-rose-500/90 px-2 py-1 text-xs text-white">Backend no disponible en :8000</span>
  );
}

export default function App() {
  const [activa, setActiva] = useState(() => window.location.hash.slice(1) || 'automatas');
  useEffect(() => {
    window.location.hash = activa;
  }, [activa]);
  const { Componente } = PESTANAS.find((p) => p.id === activa) || PESTANAS[0];

  return (
    <div className="min-h-screen">
      <header className="bg-gradient-to-r from-marca-700 via-marca-600 to-indigo-600 text-white shadow">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-4">
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-xl bg-white/15 text-xl font-black">A</div>
            <div>
              <h1 className="text-xl font-bold tracking-tight">ALGORA</h1>
              <p className="text-xs text-white/80">Sistema Integrador de Teoría de la Computación y Optimización</p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-4">
            <EstadoBackend />
            <PanelIA />
          </div>
        </div>
        <nav className="mx-auto flex max-w-7xl gap-1 overflow-x-auto px-5">
          {PESTANAS.map(({ id, titulo, icono: Icono }, i) => (
            <button
              key={id}
              onClick={() => setActiva(id)}
              className={`flex shrink-0 items-center gap-2 rounded-t-lg px-4 py-2.5 text-sm font-medium transition ${activa === id ? 'bg-slate-50 text-marca-700' : 'text-white/85 hover:bg-white/10'}`}
            >
              <Icono className="h-4 w-4" />
              <span className="text-xs opacity-60">{i + 1}</span> {titulo}
            </button>
          ))}
        </nav>
      </header>

      <main className="mx-auto max-w-7xl px-5 py-6">
        <Componente key={activa} />
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-5 py-4 text-xs text-slate-500">
          <p>
            <GitBranch className="mr-1 inline h-3.5 w-3.5" />
            Equipo 6 · Daniel Ricardo Gutiérrez Gorospe · Ana Nickole Cisneros Herrera — Lenguajes de Computación, IBERO Puebla
          </p>
          <p>FastAPI + Pydantic · React + Vite · Documentación de la API en <a className="text-marca-600 underline" href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">/docs</a></p>
        </div>
      </footer>
    </div>
  );
}
