"""Offline incident triage with a narrowly scoped kind recovery lab."""
import argparse
import json
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

from sklearn.feature_extraction.text import TfidfVectorizer

BOOK = {
    "capacity": ("deployment scaled to zero replicas no available endpoints desired replicas 0",
                 "Check desired replicas and whether scale-down was intentional."),
    "memory": ("OOMKilled out of memory container killed memory limit exceeded exit 137",
               "Compare peak working set with container limits before resizing."),
    "image": ("ImagePullBackOff ErrImagePull failed to pull image manifest unknown registry",
              "Verify image tag, registry availability and pull permissions."),
    "crash": ("CrashLoopBackOff back-off restarting failed container application startup exception",
              "Check previous container logs and recent config changes."),
    "probe": ("readiness probe failed connection refused HTTP status 503 timeout",
              "Check probe port, path and startup latency."),
}
VECTOR = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
INDEX = VECTOR.fit_transform([entry[0] for entry in BOOK.values()])
BASE = ["kubectl", "--context=kind-aiops", "-n", "aiops-lab"]
TARGET = "deployment/web"


def diagnose(log):
    scores = (INDEX @ VECTOR.transform([log]).T).toarray().ravel()
    best, second = scores.argsort()[-2:][::-1]
    label = list(BOOK)[best]
    markers = ("scaled to zero", "oomkilled", "imagepullbackoff", "crashloopbackoff", "readiness probe failed")
    if sum(m in log.lower() for m in markers) > 1:
        label = "unknown"
    if scores[best] < .22 or scores[best] - scores[second] < .08:
        label = "unknown"
    return {"match": label, "similarity": round(float(scores[best]), 3),
            "next": BOOK[label][1] if label in BOOK else "Escalate for manual triage."}


def explain(report):
    # Only curated findings go to the local model. Its response is display-only.
    prompt = "Explain this tentative finding in two sentences without commands: " + json.dumps(report)
    payload = json.dumps(dict(model="qwen2.5:0.5b", prompt=prompt, stream=False)).encode()
    request = Request("http://127.0.0.1:11434/api/generate", payload,
                      {"Content-Type": "application/json"})
    with urlopen(request, timeout=60) as response:
        return json.load(response)["response"]


def kubectl(*args):
    return subprocess.check_output(BASE + list(args), text=True, timeout=110)


def recover(label, run=kubectl, ask=input):
    if label != "capacity":
        return "manual review only"
    current = json.loads(run("get", TARGET, "-o", "json"))
    meta = current["metadata"]
    if meta.get("labels", {}).get("aiops-demo") != "true" or current["spec"].get("replicas") != 0:
        return "blocked: expected opted-in lab deployment at zero"
    if ask("kind-aiops / aiops-lab / web: type RESTORE to scale 0 -> 1: ") != "RESTORE":
        return "cancelled"
    patch = [{"op": "test", "path": "/metadata/resourceVersion", "value": meta["resourceVersion"]},
             {"op": "test", "path": "/spec/replicas", "value": 0},
             {"op": "replace", "path": "/spec/replicas", "value": 1}]
    run("patch", TARGET, "--type=json", "-p", json.dumps(patch))
    run("rollout", "status", TARGET, "--timeout=90s")
    final = json.loads(run("get", TARGET, "-o", "json"))
    if (final["metadata"]["uid"] != meta["uid"] or final["spec"]["replicas"] != 1
            or final["status"].get("availableReplicas", 0) != 1):
        raise RuntimeError("Availability unverified. Inspect the lab before retrying.")
    return "verified: one available replica"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("log", type=Path)
    cli.add_argument("--lab", action="store_true", help="Offer interactive kind recovery")
    cli.add_argument("--explain", action="store_true", help="Use optional local Ollama")
    args = cli.parse_args()
    result = diagnose(args.log.read_text(encoding="utf8"))
    print(json.dumps(result, indent=2))
    if args.explain:
        print(explain(result))
    if args.lab:
        print(recover(result["match"]))
