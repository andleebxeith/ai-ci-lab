import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

BASE_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
FEATURES = BASE_FEATURES + ["test_duration_trend", "author_recent_commits"]


def evaluate(df, features):
    """Train both models on `features`; return metrics and fitted models."""
    X, y = df[features], df["failed"]
    # 1: 75/25 split, stratified, fixed random_state
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )
    # 2: the two models
    models = {
        "logreg": LogisticRegression(max_iter=5000),
        "forest": RandomForestClassifier(random_state=42),
    }
    results = {}
    for name, model in models.items():
        # 3: fit, predict, precision / recall / false alarm rate
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
        results[name] = {
            "model": model,
            "precision": tp / (tp + fp) if (tp + fp) else 0.0,
            "recall": tp / (tp + fn) if (tp + fn) else 0.0,
            "false_alarm": fp / (fp + tn) if (fp + tn) else 0.0,
            "f1": f1_score(y_test, pred),
        }
    return results


def show(title, results):
    print(f"\n{title}")
    print(f"{'model':8} {'precision':>10} {'recall':>8} {'false alarm':>12}")
    for name, r in results.items():
        print(f"{name:8} {r['precision']:10.3f} {r['recall']:8.3f} {r['false_alarm']:12.3f}")


def write_metrics(before, after, best):
    lines = [
        "# Model comparison: before and after the new features",
        "",
        "Before = files_changed, lines_changed, deps_updated.",
        "After = the same three + test_duration_trend + author_recent_commits.",
        "",
        "| Model | Features | Precision | Recall | False alarm rate |",
        "| --- | --- | --- | --- | --- |",
    ]
    for label, res in (("before", before), ("after", after)):
        for name, r in res.items():
            lines.append(
                f"| {name} | {label} | {r['precision']:.3f} | {r['recall']:.3f} "
                f"| {r['false_alarm']:.3f} |"
            )
    lines += [
        "",
        f"**Choice:** the saved model is `{best}` with the 5 features, because it has "
        f"the best F1 score ({after[best]['f1']:.3f}) after the new features were added.",
        "",
    ]
    with open("ml/metrics.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    df = pd.read_csv("ml/build_history.csv")
    before = evaluate(df, BASE_FEATURES)
    after = evaluate(df, FEATURES)
    show("BEFORE (3 features)", before)
    show("AFTER (5 features)", after)
    # 4: save whichever model performs better (higher F1; ties go to logreg)
    best = max(after, key=lambda k: (after[k]["f1"], k == "logreg"))
    joblib.dump(after[best]["model"], "ml/model.joblib")
    write_metrics(before, after, best)
    print(f"\nSaved {best} to ml/model.joblib and wrote ml/metrics.md")


if __name__ == "__main__":
    main()
