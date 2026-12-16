"""Funciones de cálculo para el prototipo de optimización telecom."""

from __future__ import annotations

from itertools import permutations
from math import ceil, exp, log, sqrt


def equilibrios_puros(pagos_a: list[list[float]], pagos_b: list[list[float]]) -> list[tuple[int, int]]:
    """Devuelve los equilibrios de Nash puros de una bimatriz."""
    filas, columnas = len(pagos_a), len(pagos_a[0])
    resultados: list[tuple[int, int]] = []
    for i in range(filas):
        for j in range(columnas):
            mejor_a = max(pagos_a[k][j] for k in range(filas))
            mejor_b = max(pagos_b[i][k] for k in range(columnas))
            if pagos_a[i][j] >= mejor_a and pagos_b[i][j] >= mejor_b:
                resultados.append((i, j))
    return resultados


def estrategias_dominantes(pagos_a: list[list[float]], pagos_b: list[list[float]]) -> tuple[list[int], list[int]]:
    """Busca estrategias débilmente dominantes para ambos jugadores."""
    filas, columnas = len(pagos_a), len(pagos_a[0])
    dominantes_a: list[int] = []
    dominantes_b: list[int] = []
    for i in range(filas):
        if all(
            pagos_a[i][j] >= pagos_a[k][j] for k in range(filas) for j in range(columnas)
        ) and any(pagos_a[i][j] > pagos_a[k][j] for k in range(filas) for j in range(columnas)):
            dominantes_a.append(i)
    for j in range(columnas):
        if all(
            pagos_b[i][j] >= pagos_b[i][k] for k in range(columnas) for i in range(filas)
        ) and any(pagos_b[i][j] > pagos_b[i][k] for k in range(columnas) for i in range(filas)):
            dominantes_b.append(j)
    return dominantes_a, dominantes_b


def politica_inventario(
    demanda_semanal: float,
    desviacion_semanal: float,
    costo_pedido: float,
    costo_mantenimiento_anual: float,
    plazo_semanas: float,
    revision_semanas: float,
    z: float,
    semanas_anio: int = 52,
) -> dict[str, float]:
    """Calcula EOQ, punto s de revisión continua y objetivo S de revisión periódica."""
    if min(demanda_semanal, costo_pedido, costo_mantenimiento_anual, plazo_semanas, revision_semanas) <= 0:
        raise ValueError("La demanda, los costos y los periodos deben ser mayores que cero.")
    if desviacion_semanal < 0 or z < 0:
        raise ValueError("La desviación y el valor z no pueden ser negativos.")
    demanda_anual = demanda_semanal * semanas_anio
    eoq = sqrt((2 * demanda_anual * costo_pedido) / costo_mantenimiento_anual)
    s = ceil(demanda_semanal * plazo_semanas + z * desviacion_semanal * sqrt(plazo_semanas))
    horizonte = plazo_semanas + revision_semanas
    seguridad = z * desviacion_semanal * sqrt(horizonte)
    objetivo = demanda_semanal * horizonte + seguridad
    ordenamiento = demanda_anual / eoq * costo_pedido
    mantenimiento = eoq / 2 * costo_mantenimiento_anual
    return {
        "demanda_anual": demanda_anual,
        "eoq": eoq,
        "semanas_entre_pedidos": eoq / demanda_semanal,
        "punto_reorden": s,
        "stock_seguridad": z * desviacion_semanal * sqrt(plazo_semanas),
        "nivel_objetivo": objetivo,
        "seguridad_periodica": seguridad,
        "costo_anual_eoq": ordenamiento + mantenimiento,
    }


