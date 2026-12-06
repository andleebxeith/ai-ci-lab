# Model comparison: before and after the new features

Before = files_changed, lines_changed, deps_updated.
After = the same three + test_duration_trend + author_recent_commits.

| Model | Features | Precision | Recall | False alarm rate |
| --- | --- | --- | --- | --- |
| logreg | before | 0.625 | 0.547 | 0.244 |
| forest | before | 0.507 | 0.578 | 0.419 |
| logreg | after | 0.606 | 0.625 | 0.302 |
| forest | after | 0.524 | 0.516 | 0.349 |

**Choice:** the saved model is `logreg` with the 5 features, because it has the best F1 score (0.615) after the new features were added.
