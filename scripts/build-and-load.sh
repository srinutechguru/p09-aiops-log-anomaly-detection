#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="${IMAGE_NAME:-srinutechguru/p09-aiops-logs}"
IMAGE_TAG="${1:-v1.0.0}"
KIND_CLUSTER="${KIND_CLUSTER:-cka}"

echo "[1/2] Building Docker image ${IMAGE_NAME}:${IMAGE_TAG}..."
docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" -t "${IMAGE_NAME}:latest" ./app

echo "[2/2] Loading image into KinD cluster '${KIND_CLUSTER}'..."
kind load docker-image "${IMAGE_NAME}:${IMAGE_TAG}" --name "${KIND_CLUSTER}"
kind load docker-image "${IMAGE_NAME}:latest" --name "${KIND_CLUSTER}"

echo "[OK] Image built and loaded into KinD cluster '${KIND_CLUSTER}'."
