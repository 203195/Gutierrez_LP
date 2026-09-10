from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Union, Set

app = FastAPI(
    title="Evaluador de Automatas Finitos (AFD / AFN)",
    description="API para evaluacion de cadenas en Automatas Finitos Deterministas y No Deterministas",
    version="1.0.0"
)

class TransicionAFD(BaseModel):
    tabla: Dict[str, Dict[str, str]]
    estado_inicial: str
    estados_finales: List[str]
    cadenas: List[str]

class TransicionAFN(BaseModel):
    tabla: Dict[str, Dict[str, List[str]]]
    estado_inicial: str
    estados_finales: List[str]
    cadenas: List[str]

def extraer_alfabeto_y_estados_afd(tabla: Dict[str, Dict[str, str]]):
    estados = set(tabla.keys())
    alfabeto = set()
    for estado, transiciones in tabla.items():
        for simbolo, destino in transiciones.items():
            alfabeto.add(simbolo)
            estados.add(destino)
    return sorted(list(estados)), sorted(list(alfabeto))

def extraer_alfabeto_y_estados_afn(tabla: Dict[str, Dict[str, List[str]]]):
    estados = set(tabla.keys())
    alfabeto = set()
    for estado, transiciones in tabla.items():
        for simbolo, destinos in transiciones.items():
            if simbolo not in ["epsilon", "e", "ε"]:
                alfabeto.add(simbolo)
            for d in destinos:
                estados.add(d)
    return sorted(list(estados)), sorted(list(alfabeto))

@app.post("/evaluar/afd")
def evaluar_afd(datos: TransicionAFD):
    estados_totales, alfabeto = extraer_alfabeto_y_estados_afd(datos.tabla)
    resultados = []

    for cadena in datos.cadenas:
        estado_actual = datos.estado_inicial
        secuencia_transiciones = []
        error = False

        for simbolo in cadena:
            if simbolo not in datos.tabla.get(estado_actual, {}):
                error = True
                secuencia_transiciones.append(f"δ({estado_actual}, {simbolo}) = INDEFINIDO")
                break
            
            siguiente_estado = datos.tabla[estado_actual][simbolo]
            secuencia_transiciones.append(f"δ({estado_actual}, {simbolo}) = {siguiente_estado}")
            estado_actual = siguiente_estado

        es_aceptada = (not error) and (estado_actual in datos.estados_finales)

        resultados.append({
            "cadena": cadena,
            "aceptada": es_aceptada,
            "estado_final": estado_actual if not error else "ERROR/INDEFINIDO",
            "notacion_transicion": secuencia_transiciones
        })

    return {
        "estados_totales": estados_totales,
        "alfabeto": alfabeto,
        "estado_inicial": datos.estado_inicial,
        "estados_finales": datos.estados_finales,
        "resultados": resultados
    }


@app.post("/evaluar/afn")
def evaluar_afn(datos: TransicionAFN):
    estados_totales, alfabeto = extraer_alfabeto_y_estados_afn(datos.tabla)
    resultados = []

    for cadena in datos.cadenas:
        # Clausura Epsilon helper
        def clausura_epsilon(estados: Set[str]) -> Set[str]:
            pila = list(estados)
            clausura = set(estados)
            while pila:
                e = pila.pop()
                trans_e = datos.tabla.get(e, {}).get("epsilon", []) + datos.tabla.get(e, {}).get("e", [])
                for sig in trans_e:
                    if sig not in clausura:
                        clausura.add(sig)
                        pila.append(sig)
            return clausura

        estados_actuales = clausura_epsilon({datos.estado_inicial})
        pasos_notacion = []

        for simbolo in cadena:
            proximos_estados = set()
            for e in estados_actuales:
                destinos = datos.tabla.get(e, {}).get(simbolo, [])
                for d in destinos:
                    proximos_estados.add(d)

            nuevos_estados = clausura_epsilon(proximos_estados)
            pasos_notacion.append(
                f"δ({sorted(list(estados_actuales))}, {simbolo}) = {sorted(list(nuevos_estados))}"
            )
            estados_actuales = nuevos_estados

            if not estados_actuales:
                break

        es_aceptada = any(e in datos.estados_finales for e in estados_actuales)

        resultados.append({
            "cadena": cadena,
            "aceptada": es_aceptada,
            "estados_finales_alcanzados": sorted(list(estados_actuales)),
            "notacion_transicion": pasos_notacion
        })

    return {
        "estados_totales": estados_totales,
        "alfabeto": alfabeto,
        "estado_inicial": datos.estado_inicial,
        "estados_finales": datos.estados_finales,
        "resultados": resultados
    }