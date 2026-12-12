# Cognitive Customer Insights — AI/ML Customer Analytics Platform

**[Open the dashboard](https://anusha548.github.io/cognitive-customer-insights-watson-ai/)** · [Local setup](SETUP.md) · [Model evaluation](evaluation.json) · [Limitations](GAP_REPORT.md)

Which customers should a support team review first? This dashboard brings spending patterns, support requests and English feedback together so a reviewer can explore a group, inspect one profile and decide what to follow up on.

I rebuilt this project from my AI/ML internship at Rooman Technologies using synthetic data. The public demo runs in your browser without an installation, account or API key.

![Company dashboard with 1,000 synthetic customers, review priorities, spending segments and feedback](examples/company.png)

[Company report for the 97 higher-priority profiles](examples/higher-priority.pdf) · [Individual report](docs/sample-review.pdf) · [Version history](CHANGELOG.md)

## Try a CSV import in one minute

1. Open **Company** and click **100 customers** to download a sample.
2. Click **Import CSV** and select the file. The receipt shows the filename, local time and changes across the full dataset. A successful import clears active filters.
3. Set **Review priority** to **Higher**. Select a customer ID to inspect the feedback and suggested follow-up. **Export CSV** and **PDF report** use the filtered selection.
4. Choose **Reset demo** to restore all 1,000 profiles.

### What should change?

| Dashboard measure | Full demo | 100-customer sample |
| --- | ---: | ---: |
| Customers | 1,000 | 100 |
| Higher review priority | 97 | 8 |
| Negative feedback | 406 | 47 |
| Mean estimated lifetime value (synthetic units) | 14,876 | 16,024 |

These figures describe the bundled samples. The 97 higher-priority profiles represent a review queue. Their actual churn outcomes are unknown.

**Why do the numbers sometimes stay the same?** The **Full demo** file contains the same 1,000 profiles loaded at startup. The dashboard detects matching records even when rows are reordered. For a different example, import **25 negative reviews**. This deliberately selected subset illustrates complaint handling.

## Use your own sample

Use fictional or de-identified data only. Save a comma-separated UTF-8 file with a header, up to 5,000 unique profiles and a maximum size of 5 MB.

```csv
customer_id,age,income,spending_score,website_visits,support_tickets,total_spend,feedback
DEMO-001,30,50000,50,8,1,12000,"Support was helpful, but delivery was slow."
```

- IDs must start with a letter or digit. Use up to 48 ASCII letters, digits, underscores or hyphens. IDs must be unique regardless of case.
- Age must be a whole number from 18 to 100. Visits and tickets must be whole numbers from 0 to 1,000,000.
- Spending scores range from 0 to 100. Income and total spend each range from 0 to 1 billion. Omit currency symbols and thousands separators.
- Only the feedback column is optional. The browser accepts up to 500 characters per comment.

The browser processes the file locally. Invalid imports preserve the previous dataset. Reloading or resetting clears imported data from the dashboard. Downloaded reports remain on your device.

## How the analysis works

| Question | Method | Interpretation |
| --- | --- | --- |
| Which customers behave similarly? | K-Means clustering on scaled features | Three groups named by median total spend. A single customer's spend can differ from the group median. |
| What is the estimated customer lifetime value (CLTV)? | Linear regression | A synthetic value estimate with no validated currency or forecast horizon. |
| Who should be reviewed first? | Logistic regression using visits, tickets and spending score | An experimental ranking. The app withholds individual churn predictions. |
| How does the feedback read? | Local VADER sentiment analysis | English wording informs rule-based suggestions. Changing feedback alone leaves the review score unchanged. |

Open **Individual**, submit **Customer 1** and **Customer 2**, then choose **Compare profiles → Review score**. Both examples spend 12,000 units. Compare their support tickets, visits and spending scores to understand why their rankings differ.

![Individual dashboard with the default customer profile, no feedback and standard review priority](docs/dashboard.png)

## How well did the review rule perform?

| Profiles | Purpose |
| --- | --- |
| 600 synthetic profiles | Model development, including 120 rows reviewed during development |
| 1,000 separate examples | Interactive company dashboard and downloadable subsets |
| 12,000 additional simulations | Evaluation of the review rule against simulated outcomes |

The rule flagged 1,180 profiles for review. Of those, 180 were simulated churners and 1,000 were false alarms. It missed 828 of the 1,008 simulated churners. **Precision was 15.25% and recall was 17.86%.** The low recall means most simulated churners went undetected. The score is unsuitable for automated retention decisions.

![Confusion matrix and evaluation metrics for simulated churn](docs/evaluation.png)

[Recorded metrics](evaluation.json) · [Evaluation notes and remaining gaps](GAP_REPORT.md)

## Browser and Python editions

The [browser edition](docs/index.html) uses exported model parameters and JavaScript VADER. To run it offline, open `docs/index.html` from a local copy and keep the files in `docs/` together. The company dashboard and bulk imports run entirely in the browser.

The Python edition trains the models with scikit-learn and serves individual reviews through Flask and Streamlit. **IBM Watson Natural Language Understanding is optional in Python only.** The adapter has been tested with mocked responses. Live Watson integration remains unverified. The public dashboard makes no IBM calls. Use fictional comments when testing the optional service.

## Quick start on Ubuntu or WSL

Use Python 3.12 with venv and curl installed. Run these commands from the repository root. No IBM account or API key is needed for the local demo.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r lock-linux.txt
bash start.sh
```

Open [the local dashboard](http://127.0.0.1:8505). The script trains the models, runs the tests and starts the API on port 5055. Keep the terminal open. For Windows or separate server processes, follow [SETUP.md](SETUP.md).

### Python workflow

```mermaid
flowchart TD
    A["600 synthetic profiles"] --> B["Train and evaluate models"]
    B --> C["Local model bundle"]
    B --> D["Evaluation metrics and segment medians"]
    C --> E["Flask prediction API"]
    D --> F["Streamlit dashboard"]
    F -->|Submit profile| E
    E -->|Score and explain| F
    E --> G{"Feedback provider"}
    G -->|Default| H["Local VADER"]
    G -->|Explicit opt-in| I["IBM Watson NLU"]
    F --> J["PDF review brief"]
```

## Flask API

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Check whether the process is running |
| `GET /ready` | Check model availability. Returns 503 if the bundle is unavailable |
| `POST /predict` | Submit a single JSON profile without a customer ID |

With the local API running, try this request from Ubuntu or WSL.

```bash
curl -sS http://127.0.0.1:5055/predict \
  -H 'Content-Type: application/json' \
  -d '{"age":30,"income":50000,"spending_score":50,"website_visits":8,"support_tickets":1,"total_spend":12000,"feedback":"Support was helpful"}'
```

The API accepts the same six numeric fields as the CSV and up to 2,000 characters of optional feedback. It rejects unknown fields. Invalid requests return 400, oversized requests return 413 and unavailable models return 503.

Use `review_priority` and `churn_score` in new clients. The experimental score replaces `churn_probability`. The API returns `churn_prediction` as `withheld`. Check `sentiment.label` for service errors even on HTTP 200.

The three `explanation.terms` describe contributions in log-odds relative to training means. Adding them to `explanation.intercept` and applying the logistic function reproduces the score before rounding. These contributions describe model associations. They do not establish causation.

[Sample individual report](docs/sample-review.pdf) · [Training code](train_models.py) · [API](app.py) · [Sentiment adapter](sentiment.py) · [Browser dependencies and licenses](docs/licenses.txt)


## Repository guide

| Task | Files |
| --- | --- |
| Change company filters, imports, comparisons or reports | [company.js](docs/company.js), [index.html](docs/index.html), [style.css](docs/style.css) |
| Review individual scoring and explanations | [infer.js](docs/infer.js), [ui.js](docs/ui.js) |
| Rebuild the synthetic sample and exported parameters | [export_browser.py](export_browser.py) |
| Verify the dashboard in Chromium | [check_browser.py](check_browser.py) and [test instructions](SETUP.md#browser-checks) |
| Review Python request validation and service tests | [schema.py](schema.py), [test_demo.py](test_demo.py), [additional tests](test_v5.py) |
| Check browser dependency licenses | [licenses.txt](docs/licenses.txt) |
