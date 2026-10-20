from fastapi import APIRouter, HTTPException
from app.schemas.retos import AutomataRequest

router = APIRouter()


@router.post("/evaluar/afd")
def evaluar_afd(req: AutomataRequest):
    alfabeto = sorted(
        list(
            {
                simbolo
                for trans in req.tabla.values()
                for simbolo in trans.keys()
            }
        )
    )
    estados_totales = list(req.tabla.keys())
    resultados = []

    for cadena in req.cadenas:
        estado_actual = req.estado_inicial
        notaciones = []
        valida = True

        for simbolo in cadena:
            if (
                estado_actual in req.tabla
                and simbolo in req.tabla[estado_actual]
            ):
                sig_estado = req.tabla[estado_actual][simbolo]
                notaciones.append(
                    f"δ({estado_actual}, {simbolo}) = {sig_estado}"
                )
                estado_actual = sig_estado
            else:
                valida = False
                break

        aceptada = valida and (estado_actual in req.estados_finales)
        resultados.append(
            {
                "cadena": cadena,
                "aceptada": aceptada,
                "estado_final": estado_actual if valida else "Indefinido",
                "notacion_transicion": notaciones,
            }
        )

    return {
        "estados_totales": estados_totales,
        "alfabeto": alfabeto,
        "estado_inicial": req.estado_inicial,
        "estados_finales": req.estados_finales,
        "resultados": resultados,
    }


@router.post("/evaluar/afn")
def evaluar_afn(req: AutomataRequest):
    alfabeto = sorted(
        list(
            {
                simbolo
                for trans in req.tabla.values()
                for simbolo in trans.keys()
            }
        )
    )
    estados_totales = list(req.tabla.keys())
    resultados = []

    for cadena in req.cadenas:
        estados_actuales = {req.estado_inicial}
        notaciones = []

        for simbolo in cadena:
            proximos_estados = set()
            for st in estados_actuales:
                if st in req.tabla and simbolo in req.tabla[st]:
                    res = req.tabla[st][simbolo]
                    if isinstance(res, list):
                        proximos_estados.update(res)
                    else:
                        proximos_estados.add(res)

            notaciones.append(
                f"δ({sorted(list(estados_actuales))}, {simbolo}) = {sorted(list(proximos_estados))}"
            )
            estados_actuales = proximos_estados

        aceptada = any(st in req.estados_finales for st in estados_actuales)
        resultados.append(
            {
                "cadena": cadena,
                "aceptada": aceptada,
                "estados_finales_alcanzados": sorted(list(estados_actuales)),
                "notacion_transicion": notaciones,
            }
        )

    return {
        "estados_totales": estados_totales,
        "alfabeto": alfabeto,
        "estado_inicial": req.estado_inicial,
        "estados_finales": req.estados_finales,
        "resultados": resultados,
    }
