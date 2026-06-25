from phi.agent import Agent
from phi.model.groq import Groq
import os
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create the agent with Groq
eda_agent = Agent(
    name="eda",
    description="Performs Exploratory Data Analysis (EDA) on a DataFrame described in text.",
    model=Groq(
        id="llama3-70b-8192",  # ✅ Use correct ID for Groq
        api_key=os.getenv("GROQ_API_KEY"),
    )
)

# Truncate DataFrame for large datasets
def truncate_dataframe(df, max_rows=10):
    """Truncate large DataFrames to avoid overwhelming the agent."""
    if len(df) > max_rows:
        return df.head(max_rows).to_string(index=False) + "\n... (truncated)"
    return df.to_string(index=False)

# Define EDA functions
def perform_summary_statistics(df):
    """Generate summary statistics for the DataFrame."""
    return f"Summary statistics:\n{df.describe()}"

def perform_missing_value_analysis(df):
    """Analyze missing values in the DataFrame."""
    missing_values = df.isnull().sum()
    return f"Missing value analysis:\n{missing_values}"

def perform_distribution_analysis(df):
    """Analyze the distribution of numerical columns."""
    distributions = {col: df[col].value_counts().to_dict() for col in df.select_dtypes(include=['number']).columns}
    return f"Distribution analysis:\n{distributions}"

def perform_correlation_analysis(df):
    """Generate a correlation matrix for numerical columns."""
    # Select only numeric columns
    numeric_df = df.select_dtypes(include=['number'])
    if numeric_df.empty:
        return "The DataFrame does not contain any numeric columns for correlation analysis."
    correlation_matrix = numeric_df.corr()
    return f"The correlation matrix is:\n{correlation_matrix}"

# Enhanced query handling
def handle_query(query, df):
    """Interpret the query and perform the appropriate EDA task."""
    query = query.lower()
    try:
        if "summary" in query:
            return perform_summary_statistics(df)
        elif "missing" in query:
            return perform_missing_value_analysis(df)
        elif "distribution" in query:
            return perform_distribution_analysis(df)
        elif "correlation" in query:
            return perform_correlation_analysis(df)
        else:
            return "I'm sorry, I couldn't understand your query. Please specify what kind of EDA you need."
    except Exception as e:
        return f"An error occurred while processing your query: {str(e)}"

# Run the agent
if __name__ == "__main__":
    # Load data dynamically (e.g., from a CSV file)
    data_file = os.getenv("DATA_FILE", "sample.csv")  # Default to 'sample.csv' if not specified
    try:
        df = pd.read_csv(data_file)
    except Exception as e:
        print(f"Error loading data: {str(e)}")
        exit(1)

    # Format the DataFrame for the agent
    data_text = truncate_dataframe(df)

    # Generate the agent's prompt
    prompt = f"""
    Here is a DataFrame:\n\n{data_text}\n\n
    You are an expert data analyst. Perform Exploratory Data Analysis (EDA) on this data.
    Provide insights such as summary statistics, missing value analysis, distribution analysis, and correlations.
    """
    print("Agent Response:")
    eda_agent.print_response(prompt, stream=True)

    # Example query handling
    user_query = input("\nEnter your query (e.g., 'Show me the correlation matrix'): ")
    print("\nHandling User Query:")
    print(handle_query(user_query, df))
