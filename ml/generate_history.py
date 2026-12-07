import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})
# Task 2: two extra features (drawn after the first three, so those stay identical).
# How each is calculated (this synthetic history stands in for real CI data):
# - test_duration_trend: seconds by which the test suite's average duration
#   changed per build over the last 10 builds (here a normal draw around 0,
#   because this synthetic history has no real timing log).
# - author_recent_commits: commits by the build's author in the 30 days
#   before the build (here an integer 0-30, matching the 30-day window
#   used in ml/predict_risk.py).
df["test_duration_trend"] = rng.normal(0.0, 1.0, n).round(3)
df["author_recent_commits"] = rng.integers(0, 30, n)

# 1: failure score that grows with every feature (+ a little noise)
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.6 * df["test_duration_trend"]
    - 0.05 * (df["author_recent_commits"] - 15)
    - 3.2
    + rng.normal(0, 0.3, n)
)
# 2: score -> probability -> sampled 0/1 outcome
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)

# 3: test re-runs: 5 tests x 20 runs, three of them flaky
flaky_chance = {
    "test_parse_orders": 0.0,
    "test_order_total": 0.0,
    "test_bad_line_raises": 0.30,
    "test_inventory_flow": 0.45,
    "test_api_timeout": 0.35,
}
rows = []
for test, chance in flaky_chance.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)
print(f"history: {n} builds, {df['failed'].mean():.0%} failed")
