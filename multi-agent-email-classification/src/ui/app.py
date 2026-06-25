import streamlit as st
from agents.classifier_agent import ClassifierAgent
from agents.responder_agent import ResponderAgent
from tasks.classify_email_task import ClassifyEmailTask
from tasks.respond_to_email_task import RespondToEmailTask

def run_app():
    st.title("📧 Multi-Agent Email Classification App")
    st.write("Classify emails and generate responses for non-spam emails.")

    email_input = st.text_area("Enter Email Content:", height=200)

    if st.button("Classify and Process"):
        if not email_input.strip():
            st.error("⚠️ Please enter valid email content.")
        else:
            with st.spinner("Processing..."):
                classifier = ClassifierAgent()
                classify_task = ClassifyEmailTask(email=email_input)
                classification = classify_task.execute(classifier)

                st.success(f"Classification: {classification}")

                if classification.lower() != "spam":
                    responder = ResponderAgent()
                    respond_task = RespondToEmailTask(email=email_input, classification=classification)
                    response = respond_task.execute(responder)
                    st.info("Response Generated:")
                    st.write(response)
                else:
                    st.warning("This email is classified as Spam. No response generated.")

if __name__ == "__main__":
    run_app()