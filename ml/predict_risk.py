import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]


def git(*args):
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True
    ).stdout


def diff_features(base):
    """Run git diff against base and return the model features as a dict."""
    files = lines = deps = 0
    for row in git("diff", "--numstat", f"{base}...HEAD").splitlines():
        added, deleted, path = row.split("\t", 2)
        files += 1
        if added == "-":  # binary file
            continue
        lines += int(added) + int(deleted)
        if path == "requirements.txt":
            deps += int(added)
    # commits by the latest author in the last 30 days
    email = git("log", "-1", "--format=%ae").strip()
    recent = git("log", "--since=30 days ago", f"--author={email}", "--format=%H")
    return {
        "files_changed": files,
        "lines_changed": lines,
        "deps_updated": deps,
        # not derivable from a diff: CI may export the measured trend
        "test_duration_trend": float(os.environ.get("TEST_DURATION_TREND", 0.0)),
        "author_recent_commits": len(recent.split()),
    }


def level_for(prob):
    if prob < 0.30:
        return "LOW"
    if prob < 0.60:
        return "MEDIUM"
    return "HIGH"


def top_reasons(model, X, n=2):
    if hasattr(model, "coef_"):
        weights = model.coef_[0]
        scores = weights * X.iloc[0].values
    else:
        means = pd.read_csv("ml/build_history.csv")[FEATURES].mean().replace(0, 1)
        scores = model.feature_importances_ * (X.iloc[0] / means).values
    ranked = sorted(zip(FEATURES, scores, X.iloc[0].values), key=lambda t: -t[1])
    return [f"{name} = {value:g}" for name, _, value in ranked[:n]]


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    feats = diff_features(base)
    # 1: failure probability
    model = joblib.load("ml/model.joblib")
    X = pd.DataFrame([feats])[FEATURES]
    prob = float(model.predict_proba(X)[0][1])
    # 2: LOW / MEDIUM / HIGH
    level = level_for(prob)
    # 3: print + top 2 reasons
    reasons = top_reasons(model, X)
    print(f"Build risk: {level} ({prob:.2f})")
    for r in reasons:
        print(f"  reason: {r}")
    # 4: report files
    action = {
        "LOW": "Fast path: core tests only.",
        "MEDIUM": "Full test suite.",
        "HIGH": "Full test suite and extra review.",
    }[level]
    with open("risk_comment.md", "w", encoding="utf-8") as f:
        f.write(f"## Build risk: {level} ({prob:.2f})\n\n")
        f.write(f"**Pipeline action:** {action}\n\n**Top reasons:**\n")
        for r in reasons:
            f.write(f"- {r}\n")
    with open("risk_level.txt", "w", encoding="utf-8") as f:
        f.write(level)
    # 5: expose to GitHub Actions
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"level={level}\n")


if __name__ == "__main__":
    main()
