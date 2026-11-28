import subprocess
import pandas as pd
import matplotlib.pyplot as plt

def visualize():
    df = pd.read_csv("../../../designite/designite-original/methodMetrics.csv")

    cc = df["CC"].value_counts().sort_index()

    cc = cc[cc.index <= 11].reindex(range(1, 12), fill_value=0)
    cc[">12"] = (df["CC"] > 12).sum()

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