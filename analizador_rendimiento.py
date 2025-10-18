import time
import statistics
import functools
import datetime
from collections import defaultdict, Counter
from typing import List, Dict, Tuple


UMBRALES = {'rapido': 0.5, 'normal': 1.0, 'lento': 2.0}



def parsear_log(linea: str) -> dict:
    """
    Parsea una línea de log con formato:
    YYYY-MM-DD HH:MM:SS METHOD /endpoint STATUS TIME

    Devuelve dict con: timestamp (datetime), method, endpoint, status (int), time (float)
    """
    partes = linea.strip().split()
    if len(partes) < 6:
        raise ValueError(f"Línea de log con formato inesperado: {linea!r}")
    fecha = partes[0]
    hora = partes[1]
    method = partes[2]
    endpoint = partes[3]
    status = int(partes[4])
    tiempo = float(partes[5])
    timestamp = datetime.datetime.fromisoformat(fecha + ' ' + hora)
    return {
        'timestamp': timestamp,
        'method': method,
        'endpoint': endpoint,
        'status': status,
        'time': tiempo
    }


def calcular_percentiles(tiempos: List[float], percentiles: List[int] = [50, 90, 95, 99]) -> Dict[int, float]:
    """
    Calcula percentiles (p50,p90,p95,p99) usando interpolación lineal simple.
    Devuelve dict {percentil: valor}.
    """
    if not tiempos:
        return {p: 0.0 for p in percentiles}
    datos = sorted(tiempos)
    n = len(datos)

    def _percentil(p: int) -> float:
        if n == 1:
            return datos[0]
        k = (n - 1) * (p / 100.0)
        f = int(k)
        c = min(f + 1, n - 1)
        if f == c:
            return datos[int(k)]
        d0 = datos[f] * (c - k)
        d1 = datos[c] * (k - f)
        return d0 + d1

    return {p: _percentil(p) for p in percentiles}


def clasificar_rendimiento(tiempo: float) -> str:
    """
    Clasifica tiempos según UMBRALES globales:
    - rápida (< 0.5s)
    - normal (0.5 - 1s)
    - lenta (1 - 2s)
    - crítica (> 2s)
    """
    if tiempo < UMBRALES['rapido']:
        return 'rápida'
    if tiempo < UMBRALES['normal']:
        return 'normal'
    if tiempo < UMBRALES['lento']:
        return 'lenta'
    return 'crítica'


lambda_filter_errors = lambda entradas: list(filter(lambda e: e['status'] >= 400, entradas))


lambda_map_timestamps = lambda entradas: list(map(lambda e: e['timestamp'].isoformat(sep=' '), entradas))


lambda_sorted_by_time = lambda entradas: sorted(entradas, key=lambda e: e['time'])


lambda_extract_endpoint = lambda e: e['endpoint']


lambda_to_time = lambda s: float(s)



def contador_alertas(umbral: float):
    """
    Retorna una función que cuenta cuántas alertas (> umbral) se han registrado.
    Demuestra cierre con 'nonlocal' para mantener el contador entre llamadas.
    """
    contador = 0

    def _contador(tiempo: float) -> int:
        nonlocal contador
        if tiempo > umbral:
            contador += 1
        return contador

    return _contador



def demo_mutable_vs_inmutable():
    """
    Demuestra la diferencia entre modificar una lista (mutable) y un int (inmutable)
    desde el interior de una función.
    """
    lista = []
    numero = 0

    def añadir_lista(x):
        
        lista.append(x)

    def intentar_sumar_numeros(x):
        nonlocal_num = {'n': 0}  
        nonlocal_num['n'] += x
        return nonlocal_num['n']

    añadir_lista(1)
    nuevo_valor = intentar_sumar_numeros(1)
    return lista, nuevo_valor



