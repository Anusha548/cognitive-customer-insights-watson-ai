"""Interactive review of synthetic customer profiles."""

import json
import os
import altair as alt
import pandas as pd
import requests
import streamlit as st
from schema import ROOT
from html import escape
from customer_report import next_steps, pdf

st.set_page_config(
    page_title="Insights | Customer review", layout="wide", page_icon="◈"
)
st.html(
    """<style>
.block-container{padding-top:3.8rem;max-width:1470px}
[data-testid=stSidebar]{background:#fff;border-right:1px solid #dbe4ed}
[data-testid=stSidebar] [data-testid=stSidebarUserContent]{padding:1rem 1.2rem}
[data-testid=stSidebar] [data-testid=stForm]{border:0;padding:0}
[data-testid=stSidebar] [data-testid=stVerticalBlock]{gap:.65rem}
[data-testid=stVerticalBlockBorderWrapper],[data-testid=stLayoutWrapper] > div[style*="border: 1px"]{background:white}
[data-testid=stMetric]{background:white;border:1px solid #dae3eb;border-radius:15px;padding:14px 16px;border-top:3px solid #179782}
[data-testid=stMetricValue]{font-size:clamp(19px,2vw,29px);letter-spacing:-.7px}
.banner{background:repeating-radial-gradient(circle at 93% 135%,transparent 0 15px,#ffffff10 16px 17px),linear-gradient(112deg,#102947 40%,#086961);color:white;padding:18px 26px;border-radius:18px}
.eyebrow,.brand{font-size:11px;letter-spacing:2px;font-weight:750;color:#89ecd5}
.brand{color:#086f66;font-size:13px}
.banner h1{margin:0!important;padding:6px 0!important;color:white;letter-spacing:-1.2px;font-size:clamp(24px,3vw,34px)}
.banner span{color:#deeff1;font-size:14px}
.step{display:flex;gap:14px;align-items:flex-start;margin:10px 0 16px;line-height:1.5}
.step b{color:#087166;background:#d9f2ee;border-radius:8px;padding:3px 8px;font-size:13px}
.track{height:12px;border-radius:9px;margin:15px 0;background:#dfe7ee;position:relative}
.track div{height:100%;background:#0b8779;border-radius:9px}
.track i{position:absolute;top:-5px;width:3px;height:22px;background:#172b48}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.grid div{border-radius:10px;padding:14px;font-size:14px}
.grid strong{display:block;font-size:25px}
</style>
<section class="banner"><div class="eyebrow">COGNITIVE CUSTOMER INSIGHTS &nbsp; / &nbsp; WATSON AI</div>
<h1>Customer review</h1><span>600 synthetic profiles &nbsp; · &nbsp; 3 spending segments &nbsp; · &nbsp; Simulation</span></section>"""
)
evaluation = json.loads((ROOT / "evaluation.json").read_text())
profiles = evaluation["profiles"]
names = dict(
    zip(
        sorted(profiles, key=lambda i: profiles[i]["total_spend"]),
        ["Lower spend", "Mid spend", "Higher spend"],
    )
)
samples = {
    "Default": (50, 8, 1, ""),
    "Customer 1": (20, 2, 10, "Terrible service"),
    "Customer 2": (95, 30, 0, "Excellent service"),
}
with st.sidebar:
    st.html('<div class="brand">◈ &nbsp; INSIGHTS &nbsp; / &nbsp; 05</div>')
    st.subheader("Customer details")
    preset = st.selectbox("Load an example", list(samples))
    spending, visits, tickets, feedback = samples[preset]
    with st.form(preset, border=False):
        payload = dict(
            age=st.number_input("Age", 18, 100, 30),
            income=st.number_input("Income", 0.0, 1e9, 50000.0),
            total_spend=st.number_input("Total spend", 0.0, 1e9, 12000.0),
            spending_score=st.slider("Spending score", 0, 100, spending),
            website_visits=st.number_input("Website visits", 0, 1000000, visits),
            support_tickets=st.number_input("Support tickets", 0, 1000000, tickets),
            feedback=st.text_area("Fictional feedback", feedback, max_chars=2000),
        )
        st.caption("Local VADER by default. Watson mode sends comments to IBM.")
        submit = st.form_submit_button(
            "Generate customer insights", type="primary", width="stretch"
        )
