import matplotlib.pyplot as plt
import pandas as pd
def create_scatter_plot(file_name):
    data = pd.read_csv(file_name)
    plt.scatter(data['x'], data['y'])
    plt.title('Scatter Plot of Dataset')
    plt.xlabel('X Axis')
    plt.ylabel('Y Axis')
    plt.show()
if __name__ == "__main__":
    file_name = 'data.csv'
    create_scatter_plot(file_name)