import pandas as pd
import plotly.express as px

def load_data(file_name):
    return pd.read_csv(file_name)

def generate_bar_chart(df):
    count_by_country = df['Country'].value_counts()
    fig = px.bar(x=count_by_country.index, y=count_by_country.values, title='Count of Customers by Country')
    fig.write_image('count_by_country.png')

def main():
    df = load_data('sample.csv')
    generate_bar_chart(df)
if __name__ == "__main__":
    main()