if submit or ("loaded" not in st.session_state and preset == "Default"):
    st.session_state.loaded = True
    st.session_state.pop("last", None)
    try:
        response = requests.post(
            f"http://127.0.0.1:{int(os.getenv('DEMO_PORT',5000))}/predict",
            json=payload,
            timeout=15,
        )
        if response.ok:
            st.session_state.last = (
                preset,
                dict(payload, feedback=""),
                response.json(),
            )
        else:
            st.error(
                response.json()["error"]
                if response.status_code == 400
                else "Check model readiness and restart Flask."
            )
    except requests.RequestException:
        st.error("API unavailable. Check the Flask terminal and port.")
history = st.session_state.setdefault("history", {})
last = st.session_state.get("last")
if last and last[0] == preset:
    history[preset] = (dict(last[1], feedback=""), last[2])
if preset in history:
    row, r = history[preset]
    key = str(r["customer_segment"])
    group = profiles[key]
    sent = r["sentiment"]
    label = sent["label"]
    actions = next_steps(row, label, group, sent)
    left, right = st.columns([3, 1])
    left.caption(f"{preset} · Last submitted values. Submit again to apply edits.")
    right.download_button(
        "Download PDF",
        pdf(preset, row, r, names[key], actions),
        file_name=preset.replace(" ", "-") + "-review.pdf",
        mime="application/pdf",
        width="stretch",
    )
    a, b, c, d = st.columns(4)
    a.metric("CLTV · synthetic units", f"{r['estimated_cltv']:,.2f}")
    b.metric(f"Segment {key}", names[key])
    c.metric("Review priority", r["review_priority"].title())
    d.metric("Sentiment", label.replace("_", " ").title())
else:
    st.info("Submit this example in Customer details to add it to the comparison.")
overview, compare, quality = st.tabs(
    ["Customer insights", "Compare profiles", "Model evaluation"]
)
fields = {
    "Total spend": "total_spend",
    "Spending score": "spending_score",
    "Website visits": "website_visits",
    "Support tickets": "support_tickets",
    "Income": "income",
}


def bars(values):
    frame = pd.DataFrame(values, columns=["Profile", "Value", "Source"])
    chart = (
        alt.Chart(frame)
        .mark_bar(size=17, cornerRadiusEnd=5)
        .encode(
            y=alt.Y("Profile:N", sort=None, title=None, axis=alt.Axis(labelLimit=150)),
            x=alt.X("Value:Q", title=None),
            color=alt.Color(
                "Source:N",
                scale=alt.Scale(
                    domain=["Customer", "Median"], range=["#078473", "#446397"]
                ),
                legend=None,
            ),
            tooltip=["Profile", "Value", "Source"],
        )
        .properties(height=36 * len(values))
    )
    st.altair_chart(chart, width="stretch")


with overview:
    if preset in history:
        a, b = st.columns([1.16, 1])
        with a.container(border=True):
            st.subheader("Suggested follow-up")
            for n, t in enumerate(actions, 1):
                st.html(f'<div class="step"><b>0{n}</b>{escape(t)}</div>')
            st.caption("Rule-based suggestions · " + sent["provider"])
            if label == "error":
                st.error("Watson unavailable. Check local configuration.")
        with b.container(border=True):
            st.subheader("Review score")
            score, threshold = r["churn_score"], r["threshold"]
            st.write(f"**{score:.4f}**  ·  Cutoff {threshold:.4f}")
            st.html(
                f'<div class="track"><div style="width:{100*score}%"></div><i style="left:{100*threshold}%"></i></div>'
            )
            st.warning(
                "Experimental ranking only. This score is not a churn probability."
            )
        with st.container(border=True):
            st.subheader("Feedback analysis")
            if "compound" in sent:
                st.write(
                    f"**{label.title()}** · Compound {sent['compound']:+.4f} · English · VADER"
                )
                parts = [
                    ("positive", "#09786b"),
                    ("neutral", "#9aaec6"),
                    ("negative", "#c25743"),
                ]
                st.html(
                    '<div style="display:flex;height:16px;overflow:hidden;border-radius:8px">'
                    + "".join(
                        f'<div style="background:{color};width:{sent[k]*100}%"></div>'
                        for k, color in parts
                    )
                    + "</div>"
                )
                st.html(
                    '<div style="display:flex;gap:18px;flex-wrap:wrap">'
                    + "".join(
                        f'<span><b style="color:{color}">●</b> {k.title()} {sent[k]:.1%}</span>'
                        for k, color in parts
                    )
                    + "</div>"
                )
                st.caption(
                    "The compound score ranges from −1 to +1. The three shares describe wording, not confidence. Sarcasm and mixed languages can be misread."
                )
            elif label == "not_provided":
                st.write(
                    "Enter an English comment in the sidebar to see its sentiment breakdown."
                )
            elif label != "error":
                st.write("IBM Watson NLU · Document sentiment", label, sent["score"])
        with st.container(border=True):
            st.subheader("What shaped the review score?")
            terms = sorted(
                r["explanation"]["terms"], key=lambda t: abs(t["effect"]), reverse=True
            )
            for term in terms:
                k = term["feature"]
                direction = (
                    "raises"
                    if term["effect"] > 0
                    else "lowers" if term["effect"] < 0 else "does not change"
                )
                st.write(
                    f"**{k.replace('_',' ').title()} · {row[k]:g}** vs training mean {term['mean']:.2f} · {direction} the score ({term['effect']:+.3f})"
                )
            st.caption(
                f"Effects are in log-odds. Add them to the intercept ({r['explanation']['intercept']:+.3f}) before applying the logistic function. These are model associations, not causes. Sentiment is excluded."
            )
        with st.container(border=True):
            st.subheader("Segment comparison")
            field = fields[st.selectbox("Compare with group medians", list(fields))]
            bars(
                [(preset, row[field], "Customer")]
                + [(names[k], profiles[k][field], "Median") for k in names]
            )
            st.caption(
                "Names rank groups by median total spend. Feedback affects follow-up suggestions only."
            )
