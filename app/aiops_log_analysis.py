import json
import os
import pandas as pd
import requests
from sklearn.ensemble import IsolationForest

LOG_FILE = os.getenv("LOG_FILE", "sample_logs.txt")
REPORT_FILE = os.getenv("REPORT_FILE", "anomaly_report.json")
CONTAMINATION = float(os.getenv("CONTAMINATION", "0.15"))
ENABLE_OLLAMA = os.getenv("ENABLE_OLLAMA", "false").lower() == "true"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")

LEVEL_MAP = {"INFO": 1, "WARNING": 2, "ERROR": 3, "CRITICAL": 4}


def load_logs(path: str) -> pd.DataFrame:
    rows = []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            parts = line.strip().split(" ", 3)
            if len(parts) < 4:
                continue
            ts = f"{parts[0]} {parts[1]}"
            level = parts[2].upper()
            message = parts[3]
            if level not in LEVEL_MAP:
                continue
            rows.append({"timestamp": ts, "level": level, "message": message})
    return pd.DataFrame(rows)


def ask_ollama_rca(anomalies: list[dict]) -> str:
    prompt = (
        "You are a Senior DevOps SRE for SrinuTechGuru. "
        "Briefly summarize the likely root cause and 2 remediation steps for these anomalous log entries:\n"
        + json.dumps(anomalies[:5], indent=2)
    )
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json().get("response", "").strip()
    except Exception as exc:
        return f"Ollama RCA skipped ({exc})"


def main():
    df = load_logs(LOG_FILE)
    if df.empty:
        print("No valid log entries found.")
        return

    df["level_score"] = df["level"].map(LEVEL_MAP)
    df["message_length"] = df["message"].str.len()

    model = IsolationForest(contamination=CONTAMINATION, random_state=42)
    df["anomaly"] = model.fit_predict(df[["level_score", "message_length"]])

    flagged = df[df["anomaly"] == -1][["timestamp", "level", "message"]].to_dict(orient="records")

    print("=== SrinuTechGuru AIOps Log Anomaly Detection ===")
    print(f"Total logs analyzed : {len(df)}")
    print(f"Anomalies detected  : {len(flagged)}")
    for item in flagged:
        print(f"  [ANOMALY] {item['timestamp']} | {item['level']} | {item['message']}")

    report = {
        "brand": "SrinuTechGuru",
        "total_logs": len(df),
        "anomaly_count": len(flagged),
        "anomalies": flagged,
    }

    if ENABLE_OLLAMA and flagged:
        report["ollama_rca"] = ask_ollama_rca(flagged)
        print("\n=== Ollama Local LLM Root-Cause Analysis ===")
        print(report["ollama_rca"])

    with open(REPORT_FILE, "w", encoding="utf-8") as out:
        json.dump(report, out, indent=2)
    print(f"\nSaved report to {REPORT_FILE}")


if __name__ == "__main__":
    main()
