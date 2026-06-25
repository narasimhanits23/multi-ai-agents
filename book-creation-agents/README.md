# 📚 BookSmith: AI-Powered Book Creation Suite

Welcome to **BookSmith**, your all-in-one, agentic AI-powered platform for crafting professional-quality books—faster, smarter, and with more creative control than ever before. Built on [CrewAI](https://crewai.com), BookSmith orchestrates a team of specialized AI agents to research, outline, write, analyze, and export your book in multiple formats, all with robust quality assurance and a seamless user experience.

---

## ✨ Why BookSmith?

- **Multi-Agent Collaboration:** Specialized agents for research, outlining, writing, and quality assessment work in harmony.
- **Concurrent Chapter Writing:** Write multiple chapters in parallel for speed and scalability.
- **Professional Quality:** Built-in readability, coherence, and vocabulary analysis ensure your book meets the highest standards.
- **Multi-Format Export:** Instantly publish to PDF, EPUB, HTML, Markdown, or JSON.
- **Rich CLI & Interactive UX:** Beautiful terminal interface with real-time progress, interactive prompts, and book management tools.
- **Fully Customizable:** Tune agents, tasks, and performance to fit your workflow.

---

## 🚀 Key Features

- **Concurrent, Reliable Book Generation:** Parallel chapter writing with error handling, timeouts, and progress tracking.
- **Advanced Quality Metrics:** Automated readability, vocabulary diversity, consistency, and coherence analysis.
- **Multi-Format Publishing:** Export your book to PDF, EPUB, HTML, Markdown, or JSON with custom styling and metadata.
- **Interactive & Automated Modes:** Choose guided book creation or fully automated flows.
- **Configurable Agents & Tasks:** Easily customize agent roles, goals, and task definitions.
- **Book Management:** List, analyze, and manage your generated books from the CLI.
---

## ⚡ Quick Start

### 1. Installation

```bash
pip install crewai[tools]==0.130.0
pip install textstat textblob nltk reportlab ebooklib rich tqdm
# Or for all features:
pip install -e ".[quality,export,dev]"
```

### 2. Environment Setup

Create a `.env` file with your API keys:

```bash
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
```

### 3. Generate Your First Book

```bash
# Default flow
crewai flow kickoff

# Custom topic & goal
crewai flow kickoff --topic "AI Ethics" --goal "Educational guide"

# Interactive mode
crewai flow kickoff --interactive
```


**Ready to write your next book with AI?**  
Unleash your creativity and productivity with BookSmith—where every author has a team of expert AI assistants at their fingertips. Let's create the future of storytelling together!
