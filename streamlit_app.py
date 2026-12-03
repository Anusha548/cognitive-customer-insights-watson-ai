"""Streamlit front end for the Flask customer insights API."""
import requests
import streamlit as st

st.set_page_config(page_title="Cognitive Customer Insights", page_icon="🤖")
st.title("Cognitive Customer Insights with Watson AI")
st.caption("Educational demo interface. Predictions use synthetic demo data.")

with st.form("customer_form"):
    age = st.number_input("Age", min_value=18, max_value=100, value=30)
    income = st.number_input("Income", min_value=0.0, value=50000.0, step=1000.0)
    spending = st.slider("Spending score", 0, 100, 50)
    visits = st.number_input("Website visits", min_value=0, value=8, step=1)
    tickets = st.number_input("Support tickets", min_value=0, value=1, step=1)
    total_spend = st.number_input("Total spend", min_value=0.0, value=12000.0, step=500.0)
    feedback = st.text_area("Customer feedback (optional)")
    submitted = st.form_submit_button("Generate customer insights")

if submitted:
    payload = {
        "age": age, "income": income, "spending_score": spending,
        "website_visits": visits, "support_tickets": tickets,
        "total_spend": total_spend, "feedback": feedback
    }
    try:
        response = requests.post("http://127.0.0.1:5000/predict", json=payload, timeout=15)
        response.raise_for_status()
        result = response.json()
        st.subheader("Customer insights")
        st.metric("Customer segment", result["customer_segment"])
        st.write("**Churn prediction:**", result["churn_prediction"])
        st.write("**Churn probability:**", result["churn_probability"])
        st.write("**Estimated CLTV:**", result["estimated_cltv"])
        st.write("**Sentiment:**", result["sentiment"])
        st.caption(result["note"])
    except requests.RequestException as exc:
        st.error(f"Could not reach Flask API. Start it with `python app.py`. Details: {exc}")
