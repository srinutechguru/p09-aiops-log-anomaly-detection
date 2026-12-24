#!/usr/bin/env bash
set -euo pipefail

echo "[1/4] Checking shell script syntax..."
bash -n scripts/build-and-load.sh
bash -n scripts/autofix.sh
echo "  [OK] Shell syntax valid."

echo "[2/4] Checking Python syntax..."
python3 -m py_compile app/aiops_log_analysis.py
echo "  [OK] Python syntax valid."

echo "[3/4] Checking Kustomize overlays (if populated)..."
for env in dev qa perf uat pre-prod prod; do
  if [[ -s "k8s/overlays/${env}/kustomization.yaml" ]]; then
    kubectl kustomize "k8s/overlays/${env}" > /dev/null
    echo "  [OK] k8s/overlays/${env}"
  else
    echo "  [SKIP] k8s/overlays/${env} is empty (populate in Generation 3)"
  fi
done

echo "[4/4] Checking local Docker daemon..."
if docker info > /dev/null 2>&1; then
  echo "  [OK] Docker is running."
else
  echo "  [WARN] Docker daemon not reachable."
fi
