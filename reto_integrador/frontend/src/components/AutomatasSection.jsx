import React, { useState } from 'react';
import { evaluarAutomata } from '../services/api';

function AutomatasSection() {
  const [tipo, setTipo] = useState('afd');
  const [cadenasInput, setCadenasInput] = useState('abc, acb, ab');
  const [resultado, setResultado] = useState(null);
  const [loading, setLoading] = useState(false);

  const payloadEjemplo = {
    tabla: {
      q0: { a: ["q0", "q1"], b: ["q0"], c: ["q0"] },
      q1: { b: ["q2"], c: ["q3"] },
      q2: { c: ["q4"] },
      q3: { b: ["q5"] },
      q4: {},
      q5: {}
    },
    estado_inicial: "q0",
    estados_finales: ["q4", "q5"]
  };

  const handleEvaluacion = async () => {
    setLoading(true);
    try {
      const cadenas = cadenasInput.split(',').map((c) => c.trim());
      const res = await evaluarAutomata(tipo, { ...payloadEjemplo, cadenas });
      setResultado(res);
    } catch (err) {
      alert("Error al comunicarse con la API de Autómatas");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold border-b pb-2">Módulo 1: Evaluación de Autómatas Finitos</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">Tipo de Autómata</label>
          <select
            value={tipo}
            onChange={(e) => setTipo(e.target.value)}
            className="w-full border p-2 rounded"
          >
            <option value="afd">Autómata Finito Determinista (AFD)</option>
            <option value="afn">Autómata Finito No Determinista (AFN)</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">Cadenas a evaluar (separadas por coma)</label>
          <input
            type="text"
            value={cadenasInput}
            onChange={(e) => setCadenasInput(e.target.value)}
            className="w-full border p-2 rounded"
          />
        </div>
      </div>

      <button
        onClick={handleEvaluacion}
        disabled={loading}
        className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 transition"
      >
        {loading ? 'Procesando...' : 'Evaluar Cadenas'}
      </button>

      {resultado && (
        <div className="mt-6 border-t pt-4">
          <h3 className="text-lg font-medium mb-3">Resultados de la Evaluación</h3>
          <div className="space-y-2">
            {resultado.resultados.map((res, i) => (
              <div key={i} className="p-3 bg-gray-50 border rounded flex justify-between items-center">
                <div>
                  <span className="font-bold">Cadena: "{res.cadena}"</span>
                  <p className="text-xs text-gray-500">Transiciones: {res.notacion_transicion?.join(' ➔ ')}</p>
                </div>
                <span className={`px-3 py-1 text-xs font-semibold rounded ${res.aceptada ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                  {res.aceptada ? 'Aceptada' : 'Rechazada'}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default AutomatasSection;
