# Multi-Agent Email Classification Application

This project implements a multi-agent system for classifying and responding to emails using Streamlit for the user interface. The application utilizes two main agents: a classifier agent that categorizes emails and a responder agent that generates appropriate responses based on the classification.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue" alt="Python Version"/>
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platform"/>
  <img src="https://img.shields.io/badge/Agents-CrewAI%20%7C%20LLM%20%7C%20Custom-orange" alt="Agents"/>
</p>

<h1 align="center">📧 Multi-Agent Email Classification Crew</h1>
<p align="center"><b>AI-powered email triage and response—smarter, faster, and fully automated.</b></p>

---

## 📚 Table of Contents
- [🚀 Overview](#-overview)
- [✨ What Makes It Unique](#-what-makes-it-unique)
- [🛠 Features](#-features)
- [⚙️ Setup Instructions](#-setup-instructions)
- [💡 Usage](#-usage)
- [📄 License](#-license)

---

## 🚀 Overview
> Automate your email workflow with intelligent, agentic AI.

**Multi-Agent Email Classification Crew** leverages CrewAI to orchestrate specialized agents for classifying and responding to emails. With a modern Streamlit UI, this project enables you to triage, prioritize, and reply to emails in seconds—no manual sorting or drafting required.

---


## ✨ What Makes It Unique
- **Multi-Agent Collaboration:** Classifier and responder agents work together for seamless triage and reply
- **LLM-Powered:** Uses advanced language models for deep understanding and context-aware responses
- **Streamlit UI:** Clean, interactive web interface for real-time email management
- **Extensible:** Easily add new categories, response templates, or agent logic

---

## 🛠 Features
- 📥 Email classification: Important, Casual, Spam (customizable)
- ✉️ Automated, context-aware response generation
- 🖥️ Streamlit-powered web interface—no coding required
- 🔄 Modular agent/task architecture for easy extension
- 📊 Analytics-ready: export results for further analysis

---

## ⚙️ Setup Instructions
<details>
<summary>Click to expand setup instructions</summary>

1. **Clone the repository**
   ```bash
   git clone https://github.com/Dash10107/agentic-ai.git
   cd agentic-ai/multi-agent-email-classification
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python src/main.py
   ```
</details>

---

## 💡 Usage
- Open your browser and go to `http://localhost:8501`.
- Input or paste emails into the interface.
- The classifier agent will categorize each email.
- The responder agent will generate a suggested reply for each classified email.
- Review, copy, or export results as needed.
