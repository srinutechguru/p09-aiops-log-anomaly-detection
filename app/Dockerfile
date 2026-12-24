FROM python:3.12-slim AS builder
WORKDIR /wheels
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

FROM python:3.12-slim
LABEL maintainer="srinutechguru@gmail.com"
LABEL org.opencontainers.image.source="https://github.com/srinutechguru/p09-aiops-log-anomaly-detection"

RUN groupadd -r stggroup && useradd -r -g stggroup stguser
WORKDIR /app

COPY --from=builder /wheels /wheels
COPY requirements.txt .
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt && rm -rf /wheels

COPY aiops_log_analysis.py sample_logs.txt ./
RUN chown -R stguser:stggroup /app

USER stguser
CMD ["python", "aiops_log_analysis.py"]