def procesar_logs(ruta_archivo: str) -> Tuple[List[dict], dict]:
    """
    Procesa todo el archivo de logs y devuelve:
      - lista de entradas procesadas
      - resumen estadístico en dict
    """
    entradas = []
    with open(ruta_archivo, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            try:
                e = parsear_log(linea)
                entradas.append(e)
            except Exception as ex:
                print(f"Warning: no se pudo parsear línea: {linea} -> {ex}")

    tiempos = list(map(lambda e: e['time'], entradas))

    # métricas básicas
    total = len(tiempos)
    promedio = statistics.mean(tiempos) if tiempos else 0.0
    maximo = max(tiempos) if tiempos else 0.0
    minimo = min(tiempos) if tiempos else 0.0
    desviacion = statistics.pstdev(tiempos) if tiempos else 0.0

    percentiles = calcular_percentiles(tiempos, [50, 90, 95, 99])

    # distribución por códigos
    status_counts = Counter(map(lambda e: e['status'], entradas))
    distribucion = {
        '2xx': sum(v for k, v in status_counts.items() if 200 <= k < 300),
        '3xx': sum(v for k, v in status_counts.items() if 300 <= k < 400),
        '4xx': sum(v for k, v in status_counts.items() if 400 <= k < 500),
        '5xx': sum(v for k, v in status_counts.items() if 500 <= k < 600),
    }

    
    grouped = defaultdict(list)
    for e in entradas:
        grouped[e['endpoint']].append(e['time'])
    promedio_por_endpoint = [(ep, statistics.mean(ts), len(ts)) for ep, ts in grouped.items()]
    top_lentos = sorted(promedio_por_endpoint, key=lambda x: x[1], reverse=True)[:10]

    
    umbral_alerta = UMBRALES['rapido']  
    contador = contador_alertas(umbral_alerta)
   
    for ep, avg, count in promedio_por_endpoint:
        
        contador(avg)

    
    errores = list(filter(lambda e: e['status'] >= 400, entradas))
    tasa_error = (len(errores) / total * 100.0) if total > 0 else 0.0

    resumen = {
        'total': total,
        'promedio': promedio,
        'maximo': maximo,
        'minimo': minimo,
        'desviacion': desviacion,
        'percentiles': percentiles,
        'distribucion_codigos': distribucion,
        'status_counts': dict(status_counts),
        'top_lentos': top_lentos,
        'errores': len(errores),
        'tasa_error': tasa_error,
        'clasificacion': dict(Counter(map(lambda t: clasificar_rendimiento(t), tiempos))),
        'alertas_contadas_por_closure': contador(0)  
    }

    return entradas, resumen


def generar_reporte_md(resumen: dict, ruta_salida: str = 'reporte_rendimiento.md') -> None:
    """
    Genera un reporte Markdown con las métricas calculadas.
    """
    now = datetime.datetime.now().isoformat(sep=' ')
    lines = []
    lines.append(f"# Reporte de Rendimiento\n")
    lines.append(f"- **Fecha de generación:** {now}\n")
    lines.append(f"- **Total de requests procesados:** {resumen['total']}")
    lines.append(f"- **Errores (>=400):** {resumen['errores']}  - Tasa de error: {resumen['tasa_error']:.2f}%\n")
    lines.append("## Estadísticas de tiempos (segundos)")
    lines.append(f"- Promedio: {resumen['promedio']:.6f} s")
    lines.append(f"- Máximo: {resumen['maximo']:.6f} s")
    lines.append(f"- Mínimo: {resumen['minimo']:.6f} s")
    lines.append(f"- Desviación estándar (poblacional): {resumen['desviacion']:.6f} s\n")
    lines.append("### Percentiles")
    for p, v in resumen['percentiles'].items():
        lines.append(f"- P{p}: {v:.6f} s")
    lines.append("\n## Top 10 endpoints más lentos (promedio, n_calls)")
    for ep, avg, cnt in resumen['top_lentos']:
        lines.append(f"- **{ep}** - {avg:.6f} s (calls: {cnt})")
    lines.append("\n## Distribución de códigos HTTP")
    for k, v in resumen['distribucion_codigos'].items():
        lines.append(f"- {k}: {v}")
    lines.append("\n## Clasificación de tiempos (según umbrales)")
    for k, v in resumen['clasificacion'].items():
        lines.append(f"- {k}: {v}")
    lines.append("\n## Observaciones y recomendaciones")
    if resumen['tasa_error'] > 1.0:
        lines.append("- Revisar endpoints con errores (4xx, 5xx). Priorizar 5xx.")
    else:
        lines.append("- Tasa de error baja. Mantener monitoreo.")
    # alerts list
    lines.append("\n## Alertas (endpoints con promedio > umbral rápido)")
    for ep, avg, cnt in resumen['top_lentos']:
        if avg > UMBRALES['rapido']:
            lines.append(f"- {ep} -> avg {avg:.6f} s (calls: {cnt})")
    lines.append("\n---\n*Reporte generado por analizador_rendimiento.py*")

    with open(ruta_salida, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    print(f"Reporte generado en: {ruta_salida}")


def main():
    archivo_logs = 'Logs_ejemplo.txt'
    entradas, resumen = procesar_logs(archivo_logs)
    generar_reporte_md(resumen, 'reporte_rendimiento.md')
    # impresión resumida en consola
    print("Resumen rápido:")
    print(f"Total requests: {resumen['total']}")
    print(f"Errores: {resumen['errores']} (tasa {resumen['tasa_error']:.2f}%)")
    print("Top 5 endpoints más lentos:")
    for ep, avg, cnt in resumen['top_lentos'][:5]:
        print(f"  - {ep}: {avg:.3f}s ({cnt} calls)")


if __name__ == '__main__':
    main()
