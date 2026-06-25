from crewai import Agent

class IntentDetectionAgent(Agent):
    def analyze(self, email: str) -> dict:
        promo_words = ["buy", "offer", "discount", "win", "free", "prize", "deal", "limited", "save", "order now"]
        malicious_words = ["password", "account", "verify", "login", "bank", "urgent", "security"]
        informative_words = ["update", "schedule", "meeting", "project", "report", "information", "reminder"]
        email_lower = email.lower()
        if any(word in email_lower for word in promo_words):
            return {"intent": "promotional", "confidence": 0.85}
        if any(word in email_lower for word in malicious_words):
            return {"intent": "malicious", "confidence": 0.85}
        if any(word in email_lower for word in informative_words):
            return {"intent": "informative", "confidence": 0.8}
        return {"intent": "uncertain", "confidence": 0.5}
