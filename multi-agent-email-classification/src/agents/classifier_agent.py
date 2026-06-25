from agents.crew_agents.contextual_analysis_agent import ContextualAnalysisAgent
from agents.crew_agents.intent_detection_agent import IntentDetectionAgent
from agents.crew_agents.link_analysis_agent import LinkAnalysisAgent
from agents.crew_agents.consensus_agent import ConsensusAgent

class ClassifierAgent:
    def __init__(self):
        self.context_agent = ContextualAnalysisAgent(
            role="Contextual Analyst",
            goal="Understand the context and intent of the email to help determine if it is spam or not.",
            backstory="An expert in natural language understanding, skilled at reading between the lines and detecting subtle cues in email content."
        )
        self.intent_agent = IntentDetectionAgent(
            role="Intent Detector",
            goal="Detect the underlying intent of the email, such as promotional, informative, or malicious.",
            backstory="A specialist in intent recognition, able to discern the true purpose behind email messages."
        )
        self.link_agent = LinkAnalysisAgent(
            role="Link Analyst",
            goal="Analyze links in the email to identify suspicious or potentially harmful URLs.",
            backstory="A cybersecurity expert focused on identifying phishing and malicious links in emails."
        )
        self.consensus_agent = ConsensusAgent(
            role="Consensus Aggregator",
            goal="Aggregate the results from all agents and make a final spam/non-spam decision.",
            backstory="A decision-making agent that combines the expertise of all other agents to reach a reliable conclusion."
        )

    def classify(self, email: str) -> str:
        """
        CrewAI-based multi-agent classifier for spam detection.
        """
        context_result = self.context_agent.analyze(email)
        intent_result = self.intent_agent.analyze(email)
        link_result = self.link_agent.analyze(email)
        # Aggregate all agent results
        results = [context_result, intent_result, link_result]
        return self.consensus_agent.aggregate(results)