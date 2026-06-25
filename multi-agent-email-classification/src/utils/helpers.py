def preprocess_email(email: str) -> str:
    """
    Preprocess the email content (e.g., remove extra spaces, normalize text).
    """
    return email.strip()

def is_spam(email):
    spam_keywords = ['win', 'free', 'click here', 'subscribe', 'limited time']
    return any(keyword in email.lower() for keyword in spam_keywords)

def classify_importance(email):
    if is_spam(email):
        return 'Spam'
    elif 'urgent' in email.lower() or 'important' in email.lower():
        return 'Important'
    else:
        return 'Casual'