# Application changes

## [V7](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/commit/4f84c4db58b94a5c7e67e8e62dfdf95278a24aa6) · CSV import feedback

- Successful imports show the filename, local time, profile count and previous versus current totals for customers, higher priority, negative feedback and mean estimated CLTV.
- The dashboard compares validated values by customer ID. Reordered rows trigger the identical-data notice. Invalid imports preserve the active data.
- Sample downloads include the first 100 customers, the first 25 negative reviews and the complete 1,000-profile demo.
- The portfolio title and documentation clarify that the public dashboard uses local VADER. The optional Watson path belongs to the Python app.

## [V6](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/commit/32b74c17d91e775a8287e029bfc7d3b52320b49b) · Company dashboard

- Added a searchable directory of 1,000 synthetic profiles, segment and feedback charts, estimated lifetime value distribution, customer details and follow-up suggestions.
- Added local CSV import for up to 5,000 records within 5 MB. Filters update the dashboard and its CSV and PDF exports.
- Kept the individual profile workflow available under **Individual**.

## [V5 browser baseline](https://github.com/Anusha548/cognitive-customer-insights-watson-ai/tree/8fda896e5dca26a7d042989e0e634b19cb7a64a0)

Individual examples, profile comparison, VADER sentiment, review score explanations, simulation results and PDF reports use exported model parameters. V6 and V7 reuse these parameters. The separate [model evaluation](GAP_REPORT.md) documents the limitations of the simulated outcomes.
