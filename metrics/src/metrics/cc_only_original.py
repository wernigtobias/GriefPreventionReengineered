import subprocess
import pandas as pd
import matplotlib.pyplot as plt

def visualize():
    df = pd.read_csv("../../../designite/designite-original/methodMetrics.csv")
    bins = list(range(0, 13, 2)) + [float("inf")]
    labels = ["1-2", "3-4", "5-6", "7-8", "9-10", "11-12", ">12"]

    cc = pd.cut(df["CC"], bins=bins, labels=labels, include_lowest=True).value_counts().sort_index()

    print(cc)

    plt.figure(figsize=(6, 3))
    plt.bar(cc.index.astype(str), cc.values, color="gray", width=0.8)

    plt.xlabel("Cyclomatic Complexity (CC)")
    plt.ylabel("Number of methods")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()


if __name__ == '__main__':
    # create_report()
    visualize()