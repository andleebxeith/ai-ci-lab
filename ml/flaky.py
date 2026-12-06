import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])

# 1: 1/0 column for failed runs
df["fail"] = (df["result"] == "fail").astype(int)

# 2: flips per test = runs whose result differs from the previous run
flips = df.groupby("test")["fail"].apply(lambda s: int((s.diff().dropna() != 0).sum()))
runs = df.groupby("test")["fail"].size()

# 3: flip rate = flips / (runs - 1), ranked
rate = (flips / (runs - 1)).sort_values(ascending=False)
print(rate.to_string(float_format=lambda v: f"{v:.2f}"))

# 4: quarantine list
flaky = rate[rate >= 0.20].index.tolist()
with open("quarantine.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(flaky) + ("\n" if flaky else ""))
print(f"\nQuarantined: {flaky}")