def simular_inventario(
    metricas: dict[str, float],
    demanda_semanal: float,
    desviacion_semanal: float,
    plazo_semanas: float,
    revision_semanas: int,
    semanas: int = 26,
    semilla: int = 7,
) -> dict[str, list[float]]:
    """Simulación reproducible de una política (s,S) con demanda normal truncada."""
    import random

    rng = random.Random(semilla)
    stock = metricas["nivel_objetivo"]
    pendientes: list[tuple[float, float]] = []
    faltante = 0.0
    inventario: list[float] = []
    pedidos: list[float] = []
    for semana in range(semanas):
        entregados = sum(cantidad for llegada, cantidad in pendientes if llegada <= semana)
        pendientes = [(llegada, cantidad) for llegada, cantidad in pendientes if llegada > semana]
        if entregados:
            para_faltante = min(entregados, faltante)
            faltante -= para_faltante
            stock += entregados - para_faltante
        d = max(0.0, rng.gauss(demanda_semanal, desviacion_semanal))
        servido = min(stock, d)
        stock -= servido
        faltante += d - servido
        inventario.append(stock)
        pedido = 0.0
        if semana % max(1, revision_semanas) == 0:
            en_pedido = sum(cantidad for _, cantidad in pendientes)
            posicion = stock + en_pedido - faltante
            if posicion <= metricas["punto_reorden"]:
                pedido = max(0.0, metricas["nivel_objetivo"] - posicion)
                if pedido:
                    pendientes.append((semana + plazo_semanas, pedido))
        pedidos.append(pedido)
    return {"inventario": inventario, "pedidos": pedidos}


def metricas_erlang_a(llegadas: float, servicio_por_agente: float, paciencia: float, agentes: int) -> dict[str, float]:
    """Métricas estacionarias del modelo M/M/c+M (Erlang A) como proceso nacimiento-muerte."""
    if llegadas <= 0 or servicio_por_agente <= 0 or paciencia <= 0 or agentes <= 0:
        raise ValueError("Llegadas, servicio, paciencia y agentes deben ser mayores que cero.")
    max_n = min(20000, max(agentes + 100, int(llegadas / paciencia) + agentes + 100))
    log_pesos = [0.0]
    for n in range(1, max_n + 1):
        tasa_salida = min(n, agentes) * servicio_por_agente + max(0, n - agentes) * paciencia
        siguiente = log_pesos[-1] + log(llegadas) - log(tasa_salida)
        log_pesos.append(siguiente)
        if n > agentes + llegadas / paciencia + 50 and siguiente < max(log_pesos) - 40:
            break
    techo = max(log_pesos)
    pesos = [exp(p - techo) for p in log_pesos]
    normalizador = sum(pesos)
    probs = [p / normalizador for p in pesos]
    cola_media = sum(max(0, n - agentes) * p for n, p in enumerate(probs))
    tasa_abandono = sum(max(0, n - agentes) * paciencia * p for n, p in enumerate(probs))
    tasa_efectiva = llegadas - tasa_abandono
    return {
        "cola_media": cola_media,
        "abandono": min(1.0, tasa_abandono / llegadas),
        "tasa_efectiva": tasa_efectiva,
        "espera_media_min": cola_media / tasa_efectiva * 60,
        "utilizacion": tasa_efectiva / (agentes * servicio_por_agente),
    }


def asignacion_minima(matriz: list[list[float]]) -> tuple[list[tuple[int, int]], float]:
    """Resuelve por enumeración la asignación cuadrada de cuadrillas a zonas."""
    n = len(matriz)
    if n == 0 or any(len(fila) != n for fila in matriz):
        raise ValueError("La matriz de tiempos debe ser cuadrada y no vacía.")
    mejor = min(permutations(range(n)), key=lambda perm: sum(matriz[i][perm[i]] for i in range(n)))
    pares = [(i, mejor[i]) for i in range(n)]
    return pares, sum(matriz[i][mejor[i]] for i in range(n))


def arbol_expansion_minima(nodos: list[str], aristas: list[tuple[str, str, float]]) -> list[tuple[str, str, float]]:
    """Árbol de expansión mínima por Kruskal."""
    padre = {nodo: nodo for nodo in nodos}

    def raiz(nodo: str) -> str:
        while padre[nodo] != nodo:
            padre[nodo] = padre[padre[nodo]]
            nodo = padre[nodo]
        return nodo

    resultado: list[tuple[str, str, float]] = []
    for a, b, peso in sorted(aristas, key=lambda e: e[2]):
        if a not in padre or b not in padre or a == b:
            continue
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[ra] = rb
            resultado.append((a, b, float(peso)))
            if len(resultado) == len(nodos) - 1:
                break
    if len(resultado) != len(nodos) - 1:
        raise ValueError("Las distancias no conectan todos los nodos de la ciudad.")
    return resultado

