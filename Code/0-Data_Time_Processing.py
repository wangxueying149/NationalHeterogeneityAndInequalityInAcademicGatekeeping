# %% [markdown]
# ## Data loading

# %%
# Import packages
import pyspark.sql.functions as func
from pyspark.sql import functions as F

# Enable multiple outputs per cell
sql("SET spark.databricks.workspace.multipleResults.enabled=true")

# %%
# Load data
derived_dataset = spark.read.parquet("s3a://elsevier-icsr-prw-datasets/prw_proj_003/proj_1082_PRW_derived.snappy.parquet")
Scopus_data = spark.read.parquet("s3a://elsevier-icsr-prw-datasets/prw_proj_003/proj_1082_Scopus.snappy.parquet") 

# %%
# Check row counts
row_count = derived_dataset.count()
print("Number of rows in derived_dataset:", row_count)
row_count2 = Scopus_data.count()
print("Number of rows in Scopus_data:", row_count2)

# %% [markdown]
# ## Data processing

# %% [markdown]
# ### Time window: 2018–2021

# %%
'''Filter records with decision dates in 2018–2021 and enforce DateofDecision >= SubmissionDate, producing filtered_data.'''

from pyspark.sql.functions import col, year

# Keep records where DateofDecision is between 2018 and 2021 (inclusive), and DateofDecision >= SubmissionDate
filtered_data = derived_dataset.filter(
    (year(col('DateofDecision')) >= 2018) & 
    (year(col('DateofDecision')) <= 2021) &
    (col('DateofDecision') >= col('SubmissionDate'))
)

# Show filtered results
display(filtered_data.head(5))

# Inspect sample size
original_count = derived_dataset.count()  # Total rows in the original dataset
filtered_count = filtered_data.count()    # Total rows after filtering
removed_count = original_count - filtered_count  # Total rows removed
removed_ratio = removed_count / original_count   # Share of rows removed

print(f"Total rows after filtering: {filtered_count}")
print(f"Total rows removed: {removed_count}")
print(f"Share removed from the original dataset: {removed_ratio:.2%}")


# %% [markdown]
# ### DecisionFamily filter: Accept and Reject

# %%
'''Keep only Accept and Reject records as the full sample.'''

from pyspark.sql.functions import col

filtered_data = filtered_data.filter((col('DecisionFamily') == 'Accept') | (col('DecisionFamily') == 'Reject'))

ROW_COUNT1821_ACCEPTED_REJECTED = filtered_data.count()
print("Total rows for Accept and Reject:", ROW_COUNT1821_ACCEPTED_REJECTED)
print("Share removed relative to the 2018–2021 sample:", (original_count - ROW_COUNT1821_ACCEPTED_REJECTED) / original_count)

# %%
# Check the shares of Accept vs. Reject

from pyspark.sql.functions import count, col

# Count rows by DecisionFamily
count_df = filtered_data.groupBy("DecisionFamily").agg(
    count("*").alias("count")
)

# Total rows (for computing percentages)
total_count = filtered_data.count()

# Add percentage column
result_df = count_df.withColumn(
    "percentage",
    (col("count") / total_count * 100).cast("decimal(5,2)")
)

# Show results
result_df.show(truncate=False)

# %% [markdown]
# ## Save data

# %%
# Save the data in Parquet format
filtered_data.coalesce(1).write.mode("overwrite").format("parquet").save(
    "/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/filtered_data.snappy.parquet"
)

# %%
# Read the saved Parquet file
filtered_data = spark.read.format("parquet").load(
    "/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/filtered_data.snappy.parquet"
)

# Check dataset size (number of rows)
row_count = filtered_data.count()
print(f"Dataset size (rows): {row_count}")
