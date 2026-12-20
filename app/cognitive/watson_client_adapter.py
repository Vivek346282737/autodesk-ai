from app.cognitive.watson_client import WatsonCognitiveEngine

_engine = WatsonCognitiveEngine()

def analyze_text(text: str) -> dict:
    return _engine.analyze(text)
