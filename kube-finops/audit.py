"""Review per-container CPU requests from two Prometheus instant vectors."""
import argparse
import json
import math
from pathlib import Path


def vector(response):
    data = response["data"]
    if response["status"] != "success" or data["resultType"] != "vector" or response.get("warnings"):
        raise ValueError("Expected a complete Prometheus instant vector")
    values = {}
    for sample in data["result"]:
        labels = sample["metric"]
        key = tuple(labels[name] for name in ("namespace", "pod", "container"))
        timestamp, raw = sample["value"]
        cpu = float(raw)
        if key in values or not math.isfinite(cpu) or cpu < 0:
            raise ValueError(f"Duplicate or invalid sample for {key}")
        values[key] = (timestamp, cpu * 1000)
    return values


def audit(snapshot):
    requests = vector(snapshot["requests"])
    usage = vector(snapshot["p95"])
    rows = []
    for key, (timestamp, reserved) in sorted(requests.items()):
        row = dict(zip(("namespace", "pod", "container"), key))
        row.update(request_m=round(reserved, 2), candidate_m=0)
        if key not in usage or usage[key][0] != timestamp:
            row["status"] = "missing_or_stale"
        else:
            observed = usage[key][1]
            target = max(50, math.ceil(observed * 1.30 / 10) * 10)
            row.update(p95_m=round(observed, 2), review_target_m=target)
            if reserved == 0 or observed > reserved:
                row["status"] = "check_capacity"
            elif reserved - target >= 50:
                row.update(status="review", candidate_m=round(reserved - target, 2))
            else:
                row["status"] = "keep"
        rows.append(row)
    return {"candidate_cpu_m": round(sum(r["candidate_m"] for r in rows), 2),
            "usage_without_request": len(usage.keys() - requests.keys()), "containers": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(json.loads(args.snapshot.read_text())), indent=2))
