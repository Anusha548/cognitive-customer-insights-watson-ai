# Cognitive Customer Insights — AI/ML Customer Analytics Platform


**[Interactive demo on GitHub Pages](https://anusha548.github.io/cognitive-customer-insights-watson-ai/)** · [Download ZIP](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/archive/refs/heads/main.zip)

If Pages is unavailable, extract the ZIP and open `docs/index.html` in a browser. Keep the files in `docs/` together. No installation or IBM account is required.

## Try the V7 company dashboard

The demo opens with 1,000 synthetic profiles. Download **100 customers**, then choose **Import CSV** and select the downloaded file. The receipt shows the filename, local import time and changes in customer count, review priority, negative feedback and mean estimated lifetime value. Comparisons use all profiles before filtering.

- Try **25 negative reviews** to explore a deliberately selected group. Both smaller files are subsets of the demo.
- **Reset demo** restores all 1,000 profiles. Importing **Full demo** immediately afterwards shows an identical-data notice. Reordering rows alone does not change the dataset.
- Search by customer ID, filter by segment, sentiment or review priority and export the selection as CSV or PDF. **Individual** opens the editable examples.
- Use synthetic or de-identified UTF-8 CSV files up to 5 MB and 5,000 unique profiles. The browser accepts up to 500 characters of feedback per row. See **CSV format & privacy** for exact columns. Imports stay in the tab. Reload or reset to discard them. Invalid files leave the previous results in place.

## Models and IBM Watson

This educational reconstruction of my Rooman Technologies internship project uses the existing V5 model parameters. The 600 development profiles include the original 120 evaluation rows. The 1,000 dashboard examples are separate and have no observed churn outcomes. Review priority is experimental. CLTV uses synthetic units.

The public site uses local JavaScript VADER for English feedback. It makes no IBM calls. The separate Python application uses Streamlit, Flask and scikit-learn with local VADER by default. IBM Watson Natural Language Understanding is optional in Python. Only mocked Watson responses have been tested. Live integration and real-world performance remain unverified.

[Setup guide](SETUP.md) · [Sample PDF](docs/sample-review.pdf) · [Evaluation notes](GAP_REPORT.md)

![Dashboard with a mixed English comment, sentiment breakdown and three model contributions](docs/dashboard.png)

## Quick start on Ubuntu or WSL

Use Python 3.12 with venv and curl installed. Run these commands from the repository root. No IBM account or API key is needed for the local demo.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r lock-linux.txt
bash start.sh
```

Open [the local dashboard](http://127.0.0.1:8505). The script trains the models, runs the tests and starts the API on port 5055. Keep the terminal open. For Windows or separate server processes, follow [SETUP.md](SETUP.md).

Submit **Customer 1** and **Customer 2** in turn. Open **Compare profiles** and choose **Review score**. Both examples spend 12,000 units, but they have different ticket counts, visits and spending scores. Change only the feedback to see how the suggested follow-up changes while the review score stays fixed.

## How the components connect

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

## How useful is the review queue?

On 12,000 additional simulated profiles, the ranking flagged 1,180 for review. Of those, 180 were simulated churners. It missed 828 of the 1,008 churners overall. **Precision was 15.25% and recall was 17.86%.** The app withholds individual churn predictions. The review score is experimental and should not be interpreted as a probability.

![Evaluation showing false alarms, missed churners and model metrics](docs/evaluation.png)

[Run locally](SETUP.md) · [Evaluation and remaining gaps](GAP_REPORT.md) · [Recorded metrics](evaluation.json)

## Explore one customer

Start the two servers using the setup guide. Submit the default profile with “Support was helpful”. With IBM settings empty, VADER scores the English wording locally. Compare “good” with “not good”. A lone “slow” is neutral in this version. Use fictional feedback only.

| Component | What it does |
| --- | --- |
| train_models.py | Generates 600 profiles, compares models, saves the fitted bundle and evaluation JSON |
| schema.py | Defines the ordered features and request limits |
| app.py | Checks the bundle at startup and serves predictions from memory |
| sentiment.py | Skips blank feedback, uses offline VADER by default or calls Watson when configured |
| streamlit_app.py | Displays a K-Means ID, CLTV estimate, feedback and the churn warning |
| test_demo.py | Exercises the API, service handling and Streamlit form |

## HTTP contract

GET /health checks the process. GET /ready returns 503 until a valid bundle is loaded at startup. POST /predict accepts a JSON object such as

```json
{"age":30,"income":50000,"spending_score":50,"website_visits":8,"support_tickets":1,"total_spend":12000,"feedback":"Support was helpful"}
```

Age is an integer from 18 to 100. Scores range from 0 to 100. Visits and tickets are whole counts from 0 to 1,000,000. Income and total spend range from 0 to 1 billion. These are demo input limits. All six numbers must be finite. Feedback is optional text up to 2,000 characters. Unknown fields are rejected.

Expect customer_segment, estimated_cltv, churn_prediction, churn_score, threshold, sentiment and note. **Client migration** — churn_score replaces churn_probability and review_priority is higher or standard. Handle the withheld label. Check sentiment.label for error even on HTTP 200. Invalid data returns 400, oversized requests 413 and unavailable models 503.

This project contains synthetic examples and local models. No business impact, original production source or hosted Watson endpoint is established.

## Reading the new panels

[VADER](https://github.com/cjhutto/vaderSentiment) is a rule-based English sentiment analyzer. Its lexicon is bundled with the installed package. Compound scores at or above +0.05 are positive and at or below −0.05 are negative. Intermediate scores are neutral. Blank feedback skips analysis. Positive, neutral and negative shares are rounded text proportions. They do not express certainty. Mixed wording prompts a clarification when both positive and negative shares are present. Sarcasm and non-English feedback may be unreliable.

The API returns explanation.intercept and three explanation.terms. Each effect equals the fitted coefficient multiplied by the standardized input. Summing these effects and the intercept gives the logit. Applying the sigmoid reproduces the review score before display rounding. The customer's value is compared with the training mean, with other inputs held fixed. This explains model behavior, not causal effects. Feedback cannot change this ranking.

The PDF omits raw feedback. No customer outreach occurs. The optional IBM adapter requires explicit selection and has only been tested with mocks. The local and IBM scores should not be compared as interchangeable scales.
