from crewai import Agent

import re
from crewai import Agent

class ContextualAnalysisAgent(Agent):
    def analyze(self, email: str) -> dict:
        # Enhanced: Check for conversational tone, politeness, and suspicious context
        polite_words = ["hello", "regards", "thank you", "please", "dear", "sincerely", "best"]
        suspicious_phrases = ["act now", "limited time", "urgent", "winner", "congratulations", "click here"]
        score = 0
        for word in polite_words:
            if word in email.lower():
                score += 1
        for phrase in suspicious_phrases:
            if phrase in email.lower():
                score -= 1
        # Check for excessive exclamation/question marks
        if re.search(r'!{3,}|\?{3,}', email):
            score -= 1
        if score > 0:
            return {"contextual": "non-spam", "confidence": 0.8}
        elif score < 0:
            return {"contextual": "spam", "confidence": 0.8}
        else:
            return {"contextual": "uncertain", "confidence": 0.5}
