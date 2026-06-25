from phi.agent import Agent
from agents.eda_agent import eda_agent
from agents.plot_agent import plot_agent
from agents.sql_agent import sql_agent
from utils.csv_loader import load_csv_to_tools

# Load the CSV file using the utility
csv_tools = load_csv_to_tools("sample.csv")

# Define the orchestrator agent
orchestrator_agent = Agent(
    name="orchestrator",
    description="Routes data questions to the correct agent (EDA, plotting, or SQL).",
    team=[eda_agent, plot_agent, sql_agent],
    tools=[csv_tools],
    show_tool_calls=True,
    markdown=True,
    system_message="""
    You are an orchestrator agent. Your job is to route queries to the appropriate agent:
    - Use the EDA agent for data analysis tasks (e.g., summary statistics, missing value analysis, correlations).
    - Use the Plot agent for visualization tasks (e.g., scatter plots, bar charts, histograms, heatmaps).
    - Use the SQL agent for database queries (e.g., SELECT statements, query explanations).
    If a query requires multiple agents, coordinate their responses and provide a combined answer.
    Be as accurate and detailed as possible in your responses.
    Handle errors gracefully and provide suggestions for corrections if needed.
    """
)

# Function to route queries dynamically
def route_query(query):
    """Route the query to the appropriate agent and return the response."""
    query = query.lower()
    try:
        if any(keyword in query for keyword in ["summary", "missing", "correlation", "distribution"]):
            # Route to EDA agent
            return eda_agent.run(query)
        elif any(keyword in query for keyword in ["scatter", "bar", "histogram", "heatmap", "plot"]):
            # Route to Plot agent
            return plot_agent.run(query)
        elif any(keyword in query for keyword in ["select", "explain", "sql", "query"]):
            # Route to SQL agent
            return sql_agent.run(query)
        else:
            return "I'm sorry, I couldn't determine the appropriate agent for your query. Please provide more details."
    except Exception as e:
        return f"An error occurred while processing your query: {str(e)}"

# Main function
if __name__ == "__main__":
    print("Orchestrator Agent is ready to handle your queries.")
    while True:
        user_query = input("\nEnter your query (or type 'exit' to quit): ")
        if user_query.lower() == "exit":
            print("Exiting Orchestrator Agent. Goodbye!")
            break
        print("\nRouting Query:")
        print(route_query(user_query))