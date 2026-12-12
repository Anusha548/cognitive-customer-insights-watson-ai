"""Shared, transparent suggestions and a local PDF with no raw comments."""

from io import BytesIO
from textwrap import wrap
from reportlab.pdfgen.canvas import Canvas


def next_steps(row, label, group, sentiment=None):
    first = {
        "negative": "Acknowledge the complaint and ask which issue is still unresolved.",
        "positive": "Thank the customer and ask what worked well.",
        "error": "Review feedback manually. The sentiment service was unavailable.",
        "not_provided": "No feedback supplied. Ask about the last customer interaction.",
    }.get(label, "Ask what would improve the next experience.")
    if (
        sentiment
        and min(sentiment.get("positive", 0), sentiment.get("negative", 0)) > 0
    ):
        first = "Mixed wording. Ask what worked well and which part needs attention."
    elif label == "negative" and row["support_tickets"] >= 3:
        first = "Acknowledge the complaint. Ask whether the most recent support case resolved it."
    elif label == "positive" and row["support_tickets"] == 0:
        first = "Thank the customer and invite optional feedback on what made the experience easy."
    tickets = row["support_tickets"]
    if tickets > group["support_tickets"]:
        second = f"Check for repeated issues across {tickets} tickets. The group median is {group['support_tickets']:g}."
    elif row["website_visits"] < group["website_visits"]:
        second = "Visits are below the group median. Ask about obstacles to using the website."
    else:
        second = "Keep the usual follow-up schedule unless a new issue arises."
    return [first, second]


def pdf(name, row, result, segment, actions):
    buf = BytesIO()
    c = Canvas(buf, pagesize=(595, 842), invariant=1)
    c.setTitle("Customer review | " + name)

    def line(y, text, size=12, color="#183954", bold=False, x=42):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, str(text))

    c.setFillColor("#102d47")
    c.rect(0, 704, 595, 138, fill=1, stroke=0)
    line(795, "COGNITIVE CUSTOMER INSIGHTS    /    SIMULATION", 11, "#7ee0ca", True)
    line(741, name + "  /  Review brief", 26, "#ffffff", True)
    for i, (title, value) in enumerate(
        [
            (
                "Estimated lifetime value",
                f"{result['estimated_cltv']:,.2f} synthetic units",
            ),
            ("Segment", segment),
            ("Review priority", result["review_priority"].title()),
            (
                "Score / cutoff",
                f"{result['churn_score']:.4f} / {result['threshold']:.4f}",
            ),
            ("Sentiment", result["sentiment"]["label"].replace("_", " ").title()),
            ("Source", result["sentiment"]["provider"]),
        ]
    ):
        line(663 - 29 * i, title)
        line(663 - 29 * i, value, 12, "#096e65", True, 260)
    line(460, "Submitted details", 17, bold=True)
    for i, k in enumerate(
        [
            "age",
            "income",
            "total_spend",
            "spending_score",
            "website_visits",
            "support_tickets",
        ]
    ):
        line(
            427 - 26 * (i // 2),
            f"{k.replace('_',' ').title()}   {row[k]:,}",
            x=42 + 260 * (i % 2),
        )
    line(325, "Suggested follow-up", 17, bold=True)
    for i, action in enumerate(actions):
        for j, t in enumerate(wrap(f"{i+1}.  {action}", 78)):
            line(293 - 55 * i - 18 * j, t)
    sentiment = result["sentiment"]
    if "compound" in sentiment:
        line(
            183,
            "VADER   |   Compound {compound:+.4f}    Positive {positive:.1%}    Neutral {neutral:.1%}    Negative {negative:.1%}".format(
                **sentiment
            ),
            10,
        )
    line(147, "Interpretation", 13, "#096e65", True)
    for i, t in enumerate(
        [
            "The score ranks simulated profiles for review. It is not a churn probability.",
            "Segment names reflect median spending. No currency or forecast period is defined.",
            "Suggestions follow rules. Feedback changes suggestions only. No outreach was sent.",
        ]
    ):
        line(122 - i * 17, t, 10)
    terms = result["explanation"]["terms"]
    line(
        54,
        "Model terms (log-odds)    "
        + "    ".join(
            t["feature"].replace("_", " ") + f" {t['effect']:+.3f}" for t in terms
        ),
        9,
    )
    c.save()
    return buf.getvalue()
