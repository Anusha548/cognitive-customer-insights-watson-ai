# Evaluation and remaining gaps

## V7 scope

The [original reconstruction](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/tree/555892c94ca105c66a27f394c9f3594a15b99ad0) predates the public [V7 dashboard](https://anusha548.github.io/cognitive-customer-insights-watson-ai/). GitHub Pages serves the browser edition. Flask, Streamlit and the optional Watson adapter run separately. The [version history](CHANGELOG.md) distinguishes interface changes from model changes.

## P0 · Review quality

The three predictors were chosen with knowledge of the synthetic churn formula. Unweighted logistic regression uses standardized features and alpha 10. The cutoff is the 90th percentile of five-fold out-of-fold training scores (0.1223). A roughly 10% review budget is an illustrative assumption. The cutoff cannot guarantee a fixed queue size.

| Sample | TN | FP | FN | TP | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previously reviewed 120, v2 | 99 | 10 | 8 | 3 | 23.08% | 27.27% |
| New 12,000, v1 candidate | 0 | 10992 | 0 | 1008 | 8.40% | 100% |
| New 12,000, v2 priority | 9992 | 1000 | 828 | 180 | 15.25% | 17.86% |

New rows pool 20 independent seeds 3000–3019 from the same generator. The v1 candidate was withheld in the UI. Average precision rose from 0.1133 to 0.1206. Reviewing 1,180 profiles at random would yield about 99 positives in expectation. The new queue found 180, but 1,000 unnecessary reviews and 828 misses remain. No real customer validation or calibrated probability is claimed. Before outreach, obtain authorized time-indexed outcomes, agree on contact costs and evaluate on a later period.

Watson now uses SentimentOptions. SDK success and failure were mocked. Live authentication, scoring and service availability remain unverified.

## P1 · Reliability

Shared named features, numeric and text validation, sanitized service errors, startup caching, readiness checks and separate SDK dependencies are implemented. The [V7 Python checks](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/actions/runs/49002222558) passed across the Ubuntu and Windows matrix. The separate [browser checks](check_browser.py) exercise Chromium locally, including sample replacement and invalid imports. The 100-customer import was also confirmed manually on GitHub Pages.

The import receipt compares entire datasets. Counts change with sample selection and cannot establish a trend over time. Reimporting identical records clears filters and reports the match. The 25 negative comments are deliberately selected. VADER English sentiment can misread sarcasm or mixed languages. The sample comments were assigned independently of simulated customer behaviour.

Remaining work includes cross-browser and assistive technology testing, multilingual sentiment evaluation and checking field definitions against any authorized business dataset before interpreting scores.

## P2 · Interpretation and deployment

K-Means comparisons cover k=2–5 with seeds 42, 7 and 19. Three segments remain for continuity. Their silhouettes span .165–.168 and adjusted Rand agreement with seed 42 is .620–.636. Inspect profiles for medians and counts. IDs are unstable across fits. DBSCAN is exploratory only.

CLTV holdout RMSE was 3,738.20 versus 11,148.16 for a training-mean predictor. R² was .887. The target depends on the input spending formula. No real currency or future period exists. Before using historical data, specify currency, observation cutoff and forecast horizon, prevent future data leakage and evaluate on a later period.

No Watson Studio training or Watson Machine Learning deployment is verified. For any future authorized deployment record the source revision, model checksum, runtime, sanitized configuration, dated readiness result and synthetic request outcome. Keep keys and private records out of logs.
