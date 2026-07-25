import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DB_PATH = PROJECT_ROOT / "db" / "nifty100.db"

REPORTS_DIR = PROJECT_ROOT / "reports"
OUTPUT_DIR = PROJECT_ROOT / "output"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    conn = sqlite3.connect(DB_PATH)

    companies = pd.read_sql("SELECT * FROM companies", conn)

    sectors = pd.read_sql("SELECT * FROM sectors", conn)

    ratios = pd.read_sql("SELECT * FROM completed_financial_ratios", conn)

    conn.close()

    cashflow = pd.read_excel(OUTPUT_DIR / "cashflow_intelligence.xlsx")

    return companies, sectors, ratios, cashflow


def latest_ratios(ratios):

    latest = ratios.sort_values("year").groupby("company_id").tail(1)

    return latest


def prepare_dataset():

    companies, sectors, ratios, cashflow = load_data()

    ratios = latest_ratios(ratios)

    df = (
        companies.merge(sectors, left_on="id", right_on="company_id", how="left")
        .merge(ratios, on="company_id", how="left")
        .merge(cashflow[["company_id", "fcf_cagr_5yr"]], on="company_id", how="left")
    )

    return df


FEATURES = [
    "roe",
    "debt_to_equity",
    "revenue_cagr_5y",
    "fcf_cagr_5yr",
    "opm",
]


def fill_missing(df):

    for col in FEATURES:

        df[col] = df.groupby("broad_sector")[col].transform(
            lambda x: x.fillna(x.median())
        )

        df[col] = df[col].fillna(df[col].median())

    return df


def scale_features(df):

    scaler = StandardScaler()

    X = scaler.fit_transform(df[FEATURES])

    return X


def generate_elbow_plot(X):

    inertia = []

    ks = range(2, 11)

    for k in ks:

        model = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10,
        )

        model.fit(X)

        inertia.append(model.inertia_)

    plt.figure(figsize=(7, 5))

    plt.plot(ks, inertia, marker="o")

    plt.xlabel("Number of Clusters (k)")
    plt.ylabel("Inertia")

    plt.title("KMeans Elbow Plot")

    plt.grid(True)

    plt.savefig(REPORTS_DIR / "elbow_plot.png", dpi=300, bbox_inches="tight")

    plt.close()


def run_kmeans(X):

    model = KMeans(
        n_clusters=5,
        random_state=42,
        n_init=10,
    )

    model.fit(X)

    return model


def compute_distances(model, X):

    distances = model.transform(X)

    nearest = distances.min(axis=1)

    return nearest


def save_cluster_labels(df, model, distances):

    cluster_names = {
        0: "Cluster 0",
        1: "Cluster 1",
        2: "Cluster 2",
        3: "Cluster 3",
        4: "Cluster 4",
    }

    output = df[["company_id"]].copy()

    output["cluster_id"] = model.labels_

    output["cluster_name"] = output["cluster_id"].map(cluster_names)

    output["distance_from_centroid"] = distances

    output.to_csv(OUTPUT_DIR / "cluster_labels.csv", index=False)

    return output


def main():

    df = prepare_dataset()

    df = fill_missing(df)

    X = scale_features(df)

    generate_elbow_plot(X)

    model = run_kmeans(X)

    distances = compute_distances(model, X)

    save_cluster_labels(
        df,
        model,
        distances,
    )


clusters = pd.read_csv(OUTPUT_DIR / "cluster_labels.csv")
df = prepare_dataset()

df = fill_missing(df)

df = df.merge(clusters[["company_id", "cluster_id"]], on="company_id", how="left")

cluster_profile = df.groupby("cluster_id")[FEATURES].agg(["mean", "median"]).round(2)
cluster_profile.to_csv(OUTPUT_DIR / "cluster_profile.csv")

cluster_names = {
    0: "High-Quality Compounders",
    1: "Defensive Dividend Payers",
    2: "Value Cyclicals",
    3: "Emerging Growth",
    4: "Distressed / Turnaround",
}
clusters["cluster_name"] = clusters["cluster_id"].map(cluster_names)

clusters.to_csv(OUTPUT_DIR / "cluster_labels.csv", index=False)
heatmap_features = [
    "roe",
    "roce",
    "opm",
    "debt_to_equity",
    "revenue_cagr_3y",
    "revenue_cagr_5y",
    "pat_cagr_3y",
    "pat_cagr_5y",
    "interest_coverage",
    "asset_turnover",
]
corr = df[heatmap_features].corr(method="pearson")

import seaborn as sns

plt.figure(figsize=(10, 8))

sns.heatmap(corr, annot=True, cmap="coolwarm", fmt=".2f")

plt.title("Correlation Matrix")

plt.tight_layout()

plt.savefig(REPORTS_DIR / "correlation_heatmap.png", dpi=300)

plt.close()


outliers = []

for sector, group in df.groupby("broad_sector"):

    temp = group.copy()

    for feature in FEATURES:

        std = temp[feature].std()

        if std == 0 or pd.isna(std):
            temp[f"{feature}_z"] = 0
        else:
            temp[f"{feature}_z"] = (temp[feature] - temp[feature].mean()) / std

    for _, row in temp.iterrows():

        for feature in FEATURES:

            z = row[f"{feature}_z"]

            if pd.notna(z) and abs(z) > 3:

                outliers.append(
                    {
                        "company_id": row["company_id"],
                        "sector": sector,
                        "metric": feature,
                        "value": row[feature],
                        "z_score": round(z, 2),
                    }
                )

pd.DataFrame(outliers).to_csv(OUTPUT_DIR / "outlier_report.csv", index=False)
stats = []

for feature in heatmap_features:

    s = df[feature]

    stats.append(
        {
            "metric": feature,
            "P10": s.quantile(0.10),
            "P25": s.quantile(0.25),
            "P50": s.quantile(0.50),
            "P75": s.quantile(0.75),
            "P90": s.quantile(0.90),
            "Mean": s.mean(),
            "Std": s.std(),
        }
    )

portfolio_stats = pd.DataFrame(stats)

portfolio_stats.round(2).to_csv(OUTPUT_DIR / "portfolio_stats.csv", index=False)

print(clusters["cluster_name"].value_counts())

print(df.groupby("cluster_id")["company_id"].apply(list))

if __name__ == "__main__":
    main()
