# AI Crew for Landing Pages


<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python Version"/>
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platform"/>
  <img src="https://img.shields.io/badge/Agents-CrewAI%20%7C%20LLM%20%7C%20Custom-orange" alt="Agents"/>
</p>

<h1 align="center">🌐 Landing Page Crew</h1>
<p align="center"><b>AI-powered landing page generation from idea to launch, fully automated by intelligent agents.</b></p>

---

## 🚀 Overview
> Instantly turn your ideas into beautiful, production-ready landing pages—no manual coding or design required.

**Landing Page Crew** leverages CrewAI to orchestrate a team of specialized AI agents that expand your idea, select a template, and generate a fully customized landing page. From ideation to export, every step is automated, collaborative, and explainable.

---

## ✨ What Makes It Unique
- **Multi-Agent Collaboration:** Specialized agents for idea expansion, template selection, and content customization
- **Template-Driven:** Works with Tailwind UI templates for professional results
- **Flexible LLM Support:** Use GPT-4, GPT-3.5, or local models (Ollama)
- **Automated Workflow:** From prompt to downloadable ZIP in minutes
- **Extensible:** Easily adapt prompts, templates, and agent configs for your needs

---

## 🛠 Features
- 🌟 Generate landing pages from a single idea or prompt
- 🧩 Modular agent architecture for easy extension
- 🎨 Supports Tailwind UI templates (bring your own license)
- 📝 Customizable prompts and agent configs
- 📦 Export landing pages as ZIP for deployment
- 🤖 Works with OpenAI, Ollama, and other LLMs

---

## ⚙️ Setup & Installation
<details>
<summary>Click to expand setup instructions</summary>

1. **Clone the repository**  
   ```bash
   git clone https:/github.com/Dash10107/agentic-ai.git
   cd agentic-ai/landing_page_generator
   ```

2. **Configure Environment**  
   Copy `.env.example` to `.env` and set your API keys for [Browseless](https://www.browserless.io/), [Serper](https://serper.dev/), and [OpenAI](https://platform.openai.com/api-keys).

3. **Install Dependencies**  
   ```bash
   poetry install --no-root
   # or
   pip install -r requirements.txt
   ```

4. **Add Tailwind Templates**  
   Place your Tailwind UI template folders in `./templates`. (Templates are not included; see [Tailwind UI](https://tailwindui.com/templates) for licensing.)

5. **Run the Script**  
   ```bash
   poetry run python main.py
   # or
   python main.py
   ```
</details>

---

## 💡 Usage
- Run the script and input your idea when prompted.
- The agents will expand your idea, select a template, and generate a landing page.
- The output will be zipped as `workdir.zip` for easy download and deployment.



---

## 🤖 Using Different LLMs

- **GPT-4 (default):** No changes needed if you have access.
- **GPT-3.5:** Pass a `ChatOpenAI(model='gpt-3.5')` instance to your agent in `main.py`.
- **Ollama (local):** Use the `Ollama` model from LangChain and pass it to your agent for privacy and customization.

Example (in `main.py`):
```python
from langchain.chat_models import ChatOpenAI
llm = ChatOpenAI(model='gpt-3.5')
# Pass llm to your agent as the `llm` argument
```
