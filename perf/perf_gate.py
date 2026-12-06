import json
import os
import sys

# Thresholds are fractions; override with environment variables.
CHECKS = [
    ("p95_ms", "P95_THRESHOLD", 0.10),
    ("p99_ms", "P99_THRESHOLD", 0.20),
    ("peak_mem_kb", "MEM_THRESHOLD", 0.15),
]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    baseline = load("perf/baseline.json")  # 1
    current = load("perf/current.json")
    failed = False
    for key, env_name, default in CHECKS:
        limit = float(os.environ.get(env_name, default))
        base, cur = baseline[key], current[key]
        change = (cur - base) / base if base else 0.0
        print(f"{key}: baseline={base:.3f} current={cur:.3f} "
              f"change={change:+.1%} (limit {limit:.0%})")
        if change > limit:  # 2: more than the allowed % worse
            print(f"  -> FAIL: {key} is slower/larger than allowed")
            failed = True
    if failed:
        sys.exit(1)
    print("Performance OK")  # 3


if __name__ == "__main__":
    main()
