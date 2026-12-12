# Evaluation and remaining gaps

Based on [snapshot 555892c](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/tree/555892c94ca105c66a27f394c9f3594a15b99ad0). The changes are local. The simulator and original training split are unchanged. The three predictors were chosen with knowledge of the synthetic churn formula. Unweighted logistic regression uses standardized features and alpha 10. The cutoff is the 90th percentile of five-fold out-of-fold training scores (0.1223). A roughly 10% review budget is an illustrative assumption. The cutoff cannot guarantee a fixed queue size.

| Sample | TN | FP | FN | TP | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previously reviewed 120, v2 | 99 | 10 | 8 | 3 | 23.08% | 27.27% |
| New 12,000, v1 candidate | 0 | 10992 | 0 | 1008 | 8.40% | 100% |
| New 12,000, v2 priority | 9992 | 1000 | 828 | 180 | 15.25% | 17.86% |

New rows pool 20 independent seeds 3000–3019 from the same generator. The v1 candidate was withheld in the UI. Average precision rose from 0.1133 to 0.1206. Reviewing 1,180 profiles at random would yield about 99 positives in expectation. The new queue found 180, but 1,000 unnecessary reviews and 828 misses remain. No real customer validation or calibrated probability is claimed. Before outreach, obtain authorized time-indexed outcomes, agree on contact costs and evaluate on a later period.

Watson now uses SentimentOptions. SDK success and failure were mocked. Live authentication, scoring and service availability remain unverified.

## P1 · Reliability

Shared named features, numeric and text validation, sanitized service errors, startup caching, readiness checks and separate SDK dependencies are implemented. Twelve tests passed in each Linux Python 3.12.16 environment. Both passed pip check. Streamlit AppTest used a real local Flask server. Windows, hosted CI and manual browser testing remain unverified.

## P2 · Interpretation and deployment

K-Means comparisons cover k=2–5 with seeds 42, 7 and 19. Three segments remain for continuity. Their silhouettes span .165–.168 and adjusted Rand agreement with seed 42 is .620–.636. Inspect profiles for medians and counts. IDs are unstable across fits. DBSCAN is exploratory only.

CLTV holdout RMSE was 3,738.20 versus 11,148.16 for a training-mean predictor. R² was .887. The target depends on the input spending formula. No real currency or future period exists. Before using historical data, specify currency, observation cutoff and forecast horizon, prevent future data leakage and evaluate on a later period.

No Watson Studio training or Watson Machine Learning deployment is verified. For any future authorized deployment record the source revision, model checksum, runtime, sanitized configuration, dated readiness result and synthetic request outcome. Keep keys and private records out of logs.
