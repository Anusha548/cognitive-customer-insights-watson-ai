"""Sentiment analysis: Local VADER by default. Watson requires explicit opt-in."""

import os
from functools import lru_cache
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


@lru_cache(maxsize=1)
def analyzer():
    return SentimentIntensityAnalyzer()


def analyze_sentiment(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        return {"provider": "none", "label": "not_provided", "score": None}

    api_key = os.getenv("IBM_WATSON_NLU_API_KEY")
    service_url = os.getenv("IBM_WATSON_NLU_URL")
    version = os.getenv("IBM_WATSON_NLU_VERSION", "2022-04-07")

    if os.getenv("SENTIMENT_PROVIDER", "local") == "watson":
        if not api_key or not service_url:
            return dict(
                provider="IBM Watson NLU",
                label="error",
                score=None,
                error="Incomplete configuration.",
            )
        try:
            from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
            from ibm_watson import NaturalLanguageUnderstandingV1
            from ibm_watson.natural_language_understanding_v1 import (
                Features,
                SentimentOptions,
            )

            authenticator = IAMAuthenticator(api_key)
            nlu = NaturalLanguageUnderstandingV1(
                version=version, authenticator=authenticator
            )
            nlu.set_service_url(service_url)
            result = nlu.analyze(
                text=text, features=Features(sentiment=SentimentOptions())
            ).get_result()
            sentiment = result.get("sentiment", {}).get("document", {})
            score = sentiment.get("score")
            label = sentiment.get("label", "unknown")
            return {"provider": "IBM Watson NLU", "label": label, "score": score}
        except Exception:
            return {
                "provider": "IBM Watson NLU",
                "label": "error",
                "score": None,
                "error": "Sentiment service unavailable.",
            }

    scores = analyzer().polarity_scores(text)
    value = scores["compound"]
    label = "positive" if value >= 0.05 else "negative" if value <= -0.05 else "neutral"
    return dict(
        provider="VADER · local",
        label=label,
        score=value,
        compound=value,
        positive=scores["pos"],
        neutral=scores["neu"],
        negative=scores["neg"],
    )
