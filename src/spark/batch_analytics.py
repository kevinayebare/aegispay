
import os
import sys
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, LongType
)

# Ensure Spark uses the active Python environment.
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data/raw/transactions.csv"
OUTPUT_DIR = BASE_DIR / "data/processed/transactions_parquet"

# Explicit schema: avoid relying on automatic type inference.
schema = StructType([
    StructField("transaction_id", StringType(), False),
    StructField("customer_id", StringType(), False),
    StructField("account_id", StringType(), False),
    StructField("merchant_id", StringType(), True),
    StructField("transaction_type", StringType(), False),
    StructField("amount", LongType(), False),
    StructField("currency", StringType(), False),
    StructField("channel", StringType(), False),
    StructField("status", StringType(), False),
    StructField("created_at", StringType(), False)
])

spark = (
    SparkSession.builder
    .appName("AegisPayBatchAnalytics")
    .master("local[2]")
    .config("spark.driver.memory", "1g")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.ui.enabled", "false")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    # 1. Read source data.
    transactions = (
        spark.read
        .option("header", True)
        .option("nullValue", "")
        .schema(schema)
        .csv(str(INPUT_FILE))
    )

    # 2. Transform timestamp column.
    transactions = transactions.withColumn(
        "created_at",
        F.to_timestamp("created_at")
    )

    # 3. Validate the input.
    total = transactions.count()

    if total != 10_000:
        raise ValueError(f"Expected 10,000 rows; received {total}")

    if transactions.filter(
        F.col("created_at").isNull()
    ).count() > 0:
        raise ValueError("Some timestamps could not be parsed")

    print(f"\nTotal transactions: {total:,}")

    # 4. Aggregate by transaction status.
    print("\n--- STATUS ANALYTICS ---")

    (
        transactions
        .groupBy("status")
        .agg(
            F.count("*").alias("transaction_count"),
            F.sum("amount").alias("total_value")
        )
        .orderBy("status")
        .show(truncate=False)
    )

    # 5. Aggregate by channel.
    print("\n--- CHANNEL ANALYTICS ---")

    (
        transactions
        .groupBy("channel")
        .agg(
            F.count("*").alias("transaction_count"),
            F.avg("amount").alias("average_amount")
        )
        .orderBy(F.desc("transaction_count"))
        .show(truncate=False)
    )

    # 6. Calculate successful transaction value.
    successful = transactions.filter(
        F.col("status") == "successful"
    )

    successful_value = successful.agg(
        F.sum("amount")
    ).first()[0]

    print(
        f"\nSuccessful transaction value: "
        f"UGX {successful_value:,.0f}"
    )

    # 7. Daily successful transaction value.
    print("\n--- DAILY SUCCESSFUL VALUE ---")

    (
        successful
        .groupBy(
            F.to_date("created_at").alias("transaction_date")
        )
        .agg(
            F.sum("amount").alias("daily_value"),
            F.count("*").alias("transaction_count")
        )
        .orderBy("transaction_date")
        .show(10, truncate=False)
    )

    # 8. Save the processed dataset in Parquet format.
    (
        transactions.write
        .mode("overwrite")
        .partitionBy("status")
        .parquet(str(OUTPUT_DIR))
    )

    print(f"\nParquet dataset saved to: {OUTPUT_DIR}")

finally:
    spark.stop()
