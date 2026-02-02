# %% [markdown]
# # Editor duration calculation — All data

# %%
# Read the saved Parquet file
all_Editors_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Editors_time_df_CountryProcessed.snappy.parquet")

# Check dataset size (number of rows)
row_count = all_Editors_time_df.count()
print(f"Dataset size (rows): {row_count}")

# %%
'''Compute assignment counts and total duration (days) for each country'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum
from pyspark.sql.functions import expr

# Group and aggregate
Editors_time_byCountry_all = all_Editors_time_df.groupBy("Editors_Country_lowercase_clean").agg(
    count("DaysToAssignment").alias("Assignment_Count"), 
    sum("DaysToAssignment").alias("Total_DaysToAssignment")
)
# Display results
display(Editors_time_byCountry_all.head(10))

# %%
'''Compute average days (speed)'''
Editors_time_byCountry_all = Editors_time_byCountry_all.toPandas()
Editors_time_byCountry_all['speed'] = Editors_time_byCountry_all['Total_DaysToAssignment'] / Editors_time_byCountry_all['Assignment_Count'] 
display(Editors_time_byCountry_all)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
display(Scopus_data_allyear_counts_final.head(10))  

# %%
# Merge the duration metrics with Scopus publication counts
merged_df = pd.merge(Editors_time_byCountry_all, Scopus_data_allyear_counts_final, 
                     left_on='Editors_Country_lowercase_clean', right_on='Country_clean')  
display(merged_df)

# Keep only countries with publication count >= 100
merged_df100 = merged_df[merged_df['countAll']>=100]
display(merged_df100)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results'
merged_df100.to_csv(os.path.join(save_path, '1-编辑时长-merged_df100_Editors_speed_all.csv'), index=False)
