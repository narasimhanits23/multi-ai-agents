<p align="center">

  <img src="https://img.shields.io/badge/Python-3.10%2B-blue" alt="Python Version"/>
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License"/>
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey" alt="Platform"/>
  <img src="https://img.shields.io/badge/Agents-CrewAI%20%7C%20LLM%20%7C%20Custom-orange" alt="Agents"/>
</p>

<h1 align="center">🎮 Game Builder Crew</h1>
<p align="center"><b>AI-Powered Game Development. Build, test, and launch games with intelligent agents.</b></p>

---

## 📚 Table of Contents
- [🚀 Overview](#-overview)
- [✨ What Makes It Unique](#-what-makes-it-unique)
- [🛠 Features](#-features)
- [⚙️ Installation](#-installation)
- [🎯 Running the Application](#-running-the-application)
- [📄 License](#-license)

---

## 🚀 Overview
> Build Python games in minutes with a crew of AI agents—no manual coding required.

**Game Builder Crew** is a next-generation, AI-powered game development platform built on CrewAI. It orchestrates multiple specialized agents to design, code, test, and refine Python games through an automated, collaborative workflow. Whether you're a hobbyist, educator, or indie developer, you can go from idea to playable game faster than ever.

---


## ✨ What Makes It Unique
- **Multi-Agent Collaboration:** Senior Engineer, QA Engineer, and Chief QA Engineer agents work together for robust results
- **End-to-End Automation:** From concept to tested, ready-to-run code in minutes
- **Professional QA:** Automated syntax, structure, and runtime validation
- **Multiple Interfaces:** Use CLI, Web UI, or Python API as you prefer
- **Smart Templates:** Start from curated templates or generate from scratch
- **Enterprise-Grade Testing:** Comprehensive validation for every generated game

---

## 🛠 Features
- 🕹️ Generate Python games from templates or custom prompts
- 🧑‍💻 Automated code review, testing, and quality assurance
- 🌐 Web interface for visual game generation and management
- 🖥️ CLI for power users and automation
- 🧩 Modular, extensible agent and template system
- 📦 Export, share, and manage game templates easily
- 📊 Code quality metrics and analytics for every game

---

## ⚙️ Installation

### Quick Installation
```bash
python install.py
# Installs dependencies, sets up directories, and validates environment
```

### Manual Installation
```bash
poetry install
# or
pip install -r requirements.txt
cp .env.example .env  # Add your API keys to .env
```


## 🎯 Running the Application

### Command Line Interface
```bash
poetry run gbc generate --template example1_pacman
poetry run gbc generate --custom "Create a Tetris game"
poetry run gbc generate --output my_game.py
poetry run gbc generate --test
poetry run gbc list-templates
poetry run gbc test my_game.py
poetry run gbc train --iterations 10
poetry run gbc serve --port 8080
```

### Web Interface
```bash
poetry run gbc serve
# Access at http://localhost:5000
```

### Python API
```python
from game_builder_crew.crew import GameBuilderCrew
crew = GameBuilderCrew().crew()
result = crew.kickoff(inputs={'game': 'Create a Snake game'})
```

---



## 🧩 Project Architecture

- **CrewAI Orchestration:** Three specialized agents (Senior Engineer, QA Engineer, Chief QA Engineer) collaborate on game creation, review, and validation.
- **Testing Framework:** Automated syntax, import, structure, and runtime validation for every game.
- **Template System:** Smart templates with metadata, ratings, and advanced search.
- **Multiple Interfaces:** CLI, Web UI (Flask), and Python API for all user types.

---