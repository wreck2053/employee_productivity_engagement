import pandas as pd
import snowflake.connector
from sqlalchemy import create_engine, text
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import seaborn as sns


# === 1. Snowflake Connection ===
SNOWFLAKE_USER = "WRECK2053"
SNOWFLAKE_PASSWORD = "Somerville4578"
SNOWFLAKE_ACCOUNT = "GPITJYU-XZ28090"
SNOWFLAKE_DATABASE = "SNOWFLAKE_LEARNING_DB"
SNOWFLAKE_SCHEMA = "EMPLOYEE_PRODUCTIVITY_ENGAGEMENT"
SNOWFLAKE_WAREHOUSE = "SNOWFLAKE_LEARNING_WH"

print("🔌 Connecting to Snowflake...")
conn = snowflake.connector.connect(
    user=SNOWFLAKE_USER,
    password=SNOWFLAKE_PASSWORD,
    account=SNOWFLAKE_ACCOUNT,
    warehouse=SNOWFLAKE_WAREHOUSE,
    database=SNOWFLAKE_DATABASE,
    schema=SNOWFLAKE_SCHEMA,
)

query = """
    SELECT *
    FROM EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.int_employee_clustering
"""

df = pd.read_sql(query, conn)
df.columns = [col.lower() for col in df.columns]
df.dropna(inplace=True)


# === 2. Standardize Features (Productivity Weighted More) ===
features = [
    "avg_performance_score",  # productivity (to be weighted)
    "avg_sentiment_score",  # engagement
    "engagement_score",  # engagement
    "presence_rate",  # engagement
    "avg_total_hours",  # productivity
]

X = df[features].copy()

# Apply 2x weighting to productivity feature before standardization
X["avg_performance_score"] *= 2.0

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)


# === 3. PCA for Noise Reduction ===
pca_for_clustering = PCA(n_components=3)
X_reduced = pca_for_clustering.fit_transform(X_scaled)


# === 4. KMeans Clustering ===
print("🤖 Running KMeans clustering on PCA-reduced features...")
kmeans = KMeans(
    n_clusters=4, init="k-means++", max_iter=500, n_init=20, random_state=42
)
df["cluster"] = kmeans.fit_predict(X_reduced)


# === 5. Profile Clusters ===
print("📊 Profiling clusters...")
cluster_profiles = df.groupby("cluster")[features].mean().round(2)

# Productivity components: avg_performance_score, avg_total_hours
cluster_profiles["productivity_score"] = (
    cluster_profiles["avg_performance_score"] * 2.0
    + cluster_profiles["avg_total_hours"] * 0.5
)

# Engagement components: avg_sentiment_score, engagement_score, presence_rate
cluster_profiles["engagement_score_composite"] = (
    cluster_profiles["avg_sentiment_score"]
    + cluster_profiles["engagement_score"]
    + cluster_profiles["presence_rate"]
) / 3

# Overall composite score with 2x weight for productivity
cluster_profiles["composite_score"] = (
    cluster_profiles["productivity_score"] * 2.0  # 2x weight for productivity
    + cluster_profiles["engagement_score_composite"] * 1.0  # 1x weight for engagement
)

sorted_clusters = cluster_profiles.sort_values("composite_score", ascending=False)

cluster_names = {
    sorted_clusters.index[0]: "High Performers",
    sorted_clusters.index[1]: "Rising Stars",
    sorted_clusters.index[2]: "Moderate Contributors",
    sorted_clusters.index[3]: "At Risk",
}

df["cluster_name"] = df["cluster"].map(cluster_names)


# === 6. Save Results to CSV ===
csv_path = "./employee_clusters.csv"
df[["employee_id", "cluster", "cluster_name"]].to_csv(csv_path, index=False)
print("📁 CSV file saved successfully.")


# === 7. PCA for Visualization (2D Plot) ===
pca = PCA(n_components=2)
X_pca = pca.fit_transform(X_scaled)

explained_var = pca.explained_variance_ratio_ * 100
pca_df = pd.DataFrame(
    X_pca, columns=["pca1", "pca2"], index=X.index
)  # ensure alignment
df = df.drop(columns=["pca1", "pca2"], errors="ignore")
df = df.join(pca_df)

loadings = pd.DataFrame(pca.components_.T, columns=["PC1", "PC2"], index=features)


# === 8. Write Results to Snowflake ===
print("⬆️ Writing clustering results to Snowflake...")
engine = create_engine(
    "snowflake://{user}:{password}@{account}/{database}/{schema}?warehouse={warehouse}".format(
        user=SNOWFLAKE_USER,
        password=SNOWFLAKE_PASSWORD,
        account=SNOWFLAKE_ACCOUNT,
        database=SNOWFLAKE_DATABASE,
        schema=SNOWFLAKE_SCHEMA,
        warehouse=SNOWFLAKE_WAREHOUSE,
    )
)

# Drop table if it exists
with engine.connect() as connection:
    connection.execute(
        text("DROP TABLE IF EXISTS EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.EMPLOYEE_CLUSTERS")
    )

df[
    [
        "employee_id",
        "avg_performance_score",
        "avg_sentiment_score",
        "engagement_score",
        "presence_rate",
        "avg_total_hours",
        "cluster",
        "cluster_name",
        "pca1",
        "pca2",
    ]
].to_sql(
    "EMPLOYEE_CLUSTERS",
    con=engine,
    index=False,
    if_exists="replace",
)
print("✅ Data written to Snowflake table: EMPLOYEE_CLUSTERS")

# Update 'int_employee_clustering' view
cursor = conn.cursor()
cursor.execute(
    """
    CREATE OR REPLACE VIEW EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.int_employee_clustering AS
    SELECT
        employee_id,
        avg_performance_score,
        avg_sentiment_score,
        engagement_score,
        presence_rate,
        avg_total_hours,
        cluster,
        cluster_name,
        pca1,
        pca2
    FROM EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.EMPLOYEE_CLUSTERS
    """
)
print("✅ View created: int_employee_clustering")

cursor.close()


# === 9. PCA Cluster Visualization ===
plt.figure(figsize=(13, 7))
sns.set(style="whitegrid")

palette = {
    "High Performers": "#1f77b4",
    "At Risk": "#d62728",
    "Moderate Contributors": "#ff7f0e",
    "Rising Stars": "#2ca02c",
}

scatter = sns.scatterplot(
    data=df,
    x="pca1",
    y="pca2",
    hue="cluster_name",
    palette=palette,
    s=150,
    alpha=0.95,
    edgecolor="black",
    linewidth=0.7,
)

# Optional: Annotate Rising Stars
for _, row in df[df["cluster_name"] == "Rising Stars"].iterrows():
    plt.text(
        row["pca1"] + 0.15,
        row["pca2"] + 0.15,
        str(row["employee_id"]),
        fontsize=7.5,
        color="gray",
        alpha=0.6,
    )

plt.title(
    "Employee Clustering: Productivity vs Engagement",
    fontsize=18,
    weight="bold",
    pad=20,
)
plt.xlabel(f"Productivity Dimension", fontsize=12)
plt.ylabel(f"Engagement Dimension", fontsize=12)

plt.xticks(fontsize=10)
plt.yticks(fontsize=10)
plt.legend(
    title="Cluster Profiles",
    title_fontsize=12,
    fontsize=10,
    loc="upper right",
    frameon=True,
    borderpad=1,
)

plt.grid(True, linestyle="--", linewidth=0.5, alpha=0.7)
plt.tight_layout()
plt.show()
