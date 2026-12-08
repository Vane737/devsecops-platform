# Arquitectura

## Componentes
- **app**: API Flask (gunicorn). Logs JSON por stdout, métricas en `/metrics`, `/health`, endpoints de prueba `/error` y `/slow`. 3 réplicas.
- **lb (Nginx)**: balanceo round-robin vía DNS de Docker (`resolver 127.0.0.11`), reintenta ante 502/503.
- **vault**: almacena `secret/app/API_KEY`. `vault-init` lo carga desde variables de entorno en el arranque.
- **Prometheus**: descubre las réplicas con `dns_sd_configs`, evalúa reglas (`alerts.yml`) y envía a **Alertmanager**.
- **node-exporter**: métricas del host. **Grafana**: datasource y dashboard provisionados.
- **ELK**: Filebeat (autodiscover Docker + hints) → Elasticsearch → Kibana. Índices `devsecops-logs-*`.

## Flujo de datos
- Métricas: app → Prometheus (pull cada 10 s) → Grafana / Alertmanager.
- Logs: app (stdout JSON) → Docker → Filebeat → Elasticsearch → Kibana.
- Secretos: `.env` local → Vault → app (lectura en runtime por HTTP).

## Alertas
| Alerta | Condición |
|---|---|
| InstanceDown | `up{job="app"}==0` 20 s |
| HighErrorRate | >5% respuestas 5xx |
| HighLatencyP95 | p95 > 1 s |
| HostHighCPU | CPU > 85% |
| HostLowMemory | memoria disponible < 10% |

## Trazas (opcional)
No implementadas; extensión sugerida: OpenTelemetry + Jaeger/Tempo.
