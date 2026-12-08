# Seguridad (DevSecOps)

## Gestión de secretos
- Ninguna credencial está en el repo: `.env` está en `.gitignore`; solo se versiona `.env.example` con valores de ejemplo.
- La API key vive en **Vault** y la app la lee en runtime. `/secret-check` nunca la expone.
- **gitleaks** en CI detecta secretos en el historial.
- Limitación: Vault corre en *dev mode* (en memoria, token raíz). En producción: modo servidor, AppRole/políticas mínimas, TLS.

## Escaneo de vulnerabilidades
- **Trivy fs** (dependencias `requirements.txt` + misconfiguraciones Dockerfile/Compose) y **Trivy image**.
- **Gate**: `exit-code: 1` con severidad `CRITICAL` → el job falla y `deploy-smoke` no se ejecuta (despliegue bloqueado).
- Reporte HIGH/CRITICAL completo como artefacto del workflow.

## Hardening (con justificación)
| Medida | Justificación |
|---|---|
| Usuario no root (UID 10001) | Limita impacto de una explotación |
| `read_only: true` + tmpfs `/tmp` | Impide modificar binarios/persistir malware |
| `cap_drop: ALL` | La app no necesita capacidades de Linux |
| `no-new-privileges` | Evita escalada con setuid |
| Límites CPU/memoria | Mitiga DoS por agotamiento de recursos |
| Imagen `slim` con versiones fijadas | Menor superficie de ataque, builds reproducibles |
| Red `backend` interna; solo se publican los puertos necesarios | Reduce exposición |
| `server_tokens off` en Nginx | Oculta versión |
| Healthchecks | Detecta servicios degradados |

## Excepciones aceptadas (laboratorio)
- Filebeat corre como root para leer logs de Docker.
- Elasticsearch con `xpack.security` desactivado (red local aislada). En producción: TLS y autenticación.
