import os
import re
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class WatsonCognitiveEngine:
    def __init__(self):
        self.nlu_apikey = os.getenv("IBM_WATSON_NLU_APIKEY", "").strip()
        self.nlu_url = os.getenv("IBM_WATSON_NLU_URL", "").strip()
        self.nlu_client = None

        if self.nlu_apikey and self.nlu_url:
            try:
                from ibm_watson import NaturalLanguageUnderstandingV1
                from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
                authenticator = IAMAuthenticator(self.nlu_apikey)
                self.nlu_client = NaturalLanguageUnderstandingV1(
                    version="2022-04-07",
                    authenticator=authenticator
                )
                self.nlu_client.set_service_url(self.nlu_url)
            except Exception:
                self.nlu_client = None

    def analyze(self, text: str) -> Dict[str, Any]:
        lower = text.lower()
        sentiment = "neutral"
        entities: Dict[str, Any] = {}

        # Real IBM Watson NLU call when credentials are configured
        engine_used = "local-watson-compatible-engine"
        if self.nlu_client:
            try:
                from ibm_watson.natural_language_understanding_v1 import Features, SentimentOptions, KeywordsOptions
                resp = self.nlu_client.analyze(
                    text=text,
                    features=Features(
                        sentiment=SentimentOptions(),
                        keywords=KeywordsOptions(limit=5)
                    )
                ).get_result()
                sentiment = resp.get("sentiment", {}).get("document", {}).get("label", "neutral")
                entities["keywords"] = [k["text"] for k in resp.get("keywords", [])]
                engine_used = "ibm-watson-nlu-live"
            except Exception:
                engine_used = "local-fallback-after-watson-error"

        # Sentiment fallback
        if engine_used != "ibm-watson-nlu-live":
            if any(w in lower for w in ["urgent", "angry", "frustrated", "blocked", "extra", "wrong", "stuck", "asap", "issue", "kat gaye"]):
                sentiment = "negative"
            elif any(w in lower for w in ["thanks", "great", "please", "kindly", "help"]):
                sentiment = "positive"

        # Entity extraction
        for sys_name in ["sap", "vpn", "jira", "outlook", "github", "salesforce", "aws", "erp"]:
            if sys_name in lower:
                entities["system"] = sys_name.upper()
                break

        amount_match = re.search(r"(?:rs\.?|inr|₹|\$)\s?([\d,]+)", lower)
        if amount_match:
            entities["amount"] = amount_match.group(0).upper()

        inv_match = re.search(r"inv[-\s]?\d+", lower)
        if inv_match:
            entities["invoice_id"] = inv_match.group(0).upper().replace(" ", "-")

        # Intent & confidence classification
        if any(w in lower for w in ["unlock", "locked", "lock", "password", "reset", "login"]):
            intent, confidence = "account_unlock", 0.93
        elif any(w in lower for w in ["access", "vpn", "permission", "role", "grant", "onboard"]):
            intent, confidence = "access_request", 0.89
        elif any(w in lower for w in ["invoice", "billing", "refund", "overcharge", "dispute", "extra", "deduct", "kat gaye"]):
            intent, confidence = "invoice_dispute", 0.86
        else:
            intent, confidence = "unknown_inquiry", 0.45

        return {
            "intent": intent,
            "confidence": confidence,
            "sentiment": sentiment,
            "entities": entities,
            "engine": engine_used
        }

def analyze_text(text: str):
    return WatsonCognitiveEngine().analyze(text)

