# Reporte de Rendimiento

- **Fecha de generación:** 2025-10-17 22:09:03.059151

- **Total de requests procesados:** 50
- **Errores (>=400):** 3  - Tasa de error: 6.00%

## Estadísticas de tiempos (segundos)
- Promedio: 0.254560 s
- Máximo: 1.234000 s
- Mínimo: 0.011000 s
- Desviación estándar (poblacional): 0.304593 s

### Percentiles
- P50: 0.123000 s
- P90: 0.689100 s
- P95: 0.891100 s
- P99: 1.234000 s

## Top 10 endpoints más lentos (promedio, n_calls)
- **/api/upload** - 1.234000 s (calls: 1)
- **/api/backup** - 1.234000 s (calls: 1)
- **/api/orders** - 0.892000 s (calls: 1)
- **/api/export** - 0.890000 s (calls: 1)
- **/api/reports** - 0.789000 s (calls: 1)
- **/api/stats** - 0.678000 s (calls: 1)
- **/api/payment** - 0.567000 s (calls: 1)
- **/api/process** - 0.567000 s (calls: 1)
- **/api/dashboard** - 0.456000 s (calls: 1)
- **/api/search** - 0.456000 s (calls: 1)

## Distribución de códigos HTTP
- 2xx: 47
- 3xx: 0
- 4xx: 2
- 5xx: 1

## Clasificación de tiempos (según umbrales)
- rápida: 42
- normal: 6
- lenta: 2

## Observaciones y recomendaciones
- Revisar endpoints con errores (4xx, 5xx). Priorizar 5xx.

## Alertas (endpoints con promedio > umbral rápido)
- /api/upload -> avg 1.234000 s (calls: 1)
- /api/backup -> avg 1.234000 s (calls: 1)
- /api/orders -> avg 0.892000 s (calls: 1)
- /api/export -> avg 0.890000 s (calls: 1)
- /api/reports -> avg 0.789000 s (calls: 1)
- /api/stats -> avg 0.678000 s (calls: 1)
- /api/payment -> avg 0.567000 s (calls: 1)
- /api/process -> avg 0.567000 s (calls: 1)

---
*Reporte generado por analizador_rendimiento.py*