from phi.agent import Agent
from phi.tools.sql import SQLTools
from phi.model.groq import Groq
from phi.storage.agent.sqlite import SqlAgentStorage
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables
load_dotenv('')

# Database connection
db_path = "sqlite:///example.db"
engine = create_engine(db_path)

# SQL tools for the agent
sql_tools = SQLTools(
    db_url=db_path,
)

# Storage for agent sessions
storage = SqlAgentStorage(
    table_name="agent_sessions",
    db_file="mydb.sqlite"
)

# Create the SQL agent
sql_agent = Agent(
    name="sql",
    description="Answers questions by querying an SQL database.",
    tools=[sql_tools],
    model=Groq(
        id="llama3-groq-70b-8192-tool-use-preview",  # Corrected model ID
        api_key=os.getenv("GROQ_API_KEY"),
    ),
    storage=storage
)

# Function to execute SQL queries
def execute_query(query):
    """Execute an SQL query and return the results."""
    try:
        with engine.connect() as connection:
            result = connection.execute(text(query))
            rows = result.fetchall()
            if not rows:
                return "The query executed successfully, but no results were returned."
            return f"Query Results:\n{rows}"
    except Exception as e:
        return f"Error executing query: {str(e)}"

# Function to explain SQL queries
def explain_query(query):
    """Explain the execution plan of an SQL query."""
    try:
        with engine.connect() as connection:
            explanation = connection.execute(text(f"EXPLAIN {query}")).fetchall()
            return f"The query execution plan is:\n{explanation}"
    except Exception as e:
        return f"Error explaining query: {str(e)}"

# Interactive query handling
def handle_query(query):
    """Handle user queries dynamically."""
    query = query.strip().lower()
    if query.startswith("explain"):
        # Extract the actual query to explain
        actual_query = query.replace("explain", "").strip()
        return explain_query(actual_query)
    else:
        return execute_query(query)

# Main function
if __name__ == "__main__":
    print("SQL Agent is ready to handle your queries.")
    while True:
        user_query = input("\nEnter your SQL query (or type 'exit' to quit): ")
        if user_query.lower() == "exit":
            print("Exiting SQL Agent. Goodbye!")
            break
        print("\nHandling User Query:")
        print(handle_query(user_query))