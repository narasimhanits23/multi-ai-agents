from agents.eda_agent import eda_agent
from agents.plot_agent import plot_agent
from agents.sql_agent import sql_agent
from dotenv import load_dotenv
import os
import pandas as pd
from agents.eda_agent import perform_correlation_analysis

load_dotenv('.env')  # Load environment variables from .env file
# Load data

# EDA Agent
print("\n🧪 EDA Agent Test")
response = eda_agent.run("Describe the columns and missing values in the dataset")
print(response.message)

# Plot Agent
print("\n📊 Plot Agent Test")
response = plot_agent.run("Plot a histogram of the 'age' column")
print(response.message)

# SQL Agent
print("\n🛢️ SQL Agent Test")
response = sql_agent.run("What is the average salary per department?")
print(response.message)

def test_eda_agent_correlation():
    df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
    result = perform_correlation_analysis(df)
    assert "correlation matrix" in result

