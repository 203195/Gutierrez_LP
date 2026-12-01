import axios from 'axios';

/**
 * Cliente HTTP único. Todas las llamadas pasan por aquí para que los errores lleguen a la
 * interfaz con un mensaje limpio en español (nunca un stack trace).
 */
const cliente = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
});

export class ErrorApi extends Error {
  constructor(mensaje, detalles = []) {
    super(mensaje);
    this.detalles = detalles;
  }
}

function normalizarError(err) {
  if (err.response) {
    const datos = err.response.data || {};
    const detalles = Array.isArray(datos.detalles) ? datos.detalles : [];
    const mensaje = datos.error || `El servidor respondió con el código ${err.response.status}.`;
    return new ErrorApi(mensaje, detalles);
  }
  if (err.code === 'ECONNABORTED') {
    return new ErrorApi('La operación tardó demasiado. Prueba con una entrada más pequeña.');
  }
  return new ErrorApi(
    'No se pudo conectar con el backend. Verifica que FastAPI esté corriendo en http://127.0.0.1:8000.',
  );
}

async function post(ruta, cuerpo) {
  try {
    const { data } = await cliente.post(ruta, cuerpo);
    return data;
  } catch (err) {
    throw normalizarError(err);
  }
}

async function get(ruta) {
  try {
    const { data } = await cliente.get(ruta);
    return data;
  } catch (err) {
    throw normalizarError(err);
  }
}

export const api = {
  salud: () => get('/salud'),
  // Módulo 1
  regex: (cuerpo) => post('/automatas/regex', cuerpo),
  // Módulo 2
  grafoAleatorio: (cuerpo) => post('/grafos/aleatorio', cuerpo),
  compararGrafo: (cuerpo) => post('/grafos/comparar', cuerpo),
  // Módulo 3
  auditar: (cuerpo) => post('/complejidad/auditar', cuerpo),
  tsp: (cuerpo) => post('/complejidad/tsp', cuerpo),
  // Módulo 4
  varilla: (cuerpo) => post('/varillas/resolver', cuerpo),
  benchmarkVarilla: (cuerpo) => post('/varillas/benchmark', cuerpo),
  // Módulo 5
  millerRabin: (cuerpo) => post('/probabilistas/miller-rabin', cuerpo),
  benchmarkProbabilista: (cuerpo) => post('/probabilistas/benchmark', cuerpo),
  // IA
  estadoIA: () => get('/ia/estado'),
  conexionIA: (simular_desconexion) => post('/ia/conexion', { simular_desconexion }),
  explicar: (cuerpo) => post('/ia/explicar', cuerpo),
};
