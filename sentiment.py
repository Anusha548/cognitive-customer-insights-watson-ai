"""Sentiment analysis: IBM Watson NLU when credentials are configured, local demo fallback otherwise."""
import os

def analyze_sentiment(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        return {"provider": "none", "label": "not_provided", "score": None}

    api_key = os.getenv("IBM_WATSON_NLU_API_KEY")
    service_url = os.getenv("IBM_WATSON_NLU_URL")
    version = os.getenv("IBM_WATSON_NLU_VERSION", "2022-04-07")

    if api_key and service_url:
        try:
            from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
            from ibm_watson import NaturalLanguageUnderstandingV1
            from ibm_watson.natural_language_understanding_v1 import Features, Sentiment

            authenticator = IAMAuthenticator(api_key)
            nlu = NaturalLanguageUnderstandingV1(
                version=version, authenticator=authenticator
            )
            nlu.set_service_url(service_url)
            result = nlu.analyze(
                text=text, features=Features(sentiment=Sentiment())
            ).get_result()
            sentiment = result.get("sentiment", {}).get("document", {})
            score = sentiment.get("score")
            label = sentiment.get("label", "unknown")
            return {"provider": "IBM Watson NLU", "label": label, "score": score}
        except Exception as exc:
            return {
                "provider": "IBM Watson NLU",
                "label": "error",
                "score": None,
                "error": str(exc),
            }

    # Tiny transparent fallback for local testing only; not a trained NLP model.
    positive = {"good", "great", "love", "excellent", "helpful", "happy", "satisfied", "easy"}
    negative = {"bad", "poor", "hate", "terrible", "slow", "angry", "unhappy", "disappointed"}
    words = {w.strip(".,!?;:()[]{}").lower() for w in text.split()}
    pos, neg = len(words & positive), len(words & negative)
    score = (pos - neg) / max(pos + neg, 1)
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return {"provider": "local keyword demo (not Watson)", "label": label, "score": score}
