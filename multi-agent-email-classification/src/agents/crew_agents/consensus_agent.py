from crewai import Agent

class ConsensusAgent(Agent):
    def aggregate(self, results: list) -> str:
        # Enhanced: Use confidence and handle uncertain/ambiguous results
        spam_score = 0
        non_spam_score = 0
        for result in results:
            if result.get("contextual") == "spam":
                spam_score += result.get("confidence", 0.7)
            elif result.get("contextual") == "non-spam":
                non_spam_score += result.get("confidence", 0.7)
            if result.get("intent") == "promotional" or result.get("intent") == "malicious":
                spam_score += result.get("confidence", 0.8)
            elif result.get("intent") == "informative":
                non_spam_score += result.get("confidence", 0.7)
            if result.get("links") == "suspicious":
                spam_score += result.get("confidence", 0.9)
            elif result.get("links") == "clean":
                non_spam_score += result.get("confidence", 0.6)
        # Decision threshold
        if spam_score > non_spam_score:
            return "Spam"
        elif non_spam_score > spam_score:
            return "Non-Spam"
        else:
            return "Uncertain"
