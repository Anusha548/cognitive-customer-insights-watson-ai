import os, math, unittest
from unittest.mock import patch
from app import app
from test_demo import ROW
from sentiment import analyze_sentiment
from customer_report import next_steps


@patch.dict(os.environ, SENTIMENT_PROVIDER="local")
class LocalAnalysis(unittest.TestCase):
    def test_language(self):
        for text, label in [
            ("good", "positive"),
            ("not good", "negative"),
            ("slow", "neutral"),
            ("", "not_provided"),
        ]:
            result = analyze_sentiment(text)
            self.assertEqual(result["label"], label)
            if text:
                self.assertAlmostEqual(
                    sum(result[k] for k in ("positive", "neutral", "negative")),
                    1,
                    delta=0.002,
                )

    def test_mixed(self):
        sent = analyze_sentiment("Great service but terrible delivery")
        self.assertIn(
            "Mixed",
            next_steps(
                ROW, sent["label"], dict(support_tickets=1, website_visits=7), sent
            )[0],
        )

    def test_decomposition(self):
        client = app.test_client()
        for visits, tickets in [(2, 10), (30, 0), (8, 1)]:
            data = dict(ROW, website_visits=visits, support_tickets=tickets)
            a, b = [
                client.post("/predict", json=dict(data, feedback=t)).get_json()
                for t in ("good", "not good")
            ]
            self.assertNotEqual(
                a.pop("sentiment")["label"], b.pop("sentiment")["label"]
            )
            self.assertEqual(a, b)
            e = a["explanation"]
            logit = e["intercept"] + sum(t["effect"] for t in e["terms"])
            self.assertEqual(round(1 / (1 + math.exp(-logit)), 4), a["churn_score"])

    def test_no_automatic_ibm(self):
        with patch.dict(
            os.environ,
            IBM_WATSON_NLU_API_KEY="unused",
            IBM_WATSON_NLU_URL="https://example.invalid",
        ), patch("socket.socket.connect", side_effect=AssertionError):
            self.assertEqual(analyze_sentiment("great")["provider"], "VADER · local")
