# %%
# Read the saved Parquet file
all_Reviewers_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Reviewers_time_df.snappy.parquet")

# Check dataset size (number of rows)
row_count = all_Reviewers_time_df.count()
print(f"Dataset size (rows): {row_count}")


# %%
'''Drop missing ReviewStatus values'''

from pyspark.sql import functions as F

status_counts = all_Reviewers_time_df.groupBy("ReviewStatus").count().orderBy("count")

print("Counts by ReviewStatus value:")
status_counts.show()

# %% [markdown]
# ## Country name cleaning

# %%
'''Convert to title case (capitalize the first letter of each word)'''
from pyspark.sql.functions import expr
all_Reviewers_time_df = all_Reviewers_time_df.withColumn(
    "Reviewers_Country_lowercase",
    expr("initcap(Reviewers_Country)")
)  # Convert values in the "Reviewers_Country" column to title case

# %%
'''Country name cleaning — build mapping dictionary'''

import pandas as pd 
import numpy as np

# Country name cleaning dictionary
Reviewers_time_byCountry_pandas = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Reviewers_time_byCountry_pandas.csv')
Reviewers_reviews_dict = Reviewers_time_byCountry_pandas.set_index('Reviewers_Country_lowercase')['Reviewers_Country_lowercase_clean'].to_dict()
# display(Reviewers_reviews_dict)
nan_replacements = {
    '': np.nan,
    ' ': np.nan,
    'Anla': np.nan,
    'Con': np.nan,
    'Con, The Democratic Republic Of The': np.nan,
    'New Later': np.nan,
    'Please Choose A Country': np.nan,
    'Serbia And Montenegro': np.nan,
    'Taly': np.nan,
    'Xx': np.nan,
    'Xxxxx': np.nan,
    'Xxxxxx': np.nan
}
# Merge the two dictionaries.
Reviewers_reviews_dict.update(nan_replacements)
# Display the merged dictionary for inspection
display(Reviewers_reviews_dict)

# %%
'''Country name cleaning — create fields in the PySpark DataFrame'''

from pyspark.sql.functions import col, udf
from pyspark.sql.types import StringType
from pyspark import SparkContext

# Assume SparkContext has been created as sc
sc = SparkContext.getOrCreate()

# Create a broadcast variable
Reviewers_reviews_dict_broadcast = sc.broadcast(Reviewers_reviews_dict)

# Define a UDF to apply the dictionary mapping and return the mapped value
def map_country(Reviewers_Country):
    # Retrieve the dictionary from the broadcast variable
    return Reviewers_reviews_dict_broadcast.value.get(Reviewers_Country, Reviewers_Country)

# Convert the Python function to a UDF
map_country_udf = udf(map_country, StringType())

# Use withColumn to create a new column
all_Reviewers_time_df = all_Reviewers_time_df.withColumn(
    'Reviewers_Country_lowercase_clean',
    map_country_udf(col('Reviewers_Country_lowercase'))
)

# Display results to verify the new column has been added correctly
display(all_Reviewers_time_df.head(10))

# %%
'''Remove records with missing/empty country names'''

from pyspark.sql import functions as F

# Drop rows where Reviewers_Country_lowercase_clean is NULL or an empty string
all_Reviewers_time_df = all_Reviewers_time_df.filter(
    F.col("Reviewers_Country_lowercase_clean").isNotNull() & 
    (F.col("Reviewers_Country_lowercase_clean") != "") & 
    (F.col("Reviewers_Country_lowercase_clean") != "NaN")
)

# Verify the filtered dataset size
print(f"Row count after filtering: {all_Reviewers_time_df.count()}")

# %% [markdown]
# ## Save data

# %%
# Save the data in Parquet format
all_Reviewers_time_df.coalesce(1).write.mode("overwrite").format("parquet").save(
    "/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Reviewers_time_df_CountryProcessed.snappy.parquet"
)

# %%
# Read the saved Parquet file
all_Reviewers_time_df = spark.read.format("parquet").load(
    "/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Reviewers_time_df_CountryProcessed.snappy.parquet"
)

# Check dataset size (number of rows)
row_count = all_Reviewers_time_df.count()
print(f"Dataset size (rows): {row_count}")

# %%
from pyspark.sql.functions import countDistinct

# Count the number of unique reviewer countries
unique_count = all_Reviewers_time_df.agg(countDistinct("Reviewers_Country_lowercase_clean")).collect()[0][0]
print(f"Number of unique reviewer countries: {unique_count}")

# Get distinct values first, then count
unique_count = all_Reviewers_time_df.select("Reviewers_Country_lowercase_clean").distinct().count()
print(f"Number of unique reviewer countries: {unique_count}")
