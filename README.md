
What This Project Is & Real-Time Use Cases
What it does: Parses structured system/application logs (timestamp, level, message), scores them using an unsupervised IsolationForest ML model to flag anomalous entries without hard-coded regex rules, optionally sends flagged anomalies to your local Ollama LLM ([http://host.docker.internal:11434](http://host.docker.internal:11434), qwen3:8b) for private root-cause analysis (RCA), and outputs both a console summary and a structured anomaly_report.json.

Real-Time Use Cases:

Predicting server, network, or database failures early from noisy Kubernetes pod logs before full outages.

Privacy-preserving AI incident triage where sensitive production logs never leave your local network.

Automated on-call RCA summarization integrated into Jenkins pipelines, Kubernetes Job/CronJob schedules, and Slack alerts (#srinutechguru-cicd).


[ System / App Logs (sample_logs.txt) ]
                  │
                  ▼
┌──────────────────────────────────────────────────────────┐
│  SrinuTechGuru AIOps Analyzer (p09-aiops-logs:v1.0.0)    │
│  1. Parse timestamp, severity level, message length      │
│  2. IsolationForest ML model scores & flags anomalies    │
│  3. (Optional) Sends flagged anomalies to local Ollama   │
│     (http://host.docker.internal:11434) for RCA summary  │
└──────────────────────────┬───────────────────────────────┘
                           │
                           ▼
             Console Report + anomaly_report.json



p09-aiops-log-anomaly-detection/
├── app/
│   ├── aiops_log_analysis.py
│   ├── sample_logs.txt
│   ├── requirements.txt
│   └── Dockerfile
├── k8s/
│   ├── base/
│   │   ├── kustomization.yaml
│   │   ├── namespace.yaml
│   │   └── job.yaml
│   └── overlays/
│       ├── dev/kustomization.yaml
│       ├── qa/kustomization.yaml
│       ├── perf/kustomization.yaml
│       ├── uat/kustomization.yaml
│       ├── pre-prod/kustomization.yaml
│       └── prod/kustomization.yaml
├── argocd/
│   └── applicationset.yaml
├── scripts/
│   ├── build-and-load.sh
│   ├── validate.sh
│   └── autofix.sh
├── docs/
│   ├── local_instructions_execution_validation.txt
│   ├── jenkins_instructions_execution_validation.txt
│   └── jenkins.gitops_instructions_execution_validation.txt
├── .env.example
├── .gitignore
├── .gitignore.example
├── Jenkinsfile
├── Jenkinsfile.gitops
└── README.md


# p09-aiops-log-anomaly-detection

Production-grade **AIOps Log Anomaly Detection & Local LLM Root-Cause Analyzer** combining `scikit-learn` (`IsolationForest`) with private, local **Ollama** (`qwen3:8b`) RCA triage for **Method 1 (Mac mini + OrbStack + KinD `cka` cluster)**.

## Quick Start
```bash
cp .env.example .env
chmod +x scripts/*.sh
./scripts/autofix.sh
./scripts/validate.sh
docker build -t srinutechguru/p09-aiops-logs:v1.0.0 ./app
docker run --rm srinutechguru/p09-aiops-logs:v1.0.0
