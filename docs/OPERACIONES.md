# Operaciones en producción (se implementan las 3 opciones)

## 1. Fallos y reinicios
`restart: unless-stopped` + `HEALTHCHECK` en la imagen. Prueba:
```bash
./scripts/chaos.sh kill
docker ps    # la réplica vuelve a levantarse
```
Resultado esperado: el LB sigue respondiendo (200), Prometheus dispara `InstanceDown` brevemente y se resuelve al reiniciar.

## 2. Balanceador y escalabilidad
```bash
docker compose up -d --scale app=5
for i in $(seq 10); do curl -s localhost:8080/; echo; done   # observar distintos "instance"
./scripts/chaos.sh load
```
Prometheus detecta nuevas réplicas automáticamente (DNS SD).

## 3. Releases por pipeline
Tag `vX.Y.Z` → `release.yml`: versión (tag) → compilación → pruebas → escaneo Trivy (gate) → publicación en GHCR → GitHub Release.
Despliegue de una versión: `APP_VERSION=v1.0.0 docker compose up -d`.

## Escenarios de simulación
| Escenario | Comando | Evidencia |
|---|---|---|
| Caída de réplica | `chaos.sh kill` | Alerta InstanceDown, reinicio |
| Errores 5xx | `chaos.sh errors` | HighErrorRate, logs `level:ERROR` en Kibana |
| Latencia | `chaos.sh slow` | HighLatencyP95 |
| Carga | `chaos.sh load` | CPU/requests en Grafana |
