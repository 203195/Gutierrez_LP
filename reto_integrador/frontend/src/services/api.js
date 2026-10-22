import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const evaluarAutomata = async (tipo, payload) => {
  const response = await api.post(`/lenguajes/evaluar/${tipo}`, payload);
  return response.data;
};

export const ejecutarRutaLogistica = async (algoritmo, payload) => {
  const response = await api.post(`/logistica/rutas/${algoritmo}`, payload);
  return response.data;
};

export const evaluarComplejidad = async (escenario, payload) => {
  const response = await api.post(`/performance/complejidad/${escenario}`, payload);
  return response.data;
};

export const analizarArchivoCodigo = async (formData) => {
  const response = await api.post('/performance/analizar/archivo', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export default api;
