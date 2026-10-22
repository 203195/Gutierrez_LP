import React, { useState } from 'react';
import { analizarArchivoCodigo, evaluarComplejidad } from '../services/api';

function PerformanceSection() {
  const [codigo, setCodigo] = useState("def busqueda(arr):\n    for i in arr:\n        for j in arr:\n            print(i, j)");
  const [resultadoAST, setResultadoAST] = useState('');
  const [metrica, setMetrica] = useState(null);

  const handleAnalizarTexto = async () => {
    try {
      const res = await evaluarComplejidad('peor-caso', { codigo });
      setMetrica(res);
    } catch (err) {
      alert("Error al analizar la complejidad del código");
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
      const resText = await analizarArchivoCodigo(formData);
      setResultadoAST(resText);
    } catch (err) {
      alert("Error al cargar el archivo de código fuente");
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold border-b pb-2">Módulo 3: Análisis de Complejidad y Performance</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium mb-2">Ingresar Código Python para Evaluación Sintáctica</label>
          <textarea
            rows="8"
            value={codigo}
            onChange={(e) => setCodigo(e.target.value)}
            className="w-full font-mono text-sm border p-3 rounded bg-gray-900 text-green-400"
          />
          <button
            onClick={handleAnalizarTexto}
            className="mt-3 bg-indigo-600 text-white px-5 py-2 rounded hover:bg-indigo-700 transition"
          >
            Evaluar Peor Caso (Big-O)
          </button>

          {metrica && (
            <div className="mt-4 p-4 bg-indigo-50 border border-indigo-200 rounded">
              <h4 className="font-semibold text-indigo-900">Resultado del Análisis</h4>
              <p className="text-sm">Notación: <strong>{metrica.notacion}</strong></p>
              <p className="text-sm">Grado Dominante: <strong>{metrica.complejidad_dominante}</strong></p>
            </div>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">Cargar Archivo `.py` para Anotación Línea por Línea</label>
          <input
            type="file"
            accept=".py"
            onChange={handleFileUpload}
            className="w-full border p-2 rounded bg-white"
          />

          {resultadoAST && (
            <div className="mt-4">
              <h4 className="text-sm font-medium mb-1">Código Anotado por AST:</h4>
              <pre className="p-3 bg-gray-900 text-gray-100 font-mono text-xs rounded overflow-x-auto max-h-64">
                {resultadoAST}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default PerformanceSection;
