import subprocess
import pandas as pd
import matplotlib.pyplot as plt

def create_report():
    subprocess.run([
        "java", "-jar", "../../../DesigniteJava.jar",
        "-i", "../../../src/main/java/",
        "-o", "../../../designite/designite-reengineered"
    ], check=True)

def get_cc(path):
    df = pd.read_csv(path)
    cc = df["CC"].value_counts().sort_index()

    cc = cc[cc.index <= 11].reindex(range(1, 12), fill_value=0)
    cc[">12"] = (df["CC"] > 12).sum()

    return cc

def visualize():
    original = get_cc("../../../designite/designite-original/methodMetrics.csv")
    updated = get_cc("../../../designite/designite-reengineered/methodMetrics.csv")

    x = range(len(original))
    width = 0.4

    plt.figure(figsize=(6, 3))
    plt.bar([i - width/2 for i in x], original.values,
            width, label="Original")
    plt.bar([i + width/2 for i in x], updated.values,
            width, label="Reengineered")

    plt.xticks(list(x), original.index.astype(str))
    plt.xlabel("Cyclomatic Complexity (CC)")
    plt.ylabel("Number of methods")
    plt.legend()
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()

if __name__ == '__main__':
    create_report()
    visualize()