with compare:
    st.subheader("Submitted profiles")
    st.caption(
        "Submit Customer 1 and Customer 2 in the sidebar. Each submission replaces that example in this session."
    )
    if history:
        metric = st.selectbox(
            "Choose a measure", [*fields, "Estimated CLTV", "Review score"]
        )
        bars(
            [
                (
                    n,
                    (
                        x[fields[metric]]
                        if metric in fields
                        else y[
                            (
                                "estimated_cltv"
                                if metric == "Estimated CLTV"
                                else "churn_score"
                            )
                        ]
                    ),
                    "Customer",
                )
                for n, (x, y) in history.items()
            ]
        )
        st.dataframe(
            pd.DataFrame(
                [
                    dict(
                        Profile=n,
                        Segment=names[str(y["customer_segment"])],
                        CLTV=y["estimated_cltv"],
                        Score=y["churn_score"],
                        Priority=y["review_priority"],
                        Sentiment=y["sentiment"]["label"],
                    )
                    for n, (x, y) in history.items()
                ]
            ),
            hide_index=True,
        )
with quality:
    st.subheader("Churn review performance")
    dataset = st.selectbox(
        "Evaluation set",
        [
            "12,000 new simulations",
            "120 previously reviewed profiles",
            "600 earlier simulations",
        ],
    )
    stats = evaluation["churn"][
        {
            "12,000 new simulations": "new_simulations",
            "120 previously reviewed profiles": "reviewed_split",
            "600 earlier simulations": "prior_simulation",
        }[dataset]
    ]
    model = st.radio(
        "Decision rule",
        ["Current priority", "Previous candidate", "Majority baseline"],
        horizontal=True,
    )
    m = stats[
        {
            "Current priority": "selected",
            "Previous candidate": "previous",
            "Majority baseline": "majority",
        }[model]
    ]
    (tn, fp), (fn, tp) = m["matrix"]
    a, b = st.columns(2)
    with a.container(border=True):
        st.write("**Confusion matrix · simulated outcomes**")
        st.html(
            '<div class="grid">'
            + "".join(
                f'<div style="background:{color}">{k}<strong>{v:,}</strong></div>'
                for k, v, color in [
                    ("Correctly skipped", tn, "#d7f1eb"),
                    ("False alarms", fp, "#ffebd8"),
                    ("Missed churners", fn, "#ffebd8"),
                    ("Churners flagged", tp, "#d7f1eb"),
                ]
            )
            + "</div>"
        )
    with b.container(border=True):
        for f in ["precision", "recall", "f1", "average_precision"]:
            st.progress(
                float(m[f]), text=f"{f.replace('_',' ').title()}  ·  {m[f]:.2%}"
            )
    st.write(
        f"Flagged **{tp+fp:,}** profiles for review and identified **{tp:,} of {tp+fn:,}** simulated churners."
    )
    st.caption(
        "Precision is recorded as zero if no profiles are flagged. The earlier 120 rows were reviewed during development. No live customer outcomes were evaluated."
    )
