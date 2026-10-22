import React, { useState } from 'react';

function LogisticsSection() {
  const [origen, setOrigen] = useState('N0');
  const [destino, setDestino] = useState('N4');

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold border-b pb-2">Módulo 2: Logística y Optimización en Grafos</h2>
      <p className="text-sm text-gray-600">
        Simulador interactivo de algoritmos de navegación (BFS, DFS, Dijkstra, Hill-Climbing, TSP).
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium mb-1">Nodo Origen</label>
          <input
            type="text"
            value={origen}
            onChange={(e) => setOrigen(e.target.value)}
            className="w-full border p-2 rounded"
          />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Nodo Destino</label>
          <input
            type="text"
            value={destino}
            onChange={(e) => setDestino(e.target.value)}
            className="w-full border p-2 rounded"
          />
        </div>
      </div>

      <div className="p-6 border rounded-lg bg-gray-50 text-center">
        <p className="text-gray-500">
          Módulo de visualización gráfica en lienzo preparado para representar aristas y nodos.
        </p>
      </div>
    </div>
  );
}

export default LogisticsSection;
