import React, { useState } from 'react';
import AutomatasSection from './components/AutomatasSection';
import LogisticsSection from './components/LogisticsSection';
import PerformanceSection from './components/PerformanceSection';

function App() {
  const [activeTab, setActiveTab] = useState('lenguajes');

  return (
    <div className="min-h-screen bg-gray-50 text-gray-800">
      <header className="bg-blue-700 text-white py-6 shadow-md">
        <div className="container mx-auto px-4 text-center">
          <h1 className="text-3xl font-bold">Plataforma Interactiva de Algoritmos y Computación Teórica</h1>
          <p className="text-blue-100 text-sm mt-1">
            Herramienta gráfica de experimentación y explicabilidad para el Reto Integrador
          </p>
        </div>
      </header>

      <div className="container mx-auto px-4 py-6">
        <nav className="flex justify-center space-x-2 border-b border-gray-200 mb-8">
          <button
            className={`py-3 px-6 font-medium text-sm rounded-t-lg transition-colors ${
              activeTab === 'lenguajes'
                ? 'bg-white text-blue-600 border-t-2 border-blue-600 shadow-sm'
                : 'text-gray-500 hover:text-gray-700 bg-gray-100'
            }`}
            onClick={() => setActiveTab('lenguajes')}
          >
            1. Lenguajes y Reglas
          </button>
          <button
            className={`py-3 px-6 font-medium text-sm rounded-t-lg transition-colors ${
              activeTab === 'logistica'
                ? 'bg-white text-blue-600 border-t-2 border-blue-600 shadow-sm'
                : 'text-gray-500 hover:text-gray-700 bg-gray-100'
            }`}
            onClick={() => setActiveTab('logistica')}
          >
            2. Logística y Optimización
          </button>
          <button
            className={`py-3 px-6 font-medium text-sm rounded-t-lg transition-colors ${
              activeTab === 'performance'
                ? 'bg-white text-blue-600 border-t-2 border-blue-600 shadow-sm'
                : 'text-gray-500 hover:text-gray-700 bg-gray-100'
            }`}
            onClick={() => setActiveTab('performance')}
          >
            3. Performance de Algoritmos
          </button>
        </nav>

        <main className="bg-white rounded-xl shadow-md p-6">
          {activeTab === 'lenguajes' && <AutomatasSection />}
          {activeTab === 'logistica' && <LogisticsSection />}
          {activeTab === 'performance' && <PerformanceSection />}
        </main>
      </div>
    </div>
  );
}

export default App;
