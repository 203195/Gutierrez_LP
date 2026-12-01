import { useEffect, useMemo, useState } from 'react';
import { ChevronLeft, ChevronRight, Pause, Play, Wand2 } from 'lucide-react';
import { api } from '../services/api';
import { usePeticion } from '../hooks/usePeticion';
import DiagramaAutomata from '../components/DiagramaAutomata';
import ExplicacionIA from '../components/ExplicacionIA';
import { BotonCarga, EncabezadoModulo, Insignia, MensajeError, Metrica, Vacio, fmt } from '../components/ui';

const EJEMPLOS = [
  { regex: '(a|b)*abb', cadenas: 'abb, aabb, babb, ab, ε, abba' },
  { regex: '0(0|1)*1', cadenas: '01, 0101, 0110, 1, 0' },
  { regex: '(ab|c)*', cadenas: 'ε, ab, cabc, abab, ba' },
  { regex: 'a+b?c*', cadenas: 'a, ab, abcc, aacc, b, abb' },
];

export default function ModuloAutomatas() {
  const [regex, setRegex] = useState(EJEMPLOS[0].regex);
  const [cadenasTxt, setCadenasTxt] = useState(EJEMPLOS[0].cadenas);
  const { datos, cargando, error, ejecutar, limpiarError } = usePeticion(api.regex);
  const [seleccion, setSeleccion] = useState(0);
  const [paso, setPaso] = useState(0);
  const [reproduciendo, setReproduciendo] = useState(false);

  const convertir = () => {
    const cadenas = cadenasTxt
      .split(',')
      .map((c) => c.trim())
      .filter((c) => c.length > 0);
    ejecutar({ regex: regex.trim(), cadenas }).then((r) => {
      if (r) {
        setSeleccion(0);
        setPaso(0);
      }
    });
  };

  useEffect(() => {
    convertir();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const cadena = datos?.cadenas?.[seleccion];
  const totalPasos = cadena ? cadena.traza.length : 0;

  useEffect(() => {
    if (!reproduciendo) return undefined;
    if (paso >= totalPasos) {
      setReproduciendo(false);
      return undefined;
    }
    const t = setTimeout(() => setPaso((p) => p + 1), 700);
    return () => clearTimeout(t);
  }, [reproduciendo, paso, totalPasos]);

  // Estado resaltado en cada diagrama según el paso de la traza
  const resaltado = useMemo(() => {
    if (!datos || !cadena) return { afd: new Set(), afn: new Set(), arista: null };
    if (paso === 0) {
      const inicial = datos.afd.estados.find((e) => e.id === datos.afd.inicial);
      return { afd: new Set([datos.afd.inicial]), afn: new Set(inicial?.conjunto_afn || []), arista: null };
    }
    const p = cadena.traza[paso - 1];
    return {
      afd: new Set(p.hacia ? [p.hacia] : []),
      afn: new Set(p.conjunto_afn),
      arista: p.hacia ? { origen: p.desde, destino: p.hacia } : null,
    };
  }, [datos, cadena, paso]);

  const estadosAFN = useMemo(
    () => datos?.afn.estados.map((id) => ({ id, es_final: datos.afn.finales.includes(id) })) || [],
    [datos],
  );
  const estadosAFD = useMemo(
    () => datos?.afd.estados.map((e) => ({ id: e.id, es_final: e.es_final, titulo: `${e.id} = {${e.conjunto_afn.join(', ')}}` })) || [],
    [datos],
  );

  return (
    <section>
      <EncabezadoModulo
        numero={1}
        titulo="Autómatas: Regex → AFN-ε → AFD"
        descripcion="Escribe una expresión regular. El backend la convierte en un AFN-ε con la construcción de Thompson, luego en un AFD con la construcción de subconjuntos, y prueba cada cadena mostrando la traza de estados paso a paso."
        criterio="2.1"
      />

      <div className="grid gap-5 lg:grid-cols-[360px,1fr]">
        <div className="tarjeta space-y-4">
          <div>
            <label className="etiqueta" htmlFor="regex">Expresión regular</label>
            <input id="regex" className="campo font-mono" value={regex} maxLength={60} onChange={(e) => setRegex(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && convertir()} />
            <p className="mt-1 text-xs text-slate-500">Operadores: <code>|</code> <code>*</code> <code>+</code> <code>?</code> <code>( )</code> · <code>ε</code> = vacío · <code>\</code> escapa</p>
          </div>
          <div>
            <label className="etiqueta" htmlFor="cadenas">Cadenas a probar (separadas por coma)</label>
            <textarea id="cadenas" rows={3} className="campo font-mono" value={cadenasTxt} onChange={(e) => setCadenasTxt(e.target.value)} />
          </div>
          <div className="flex flex-wrap gap-2">
            <BotonCarga cargando={cargando} onClick={convertir} textoCarga="Construyendo…">
              <Wand2 className="h-4 w-4" /> Convertir y probar
            </BotonCarga>
          </div>
          <div>
            <p className="etiqueta">Ejemplos</p>
            <div className="flex flex-wrap gap-1.5">
              {EJEMPLOS.map((e) => (
                <button key={e.regex} className="chip bg-slate-100 font-mono text-slate-700 hover:bg-marca-100" onClick={() => { setRegex(e.regex); setCadenasTxt(e.cadenas); }}>
                  {e.regex}
                </button>
              ))}
              <button className="chip bg-rose-50 font-mono text-rose-700 hover:bg-rose-100" onClick={() => setRegex('(a|b')} title="Probar el manejo de errores">
                (a|b ← inválida
              </button>
            </div>
          </div>
          <MensajeError error={error} onCerrar={limpiarError} />
          {datos && (
            <div className="grid grid-cols-2 gap-2">
              <Metrica etiqueta="Estados AFN-ε" valor={datos.afn.estados.length} />
              <Metrica etiqueta="Estados AFD" valor={datos.afd.estados.length} tono="azul" />
              <Metrica etiqueta="Construcción" valor={fmt(datos.metricas.tiempo_ms, 4)} unidad="ms" tono="verde" />
              <Metrica etiqueta="Memoria pico" valor={fmt(datos.metricas.memoria_kb, 2)} unidad="KB" tono="ambar" />
              <div className="col-span-2 rounded-lg bg-slate-50 px-3 py-2 text-xs">
                <span className="font-semibold text-slate-500">Postfijo: </span>
                <span className="font-mono">{datos.postfijo}</span>
              </div>
            </div>
          )}
        </div>

        <div className="space-y-5">
          {!datos ? (
            <Vacio>{cargando ? 'Construyendo autómatas…' : 'Convierte una expresión para ver los autómatas.'}</Vacio>
          ) : (
            <>
              <div className="tarjeta">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <h3 className="titulo-seccion">Prueba de cadenas con traza</h3>
                  <div className="flex items-center gap-1">
                    <button className="boton-sec px-2" onClick={() => { setReproduciendo(false); setPaso((p) => Math.max(0, p - 1)); }} aria-label="Paso anterior"><ChevronLeft className="h-4 w-4" /></button>
                    <button className="boton-sec" onClick={() => { if (paso >= totalPasos) setPaso(0); setReproduciendo((r) => !r); }}>
                      {reproduciendo ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />} {reproduciendo ? 'Pausa' : 'Animar'}
                    </button>
                    <button className="boton-sec px-2" onClick={() => { setReproduciendo(false); setPaso((p) => Math.min(totalPasos, p + 1)); }} aria-label="Paso siguiente"><ChevronRight className="h-4 w-4" /></button>
                    <span className="ml-2 text-xs text-slate-500 numero">paso {paso}/{totalPasos}</span>
                  </div>
                </div>
                <div className="flex flex-wrap gap-2">
                  {datos.cadenas.map((c, i) => (
                    <button
                      key={i}
                      onClick={() => { setSeleccion(i); setPaso(0); setReproduciendo(false); }}
                      className={`flex items-center gap-2 rounded-lg border px-3 py-1.5 text-sm transition ${i === seleccion ? 'border-marca-500 bg-marca-50' : 'border-slate-200 hover:bg-slate-50'}`}
                    >
                      <span className="font-mono">{c.cadena === '' ? 'ε' : c.cadena}</span>
                      <Insignia ok={c.aceptada} si="✓" no="✗" />
                    </button>
                  ))}
                </div>
                {cadena && (
                  <div className="mt-3 rounded-lg bg-slate-50 p-3">
                    <div className="mb-2 flex flex-wrap items-center gap-1 font-mono text-sm">
                      {(cadena.cadena === 'ε' ? '' : cadena.cadena).split('').map((ch, i) => (
                        <span key={i} className={`rounded px-1.5 py-0.5 ${i < paso ? 'bg-marca-100 text-marca-700' : 'bg-white text-slate-400'} ${i === paso - 1 ? 'ring-2 ring-amber-400' : ''}`}>{ch}</span>
                      ))}
                      {(cadena.cadena === '' || cadena.cadena === 'ε') && <span className="text-slate-500">(cadena vacía)</span>}
                    </div>
                    <ol className="space-y-0.5 font-mono text-xs">
                      <li className={paso === 0 ? 'font-bold text-amber-700' : 'text-slate-600'}>inicio en {datos.afd.inicial}</li>
                      {cadena.traza.map((p, i) => (
                        <li key={i} className={paso === i + 1 ? 'font-bold text-amber-700' : 'text-slate-600'}>
                          δ({p.desde}, {p.simbolo}) = {p.hacia ?? '∅ (error)'} {p.hacia && <span className="text-slate-400">≡ {'{'}{p.conjunto_afn.join(', ')}{'}'}</span>}
                        </li>
                      ))}
                    </ol>
                    <p className={`mt-2 text-sm font-semibold ${cadena.aceptada ? 'text-emerald-700' : 'text-rose-700'}`}>{cadena.motivo}</p>
                  </div>
                )}
              </div>

              <div className="tarjeta">
                <h3 className="titulo-seccion mb-2">AFN-ε (construcción de Thompson)</h3>
                <DiagramaAutomata idMarcador="flecha-afn" estados={estadosAFN} transiciones={datos.afn.transiciones} inicial={datos.afn.inicial} activos={resaltado.afn} alto={300} />
                <p className="mt-2 text-xs text-slate-500">Las flechas punteadas son transiciones ε. En amarillo: los estados del AFN activos en este paso (la ε-cerradura que representa el estado actual del AFD).</p>
              </div>
              <div className="tarjeta">
                <h3 className="titulo-seccion mb-2">AFD (construcción de subconjuntos)</h3>
                <div className="grid items-start gap-4 xl:grid-cols-[1fr,minmax(0,420px)]">
                  <DiagramaAutomata idMarcador="flecha-afd" estados={estadosAFD} transiciones={datos.afd.transiciones} inicial={datos.afd.inicial} activos={resaltado.afd} aristaActiva={resaltado.arista} alto={320} />
                  <div className="overflow-x-auto">
                    <table className="tabla">
                      <thead>
                        <tr>
                          <th>Estado</th>
                          <th>Conjunto AFN</th>
                          {datos.alfabeto.map((s) => <th key={s} className="font-mono">{s}</th>)}
                        </tr>
                      </thead>
                      <tbody>
                        {datos.afd.estados.map((e) => (
                          <tr key={e.id} className={resaltado.afd.has(e.id) ? 'bg-amber-50' : ''}>
                            <td className="font-mono font-semibold">{e.id === datos.afd.inicial ? '→' : ''}{e.es_final ? '*' : ''}{e.id}</td>
                            <td className="font-mono text-xs text-slate-500">{'{'}{e.conjunto_afn.join(', ')}{'}'}</td>
                            {datos.alfabeto.map((s) => (
                              <td key={s} className="font-mono">{datos.afd.transiciones.find((t) => t.origen === e.id && t.simbolo === s)?.destino ?? '∅'}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                    <p className="mt-2 text-xs text-slate-500">→ inicial · * final · ∅ = sin transición (estado de error implícito)</p>
                  </div>
                </div>
              </div>

              <ExplicacionIA modulo="automatas" traza={datos} />
            </>
          )}
        </div>
      </div>
    </section>
  );
}
