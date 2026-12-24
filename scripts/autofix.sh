#!/usr/bin/env bash
set -euo pipefail

echo "[1/3] Setting executable permissions on scripts/*.sh..."
chmod +x scripts/*.sh
echo "  [OK] Permissions updated."

echo "[2/3] Ensuring .env exists from .env.example..."
if [[ ! -f .env && -f .env.example ]]; then
  cp .env.example .env
  echo "  [OK] Created .env from .env.example."
else
  echo "  [OK] .env already present."
fi

echo "[3/3] Verifying .gitignore protects .env and anomaly_report.json..."
if grep -q "^\.env$" .gitignore && grep -q "anomaly_report.json" .gitignore; then
  echo "  [OK] .gitignore hygiene verified."
else
  echo "  [WARN] Verify .env and anomaly_report.json entries in .gitignore!"
fi

echo "[DONE] Autofix checks completed."
