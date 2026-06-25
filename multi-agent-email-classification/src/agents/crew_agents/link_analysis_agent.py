from crewai import Agent
import re

class LinkAnalysisAgent(Agent):
    def analyze(self, email: str) -> dict:
        suspicious_domains = [".ru", ".cn", "bit.ly", "tinyurl", "scam", "phish", "freegift"]
        links = re.findall(r'https?://\S+|www\.\S+', email.lower())
        for link in links:
            for domain in suspicious_domains:
                if domain in link:
                    return {"links": "suspicious", "confidence": 0.9, "link": link}
        if links:
            return {"links": "present", "confidence": 0.7, "link": links[0]}
        return {"links": "clean", "confidence": 0.6}
