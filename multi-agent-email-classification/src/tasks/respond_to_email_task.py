class RespondToEmailTask:
    def __init__(self, email: str, classification: str):
        self.email = email
        self.classification = classification

    def execute(self, responder_agent) -> str:
        """
        Execute the response generation task using the provided agent.
        """
        return responder_agent.generate_response(self.email, self.classification)