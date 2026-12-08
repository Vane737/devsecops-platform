#!/bin/sh
# Espera a Vault y carga el secreto desde variables de entorno (no desde el repo)
until vault status >/dev/null 2>&1; do sleep 1; done
vault kv put secret/app API_KEY="$APP_API_KEY"
echo "Secreto cargado en Vault"
