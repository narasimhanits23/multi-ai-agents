#classify_email_task.py

from agents.classifier_agent import ClassifierAgent

class ClassifyEmailTask:
    def __init__(self, email: str):
        self.email = email

    def execute(self, classifier_agent, return_details=False):
        """
        Execute the classification task using the provided agent.
        If return_details is True, return (classification, agent_details) for UI/debugging.
        """
        if hasattr(classifier_agent, 'classify_with_details') and return_details:
            return classifier_agent.classify_with_details(self.email)
        return classifier_agent.classify(self.email)