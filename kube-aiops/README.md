# Kubernetes AIOps • incident triage and approved recovery

A deployment has no available endpoints. Should you restart the app, change an image or restore capacity? This lab separates a tentative diagnosis from permission to act.

### Try it locally
Python 3.12, no API keys or cluster needed. From the repository root:

```bash
cd kube-aiops
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python incident.py demo.log
```

The demo returns **capacity** with cosine similarity **0.872**. Similarity is a text match, not a probability. Replace demo.log with a short alert or relevant log excerpt.

| Signal | Next step |
|---|---|
| OOMKilled | Compare working set and memory limits |
| ImagePullBackOff | Check tag and registry access |
| CrashLoopBackOff | Review previous logs and recent config |
| Readiness failure | Check port, path and startup latency |
| Zero replicas | Check intent and optionally restore the lab replica |
| Weak or ambiguous match | Escalate |

A scikit-learn TF-IDF index compares character n-grams against five short runbooks. Low scores, close ties and multiple recognized markers trigger manual review. Novel phrasing, negation and noisy logs can mislead it. No production accuracy claim is implied.

### Optional local generative AI
With Ollama running locally, run `ollama pull qwen2.5:0.5b` then `python incident.py demo.log --explain`. Only the curated finding and score are sent to localhost. Generated text is never parsed as a command.

### Optional hands-on recovery
Use a fresh disposable kind cluster with Docker, kind and kubectl. Run each command in order and stop on errors.

```bash
kind create cluster --name aiops
kubectl --context=kind-aiops create namespace aiops-lab
kubectl --context=kind-aiops -n aiops-lab create deployment web --image=nginx:stable-alpine --replicas=0
kubectl --context=kind-aiops -n aiops-lab label deployment web aiops-demo=true
python incident.py demo.log --lab
```

Type RESTORE only if this is the intended lab. Any other response cancels. The CLI checks the opt-in label and replica count. An atomic JSON patch tests the resource version and zero count before changing replicas to one. A rollout check and a second read verify deployment identity and availability. A timeout may leave the change applied. Inspect the deployment before retrying. Availability does not verify business responses.

Clean up only the disposable cluster you created with `kind delete cluster --name aiops`.

### Test scope
The tests exercise real text matching and mocked kubectl and Ollama interfaces. The interactive prompt is a lab safeguard. Production use would require independent authorization, access controls, audit storage, telemetry validation and service-level checks.
