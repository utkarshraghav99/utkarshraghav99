# Kubernetes FinOps | CPU request review

Which containers deserve a sizing review before buying more nodes? This read-only Python CLI compares Kubernetes CPU requests with historical Prometheus usage. It produces JSON for a platform team to review without cluster credentials.

## Run the synthetic demo

```bash
git clone https://github.com/utkarshraghav99/utkarshraghav99.git
cd utkarshraghav99/kube-finops
python3 -m unittest -v
python3 audit.py demo.json
```

Python 3.9+ with standard library only. CPU is shown in millicores (1000m = one core).

| Pod | Request | p95 | Decision |
|---|---:|---:|---|
| api | 1000m | 200m | Review 260m, a potential 740m reduction |
| worker | 250m | 310m | Investigate insufficient capacity |
| cache | 100m | 60m | Keep, difference below threshold |
| cron | 500m | unknown | Skip due to missing data |

## Use your own Prometheus exports

Run both instant queries at the same evaluation time against one cluster. Save each full JSON response as requests.json and p95.json. Adapt labels to your installation and remove duplicate scrapes.

**Requests** from kube-state-metrics

```promql
max by (namespace,pod,container) (
  kube_pod_container_resource_requests{resource="cpu",unit="core"}
)
```

**Usage** from cAdvisor, seven days of five-minute CPU rates

```promql
quantile_over_time(0.95, (
  sum by (namespace,pod,container) (
    rate(container_cpu_usage_seconds_total{container!="",container!="POD",pod!=""}[5m])
  )
)[7d:5m])
```

```bash
python3 -c 'import json; print(json.dumps({k:json.load(open(k+".json")) for k in ("requests","p95")}))' > snapshot.json
python3 audit.py snapshot.json
```

## Decision rules and limits

Join namespace, pod and container. Add 30% headroom to p95, round up to 10m and apply a 50m floor. Flag reductions of at least 50m. These are example thresholds. Unmatched usage is counted separately. Missing or mismatched evaluation timestamps prevent a reduction recommendation.

A matching timestamp does not prove seven days of coverage. Check pod age, restarts, scrape gaps, throttling, peak demand and HPA targets before acting. Test one replica and watch latency and errors. Restore the previous request if service health degrades.

Released requests can improve scheduling density. Actual billing falls only if capacity or billed resources can be reduced. This demo makes no changes and measures no production savings.
