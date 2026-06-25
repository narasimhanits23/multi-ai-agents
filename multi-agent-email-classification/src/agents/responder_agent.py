import re
import os

class ResponderAgent:
    def __init__(self):
        # Multiple templates for fallback
        self.templates = [
            "Thank you for your message regarding '{topic}'. We appreciate your communication and will respond as soon as possible.",
            "We have received your email about '{topic}'. Our team will review it and get back to you shortly.",
            "Thank you for reaching out. Your concern about '{topic}' is important to us. We will address it promptly."
        ]
        self.use_llm = bool(os.getenv("OPENAI_API_KEY"))

    def extract_topic(self, email: str) -> str:
        # Try to extract a topic from the first sentence or subject-like phrase
        first_sentence = re.split(r'[.!?\n]', email.strip())[0]
        # Remove common greetings
        greetings = ["hi", "hello", "dear", "greetings", "hey"]
        for greet in greetings:
            if first_sentence.lower().startswith(greet):
                first_sentence = first_sentence[len(greet):].strip(', .:')
        # Fallback if nothing meaningful
        return first_sentence if first_sentence else "your inquiry"

    def generate_response(self, email: str, classification: str) -> str:
        """
        Generate a more context-aware, polite, and relevant response for the given email.
        Uses OpenAI GPT if API key is set, otherwise falls back to template.
        """
        if classification.lower() == "non-spam":
            if self.use_llm:
                try:
                    import openai
                    openai.api_key = os.getenv("OPENAI_API_KEY")
                    prompt = (
                        "You are a helpful, professional assistant. "
                        "Write a polite, context-aware reply to the following email. "
                        "Do not repeat the sender's message, but acknowledge the topic and offer help if appropriate.\n\n"
                        f"Email: {email}\n\nReply:"
                    )
                    response = openai.ChatCompletion.create(
                        model="gpt-3.5-turbo",
                        messages=[{"role": "user", "content": prompt}],
                        max_tokens=120,
                        temperature=0.7
                    )
                    return response.choices[0].message['content'].strip()
                except Exception as e:
                    # Fallback to template if LLM fails
                    pass
            topic = self.extract_topic(email)
            import random
            template = random.choice(self.templates)
            return template.format(topic=topic)
        return "No response generated for spam emails."