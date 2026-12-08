# Plataforma Local de CI/CD, Observabilidad y Seguridad

Proyecto Final: aplicación Flask desplegada con Docker Compose, con pipeline DevSecOps en GitHub Actions,
observabilidad (ELK + Prometheus/Grafana/Alertmanager), gestión de secretos con Vault y operaciones de producción simuladas.
Todo corre **100% local**.

## Arquitectura
```
 cliente ──► Nginx (LB :8080) ──► app x3 (Flask/gunicorn) ──► Vault (secretos)
                                    │  │ /metrics                 
                                    │  └────► Prometheus ─► Alertmanager
                                    │              └────► Grafana :3000      node-exporter (host)
                                    └ logs JSON (stdout) ─► Filebeat ─► Elasticsearch ─► Kibana :5601
```
Detalle en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md).

## Requisitos
Docker + Docker Compose v2, ~4 GB RAM libres. En Linux: `sudo sysctl -w vm.max_map_count=262144`.

## Despliegue
```bash
git clone <URL-DE-TU-REPO> && cd devsecops-platform
cp .env.example .env          # editar valores (el .env NO se versiona)
docker compose up -d --build
docker compose ps
```

| Servicio | URL | Credenciales |
|---|---|---|
| App (vía balanceador) | http://localhost:8080 | – |
| Grafana | http://localhost:3000 | admin / `GRAFANA_ADMIN_PASSWORD` |
| Prometheus | http://localhost:9090 | – |
| Alertmanager | http://localhost:9093 | – |
| Kibana | http://localhost:5601 | – |

## Verificación rápida
```bash
curl localhost:8080/                 # varía "instance" => balanceo entre 3 réplicas
curl localhost:8080/secret-check     # {"vault_secret_loaded":true}
curl localhost:8080/metrics          # métricas Prometheus
```
- **Kibana**: Stack Management → Data Views → crear `devsecops-logs-*` → Discover.
- **Grafana**: dashboard *App + Host Overview* (provisionado automáticamente).
- **Prometheus**: Status → Targets (3 réplicas + node + prometheus); Alerts.

## Simulación de fallos
```bash
./scripts/chaos.sh kill     # mata una réplica: reinicio automático + LB sin corte
./scripts/chaos.sh errors   # dispara alerta HighErrorRate
./scripts/chaos.sh slow     # dispara HighLatencyP95
./scripts/chaos.sh load     # carga para ver métricas/CPU
docker compose up -d --scale app=5   # escalar
```
Ver [docs/OPERACIONES.md](docs/OPERACIONES.md).

## CI/CD
- `.github/workflows/ci.yml`: tests → gitleaks → Trivy (fs/IaC + imagen, **bloquea CRITICAL**) → despliegue smoke con Compose.
- `.github/workflows/release.yml`: al crear un tag `vX.Y.Z` → build → test → escaneo → push a GHCR → GitHub Release.

```bash
git tag v1.0.0 && git push origin v1.0.0
```

## Documentación
- [Arquitectura](docs/ARQUITECTURA.md) · [Seguridad](docs/SEGURIDAD.md) · [Operaciones](docs/OPERACIONES.md) · [Evidencias](docs/EVIDENCIAS.md)

## Cobertura del enunciado
| Requisito | Implementación |
|---|---|
| ELK | Filebeat + Elasticsearch + Kibana |
| Prometheus/Grafana + alertas | `prometheus/`, `grafana/`, `alertmanager/` |
| Gestión de secretos | HashiCorp Vault + `.env` ignorado + gitleaks |
| Escaneo de vulnerabilidades | Trivy en pipeline (bloqueo CRITICAL) |
| Hardening | non-root, read-only FS, cap_drop ALL, no-new-privileges, límites |
| Operaciones (3 de 3) | Reinicios + healthchecks · Load balancer + 3 réplicas · Releases por tag |

## Notas para Windows (Docker Desktop + WSL2)
- Ejecutar desde PowerShell/Git Bash dentro de la carpeta del proyecto. `chaos.sh` requiere Git Bash o WSL.
- Los archivos `.sh` deben tener finales de línea LF (ya forzado en `.gitattributes`).
- Aumentar memoria de mapas para Elasticsearch: `wsl -d docker-desktop sysctl -w vm.max_map_count=262144`.
- node-exporter mide la VM de WSL2 de Docker Desktop, no el Windows anfitrión (documentado como limitación).

## Perfil ligero (equipos con 8 GB de RAM)
Por defecto se levantan 2 réplicas y Elasticsearch/Kibana tienen heap y límites reducidos (~3 GB en total).
Para escalar en la demo: `docker compose up -d --scale app=3`. Configurar `.wslconfig` con `memory=5GB`.
