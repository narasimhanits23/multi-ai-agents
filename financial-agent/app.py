from dotenv import load_dotenv

import streamlit as st
from phi.agent import Agent, RunResponse
from phi.model.groq import Groq
from phi.tools.yfinance import YFinanceTools
from phi.tools.duckduckgo import DuckDuckGo
from phi.utils.pprint import pprint_run_response
load_dotenv()
# =====================
# Agents
# =====================

finance_agent = Agent(
    name="Finance Researcher",
    role="Provides detailed stock and market insights.",
    model=Groq(id="llama-3.3-70b-versatile"),
    tools=[YFinanceTools(stock_price=True, analyst_recommendations=True, stock_fundamentals=True)],
    instructions=["Always include numbers, trends, and cite data sources."],
    show_tool_calls=True,
    markdown=True,
)

web_agent = Agent(
    name="Web Researcher",
    role="Fetches fresh news and information from the web.",
    model=Groq(id="llama-3.3-70b-versatile"),
    tools=[DuckDuckGo()],
    instructions=["Always summarize concisely, highlight key facts, and cite sources."],
    show_tool_calls=True,
    markdown=True,
)

quality_agent = Agent(
    name="Quality Enhancer",
    role="Improves clarity, depth, and formatting of responses.",
    model=Groq(id="llama-3.3-70b-versatile"),
    instructions=[
        "Rewrite responses to be more insightful, well-structured, and professional.",
        "Ensure tone is engaging and concise, with clear takeaways.",
        "Polish grammar, flow, and add context if missing."
    ],
    markdown=True,
)

coordinator = Agent(
    name="Coordinator",
    role="Routes queries to the best agent(s) and synthesizes results.",
    model=Groq(id="llama-3.3-70b-versatile"),
    team=[finance_agent, web_agent, quality_agent],
    instructions=[
        "1. Decide which agent(s) to call (finance, web, or both).",
        "2. If multiple agents are used, merge their insights.",
        "3. Always send the final merged response through the Quality Enhancer for polish.",
        "4. Provide sources and keep responses concise yet detailed."
    ],
    show_tool_calls=True,
    markdown=True,
)

# =====================
# Streamlit UI
# =====================

st.set_page_config(page_title="Agentic Research Assistant", page_icon="🤖", layout="wide")
st.title("🤖 Multi-Agent Research Assistant")
st.markdown("Chat with a **Finance Agent**, **Web Agent**, or let the **Coordinator** decide. All responses are polished by a Quality Enhancer.")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Sidebar settings
st.sidebar.header("⚙️ Settings")
mode = st.sidebar.radio("Select Agent Mode", ["Auto (Coordinator)", "Finance Only", "Web Only"])

# Chat display
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
if prompt := st.chat_input("Ask me anything about finance, news, or markets..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            if mode == "Finance Only":
                response = finance_agent.run(prompt)
            elif mode == "Web Only":
                response = web_agent.run(prompt)
            else:
                response = coordinator.run(prompt)

            final_text = response.content if isinstance(response, RunResponse) else str(response)
            st.markdown(final_text)
            st.session_state.messages.append({"role": "assistant", "content": final_text})
