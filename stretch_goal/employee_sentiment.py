import pandas as pd
import snowflake.connector
from transformers import pipeline
from sqlalchemy import create_engine, text

# === 1. Load Sentiment Pipeline ===
sentiment_pipeline = pipeline(
    "sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english"
)

# === 2. Connect to Snowflake ===
conn = snowflake.connector.connect(
    user="WRECK2053",
    password="Somerville4578",
    account="GPITJYU-XZ28090",
    warehouse="SNOWFLAKE_LEARNING_WH",
    database="SNOWFLAKE_LEARNING_DB",
    schema="EMPLOYEE_PRODUCTIVITY_ENGAGEMENT",
)

query = """
    SELECT employee_id, review_period, performance_score, review_notes
    FROM SNOWFLAKE_LEARNING_DB.EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.stg_performance_reviews
"""

df = pd.read_sql(query, conn)
df.columns = [col.lower() for col in df.columns]


# === 3. Run Sentiment Analysis ===
def get_sentiment(row):
    if not row or not isinstance(row, str):
        return pd.Series([None, None])
    result = sentiment_pipeline(row[:512])[0]  # Truncate to 512 tokens
    label = result["label"]
    score = result["score"]
    return pd.Series([label, score])


df[["sentiment_label", "sentiment_confidence"]] = df["review_notes"].apply(
    get_sentiment
)

# === 4. Save Results to CSV ===
df.to_csv("./employee_sentiment.csv", index=False)
print("✅ Analysis complete. Output saved.")


# === 5. Write to Snowflake Table ===
engine = create_engine(
    "snowflake://{user}:{password}@{account}/{database}/{schema}?warehouse={warehouse}".format(
        user="WRECK2053",
        password="Somerville4578",
        account="GPITJYU-XZ28090",
        database="SNOWFLAKE_LEARNING_DB",
        schema="EMPLOYEE_PRODUCTIVITY_ENGAGEMENT",
        warehouse="SNOWFLAKE_LEARNING_WH",
    )
)

# Drop table if it exists
with engine.connect() as connection:
    connection.execute(
        text("DROP TABLE IF EXISTS EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.EMPLOYEE_SENTIMENT")
    )

df.to_sql(
    "EMPLOYEE_SENTIMENT",
    con=engine,
    index=False,
    if_exists="replace",
)
print("✅ Data written to Snowflake table: EMPLOYEE_SENTIMENT")


# === 6. Create or Replace int_ View in Snowflake ===
cursor = conn.cursor()

cursor.execute(
    """
    CREATE OR REPLACE VIEW EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.int_employee_sentiment AS
    SELECT 
        employee_id,
        review_period,
        performance_score,
        review_notes,
        sentiment_label,
        sentiment_confidence
    FROM EMPLOYEE_PRODUCTIVITY_ENGAGEMENT.EMPLOYEE_SENTIMENT
"""
)

print("✅ View created: int_employee_sentiment")
cursor.close()


conn.close()
