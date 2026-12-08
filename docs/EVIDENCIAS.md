# Evidencias
Agregar aquí las capturas (guardarlas en `docs/img/`) tras ejecutar el proyecto.

- [ ] `docker compose ps` con todos los servicios healthy → `img/compose-ps.png`
- [ ] Respuestas de `curl` mostrando balanceo entre réplicas → `img/balanceo.png`
- [ ] Kibana Discover con logs de la app → `img/kibana.png`
- [ ] Dashboard Grafana → `img/grafana.png`
- [ ] Prometheus Targets y Alerts (alerta en *Firing*) → `img/prometheus.png`
- [ ] Alertmanager con alerta activa → `img/alertmanager.png`
- [ ] Pipeline en GitHub Actions (verde) → `img/pipeline-ok.png`
- [ ] Pipeline **bloqueado** por Trivy (ej. añadir temporalmente una dependencia vulnerable) → `img/pipeline-bloqueado.png`
- [ ] Reporte de Trivy → `img/trivy.png`
- [ ] Prueba de fallo: `chaos.sh kill` y recuperación → `img/chaos.png`

Ejemplo de inserción: `![Grafana](img/grafana.png)`

## Mejoras aplicadas
- Descubrimiento dinámico de réplicas, dashboards y datasources provisionados como código.
- Gate de seguridad en el pipeline antes del despliegue.
