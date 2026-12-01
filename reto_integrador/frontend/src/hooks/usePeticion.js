import { useCallback, useRef, useState } from 'react';

/**
 * Estado uniforme de una petición: { datos, cargando, error } + ejecutar(...).
 * Ignora respuestas viejas si el usuario lanzó otra petición mientras tanto.
 */
export function usePeticion(funcion) {
  const [datos, setDatos] = useState(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState(null);
  const ultima = useRef(0);

  const ejecutar = useCallback(
    async (...args) => {
      const id = ++ultima.current;
      setCargando(true);
      setError(null);
      try {
        const res = await funcion(...args);
        if (id === ultima.current) setDatos(res);
        return res;
      } catch (e) {
        if (id === ultima.current) setError(e);
        return null;
      } finally {
        if (id === ultima.current) setCargando(false);
      }
    },
    [funcion],
  );

  return { datos, cargando, error, ejecutar, setDatos, limpiarError: () => setError(null) };
}
