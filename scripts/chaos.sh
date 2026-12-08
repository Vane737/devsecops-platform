#!/usr/bin/env bash
# Simulación de fallos. Uso: ./scripts/chaos.sh [kill|errors|slow|load]
set -e
case "$1" in
  kill)   # mata una réplica: Docker la reinicia y el LB sigue sirviendo
    C=$(docker ps --filter name=devsecops-app -q | head -1)
    docker kill "$C"; echo "Réplica $C eliminada. Observa: docker ps / alerta InstanceDown"
    for i in $(seq 1 10); do curl -s -o /dev/null -w "%{http_code} " localhost:8080/; done; echo;;
  errors) for i in $(seq 1 200); do curl -s -o /dev/null localhost:8080/error; done; echo "200 errores 5xx generados";;
  slow)   for i in $(seq 1 40); do curl -s -o /dev/null localhost:8080/slow & done; wait; echo "tráfico lento generado";;
  load)   for i in $(seq 1 2000); do curl -s -o /dev/null localhost:8080/ & [ $((i%50)) -eq 0 ] && wait; done; wait; echo "carga generada";;
  *) echo "uso: $0 [kill|errors|slow|load]";;
esac
