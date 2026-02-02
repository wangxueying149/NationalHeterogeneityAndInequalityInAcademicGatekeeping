# %%
# Read the saved Parquet file
all_Editors_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Editors_time_df.snappy.parquet")

# Check dataset size (number of rows)
row_count = all_Editors_time_df.count()
print(f"Dataset size (rows): {row_count}")


# %% [markdown]
# ## Country name cleaning

# %%
''''Convert to title case (capitalize the first letter of each word)'''
from pyspark.sql.functions import expr
all_Editors_time_df = all_Editors_time_df.withColumn(
    "Editors_Country_lowercase",
    expr("initcap(Editors_Country)")
)  # Convert values in the "Editors_Country" column to title case

# %%
'''Country name cleaning — build mapping dictionary'''

import pandas as pd 
import numpy as np

# Country name cleaning dictionary
Editors_time_byCountry_pandas = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Editors_time_byCountry_pandas.csv')
Editors_reviews_dict = Editors_time_byCountry_pandas.set_index('Editors_Country_lowercase')['Editors_Country_lowercase_clean'].to_dict()
# display(Editors_reviews_dict)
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
Editors_reviews_dict.update(nan_replacements)
# Print the merged dictionary for inspection
display(Editors_reviews_dict)



# %%
'''Country name cleaning — create fields in the PySpark DataFrame'''

from pyspark.sql.functions import col, udf
from pyspark.sql.types import StringType
from pyspark import SparkContext

# Assume SparkContext has been created as sc
sc = SparkContext.getOrCreate()

# Create a broadcast variable
Editors_reviews_dict_broadcast = sc.broadcast(Editors_reviews_dict)

# Define a UDF to apply the dictionary mapping and return the mapped value
def map_country(Editors_Country):
    # Retrieve the dictionary from the broadcast variable
    return Editors_reviews_dict_broadcast.value.get(Editors_Country, Editors_Country)

# Convert the Python function to a UDF
map_country_udf = udf(map_country, StringType())

# Use withColumn to create a new column
all_Editors_time_df = all_Editors_time_df.withColumn(
    'Editors_Country_lowercase_clean',
    map_country_udf(col('Editors_Country_lowercase'))
)

# Display results to verify the new column has been added correctly
display(all_Editors_time_df.head(10))

# %%
'''Remove records with missing/empty country names'''

from pyspark.sql import functions as F

all_Editors_time_df = all_Editors_time_df.filter(
    F.col("Editors_Country_lowercase_clean").isNotNull() & 
    (F.col("Editors_Country_lowercase_clean") != "") & 
    (F.col("Editors_Country_lowercase_clean") != "NaN")
)

print(f"Row count after filtering: {all_Editors_time_df.count()}")

# %%
from pyspark.sql.functions import countDistinct

# Method 1: use the countDistinct aggregate function
unique_count = all_Editors_time_df.agg(countDistinct("Editors_Country_lowercase_clean")).collect()[0][0]
print(f"Number of unique countries: {unique_count}")

# Method 2: use distinct + count
unique_count = all_Editors_time_df.select("Editors_Country_lowercase_clean").distinct().count()
print(f"Number of unique countries: {unique_count}")

# %% [markdown]
# ## Save data

# %%
# Save the data in Parquet format
all_Editors_time_df.coalesce(1).write \
    .mode("overwrite") \
    .format("parquet") \
    .save("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Editors_time_df_CountryProcessed.snappy.parquet")

# %%
# Read the saved Parquet file
all_Editors_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Editors_time_df_CountryProcessed.snappy.parquet")

# Check dataset size (number of rows)
row_count = all_Editors_time_df.count()
print(f"Dataset size (rows): {row_count}")
