import os
import pandas as pd
from dotenv import load_dotenv
from phi.model.groq import Groq
from phi.agent.python import PythonAgent

# Load environment variables
load_dotenv()

# Create the agent
plot_agent = PythonAgent(
    name="plot-agent",
    model=Groq(
        id="llama3-70b-8192",  # ✅ Correct model ID
        api_key=os.getenv("GROQ_API_KEY")
    ),
    description="You are a specialized agent for creating data visualizations and charts.",
    charting_libraries=['plotly', 'matplotlib', 'seaborn'],
    pip_install=True,
    save_and_run=True,
    markdown=True,
    instructions=[
        "Create clear and informative visualizations using the available charting libraries.",
        "Explain the code and visualization choices.",
        "Format the output in a clean, readable way.",
        "Optimize charts for readability and visual appeal.",
        "Handle invalid inputs gracefully and provide suggestions for corrections."
    ]
)

# Load dataset dynamically
def load_dataset(file_path):
    """Load a dataset from a given file path."""
    try:
        return pd.read_csv(file_path)
    except FileNotFoundError:
        raise Exception(f"File not found: {file_path}")
    except Exception as e:
        raise Exception(f"Error loading dataset: {str(e)}")

# Define visualization functions
def create_scatter_plot(df, x_col, y_col, color_col=None):
    """Create a scatter plot using Plotly."""
    import plotly.express as px
    try:
        fig = px.scatter(df, x=x_col, y=y_col, color=color_col, title="Scatter Plot")
        return fig.to_html()
    except Exception as e:
        return f"Error creating scatter plot: {str(e)}"

def create_bar_chart(df, x_col, y_col):
    """Create a bar chart using Plotly."""
    import plotly.express as px
    try:
        fig = px.bar(df, x=x_col, y=y_col, title="Bar Chart")
        return fig.to_html()
    except Exception as e:
        return f"Error creating bar chart: {str(e)}"

def create_histogram(df, column):
    """Create a histogram using Plotly."""
    import plotly.express as px
    try:
        fig = px.histogram(df, x=column, title="Histogram")
        return fig.to_html()
    except Exception as e:
        return f"Error creating histogram: {str(e)}"

def create_heatmap(df, x_col, y_col, value_col):
    """Create a heatmap using Plotly."""
    import plotly.express as px
    try:
        fig = px.density_heatmap(df, x=x_col, y=y_col, z=value_col, color_continuous_scale="Viridis", title="Heatmap")
        return fig.to_html()
    except Exception as e:
        return f"Error creating heatmap: {str(e)}"

# Handle user queries dynamically
def handle_query(query, df):
    """Interpret the query and create the appropriate visualization."""
    query = query.lower()
    try:
        if "scatter" in query:
            x_col = input("Enter the column for the x-axis: ")
            y_col = input("Enter the column for the y-axis: ")
            color_col = input("Enter the column for color (optional, press Enter to skip): ") or None
            return create_scatter_plot(df, x_col, y_col, color_col)
        elif "bar" in query:
            x_col = input("Enter the column for the x-axis: ")
            y_col = input("Enter the column for the y-axis: ")
            return create_bar_chart(df, x_col, y_col)
        elif "histogram" in query:
            column = input("Enter the column for the histogram: ")
            return create_histogram(df, column)
        elif "heatmap" in query:
            x_col = input("Enter the column for the x-axis: ")
            y_col = input("Enter the column for the y-axis: ")
            value_col = input("Enter the column for values: ")
            return create_heatmap(df, x_col, y_col, value_col)
        else:
            return "I'm sorry, I couldn't understand your query. Please specify a valid chart type (scatter, bar, histogram, heatmap)."
    except Exception as e:
        return f"An error occurred while processing your query: {str(e)}"

# Main function
if __name__ == "__main__":
    # Load dataset dynamically
    data_file = os.getenv("DATA_FILE", "sample.csv")  # Default to 'sample.csv' if not specified
    try:
        df = load_dataset(data_file)
    except Exception as e:
        print(f"Error: {str(e)}")
        exit(1)

    # Ask the agent to create a plot
    print("Agent Response:")
    plot_agent.print_response(
        "Create a scatter plot of the dataset",
        data={"df": df},
        stream=True
    )

    # Handle user queries interactively
    user_query = input("\nEnter your query (e.g., 'Create a scatter plot'): ")
    print("\nHandling User Query:")
    print(handle_query(user_query, df))
