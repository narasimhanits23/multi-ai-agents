from agents.classifier_agent import ClassifierAgent
from agents.responder_agent import ResponderAgent
from tasks.classify_email_task import ClassifyEmailTask
from tasks.respond_to_email_task import RespondToEmailTask
import streamlit as st

def main():
    # Set up the Streamlit app layout
    st.set_page_config(page_title="Email Classifier", layout="centered")
    st.title("📧 Multi-Agent Email Classification App")
    st.write("This app classifies emails and generates responses for non-spam emails.")

    # Input section
    st.header("Step 1: Enter Email Content")
    email_input = st.text_area(
        "Paste the email content below:",
        placeholder="Type or paste the email content here...",
        height=200
    )

    # Classification and response section
    if st.button("Classify and Process Email"):
        if not email_input.strip():
            st.error("⚠️ Please enter valid email content before proceeding.")
        else:
            with st.spinner("Processing..."):
                # Initialize agents and tasks
                classifier = ClassifierAgent()
                classify_task = ClassifyEmailTask(email=email_input)
                # Perform classification and get agent details
                result = classify_task.execute(classifier, return_details=True)
                if isinstance(result, tuple):
                    classification, agent_details = result
                else:
                    classification, agent_details = result, None
                st.success(f"✅ Classification: {classification}")
                # Show agent reasoning if available
                if agent_details:
                    with st.expander("See agent reasoning and votes"):
                        for agent, details in agent_details.items():
                            st.write(f"**{agent}**: {details}")

                # Handle non-spam emails
                if classification.lower() != "spam":
                    responder = ResponderAgent()
                    respond_task = RespondToEmailTask(email=email_input, classification=classification)
                    response = respond_task.execute(responder)
                    st.info("📩 Response Generated:")
                    st.write(response)
                else:
                    st.warning("🚫 This email is classified as Spam. No response generated.")

    # Footer
    st.markdown("---")
    st.markdown("Developed with ❤️ using Streamlit and Multi-Agent Systems.")

if __name__ == "__main__":
    main()