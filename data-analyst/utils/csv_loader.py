import pandas as pd
from phi.tools.csv_tools import CsvTools

def load_csv_to_tools(file_path: str, tool_name: str = "default_csv_tool") -> CsvTools:
    """
    Load a CSV file and initialize a CsvTools object for use by agents.

    Args:
        file_path (str): Path to the CSV file.
        tool_name (str): Optional name for the CsvTools instance.

    Returns:
        CsvTools: An initialized CsvTools object with the loaded CSV.
    """
    try:
        # Load the CSV file into a DataFrame
        df = pd.read_csv(file_path)
        print(f"✅ Successfully loaded CSV file: {file_path}")

        # Initialize CsvTools with the loaded DataFrame
        csv_tools = CsvTools(
            csvs={file_path: df},
        )
        return csv_tools

    except FileNotFoundError:
        print(f"❌ Error: File not found at path: {file_path}")
        raise
    except pd.errors.EmptyDataError:
        print(f"❌ Error: The file at {file_path} is empty or invalid.")
        raise
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
        raise