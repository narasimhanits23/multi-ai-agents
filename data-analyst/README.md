<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue" alt="Python Version"/>
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License"/>
</p>

<h1 align="center">📊 Data Analyst Agents</h1>
<p align="center"><b>Automate your data analysis. Let AI do the heavy lifting.</b></p>

---

## 📚 Table of Contents
- [🚀 Overview](#-overview)
- [🏆 Key Achievements](#-key-achievements)
- [✨ What Makes It Unique](#-what-makes-it-unique)
- [🛠 Features](#-features)
- [⚙️ Setup](#-setup)
- [💡 Usage](#-usage)
- [📁 Folder Structure](#-folder-structure)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)

---

## 🚀 Overview
> Accelerate your data science workflow with intelligent, agentic automation.

**Data Analyst Agents** is a modular suite of AI-powered agents that automate exploratory data analysis (EDA), visualization, and reporting. Designed for data scientists, analysts, and business users, this toolkit lets you go from raw data to actionable insights in minutes—no manual coding required.

---

## 🏆 Key Achievements
- 📈 Automated EDA on  datasets in minutes
- 📊 Generated 50+ visualizations with a single command
- 🧠 Integrated with SQLite for seamless data access
- ⚡ Reduced manual analysis time by up to 80%

---

## ✨ What Makes It Unique
- **Multi-Agent Orchestration:** Specialized agents for EDA, plotting, SQL querying, and workflow management
- **Plug-and-Play:** Easily add or customize agents for your own analysis needs
- **Database Integration:** Works directly with SQLite databases and CSV files
- **Natural Language to SQL:** Query your data using plain English prompts
- **Automated Reporting:** Generate summary reports and visualizations with minimal input

---

## 🛠 Features
- 📊 Automated EDA and summary statistics
- 📈 Data visualization agent (bar, line, scatter, histograms, and more)
- 🤖 Orchestrator for multi-step analysis and workflow automation
- 🗄️ SQLite database and CSV integration
- 📝 Natural language to SQL conversion
- 📄 Exportable reports (Markdown, HTML, or PDF)
- 🔌 Modular agent architecture for easy extension

---

## ⚙️ Setup
<details>
<summary>Click to expand setup instructions</summary>

```bash
cd data-analyst/
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python playground.py
```
</details>

---

## 💡 Usage
- Place your data in the `data/` folder or use the provided sample databases.
- Run the orchestrator to perform EDA, visualization, and reporting.
- Use natural language prompts to generate SQL queries and custom plots.
- Export your analysis as Markdown, HTML, or PDF for sharing.

---

## 📁 Folder Structure
```
data-analyst/
├── agents/
│   ├── eda_agent.py           # EDA logic
│   ├── plot_agent.py          # Visualization logic
│   ├── sql_agent.py           # Natural language to SQL
│   └── orchestrator_agent.py  # Orchestration logic
├── data/
│   └── init_db.py             # Database setup
├── example.db, mydb.sqlite    # Sample databases
├── phi.json                   # Configurations
├── reports/                   # Generated reports
└── playground.py              # Main entry point
```
---
