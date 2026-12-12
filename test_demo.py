import unittest
import os
import warnings
import threading
from unittest.mock import patch
from werkzeug.serving import make_server
from streamlit.testing.v1 import AppTest
from app import app, create_app
from sentiment import analyze_sentiment
from schema import ROOT

ROW = dict(
    age=30,
    income=50000,
    spending_score=50,
    website_visits=8,
    support_tickets=1,
    total_spend=12000,
)


class Demo(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_ready(self):
        self.assertEqual(self.client.get("/ready").status_code, 200)
        missing = create_app(ROOT / "absent.joblib").test_client()
        self.assertEqual(missing.get("/health").status_code, 200)
        self.assertEqual(missing.get("/ready").status_code, 503)
        self.assertEqual(missing.post("/predict", json=ROW).status_code, 503)

    def test_input(self):
        for change in [
            dict(age=True),
            dict(income="inf"),
            dict(income=float("inf")),
            dict(website_visits=1.5),
            dict(feedback="x" * 2001),
            dict(total_spend=-1),
        ]:
            self.assertEqual(
                self.client.post("/predict", json={**ROW, **change}).status_code, 400
            )

    def test_order(self):
        import json

        with warnings.catch_warnings(), patch(
            "app.joblib.load", side_effect=AssertionError
        ):
            warnings.simplefilter("error")

            def send(row):
                return self.client.post(
                    "/predict", data=json.dumps(row), content_type="application/json"
                ).get_json()

            a = send(ROW)
            self.assertEqual(a, send(dict(reversed(list(ROW.items())))))
            self.assertEqual(a["churn_prediction"], "withheld")
            self.assertEqual(a["sentiment"]["label"], "not_provided")

    @patch.dict(
        os.environ,
        SENTIMENT_PROVIDER="local",
        IBM_WATSON_NLU_API_KEY="",
        IBM_WATSON_NLU_URL="",
    )
    def test_local(self):
        self.assertEqual(analyze_sentiment("great")["label"], "positive")
        self.assertEqual(analyze_sentiment("Terrible service")["label"], "negative")

    def test_ui(self):
        server = make_server("127.0.0.1", 0, app)
        env = patch.dict(
            os.environ,
            SENTIMENT_PROVIDER="local",
            IBM_WATSON_NLU_API_KEY="",
            IBM_WATSON_NLU_URL="",
            DEMO_PORT=str(server.server_port),
        )
        env.start()
        self.addCleanup(env.stop)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            ui = AppTest.from_file(
                str(ROOT / "streamlit_app.py"), default_timeout=20
            ).run()
            ui.button[0].click().run()
            self.assertFalse(ui.exception or ui.error)
            self.assertEqual(len(ui.metric), 4)
            self.assertTrue(ui.warning)
            for name, priority, label in [
                ("Customer 1", "Higher", "Negative"),
                ("Customer 2", "Standard", "Positive"),
            ]:
                ui.sidebar.selectbox[0].select(name).run()
                ui.button[0].click().run()
                self.assertEqual([m.value for m in ui.metric][2:], [priority, label])
                self.assertFalse(ui.exception)
        finally:
            server.shutdown()
            server.server_close()

    @patch.dict(
        os.environ,
        SENTIMENT_PROVIDER="watson",
        IBM_WATSON_NLU_API_KEY="dummy",
        IBM_WATSON_NLU_URL="https://example.invalid",
    )
    def test_service(self):
        try:
            import ibm_watson
        except ImportError:
            self.assertEqual(analyze_sentiment("helpful")["label"], "error")
            if os.getenv("EXPECT_IBM"):
                self.fail("IBM SDK missing")
            return
        with patch.object(ibm_watson.NaturalLanguageUnderstandingV1, "analyze") as call:
            call.return_value.get_result.return_value = {
                "sentiment": {"document": {"label": "positive", "score": 0.7}}
            }
            self.assertEqual(analyze_sentiment("helpful")["score"], 0.7)
            call.side_effect = RuntimeError("private details")
            error = analyze_sentiment("helpful")
            self.assertEqual(error["label"], "error")
            self.assertNotIn("private details", str(error))


class Ranking(unittest.TestCase):
    def test_priorities(self):
        for visits, tickets, score, expected in [
            (2, 10, 20, "higher"),
            (30, 0, 95, "standard"),
        ]:
            row = dict(
                ROW,
                website_visits=visits,
                support_tickets=tickets,
                spending_score=score,
            )
            result = app.test_client().post("/predict", json=row).get_json()
            self.assertEqual(result["review_priority"], expected)
            self.assertEqual(result["churn_prediction"], "withheld")


class ReportTest(unittest.TestCase):
    def test_report(self):
        from customer_report import pdf, next_steps

        result = app.test_client().post("/predict", json=ROW).get_json()
        actions = next_steps(
            ROW, "negative", {"support_tickets": 1, "website_visits": 7}
        )
        self.assertIn("complaint", actions[0])
        self.assertTrue(
            pdf("Default", ROW, result, "Test", actions).startswith(b"%PDF")
        )
