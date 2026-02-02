# %% [markdown]
# # Reviewer duration calculation — All data

# %%
# Read the saved Parquet file (CountryProcessed)
all_Reviewers_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Reviewers_time_df_CountryProcessed.snappy.parquet")

# Check dataset size (number of rows)
row_count = all_Reviewers_time_df.count()
print(f"Dataset size (rows): {row_count}")

# %%
'''Compute the number of reviews and total duration (days) for each country'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum
from pyspark.sql.functions import expr

# Group and aggregate
Reviewers_time_byCountry_all = all_Reviewers_time_df.groupBy("Reviewers_Country_lowercase_clean").agg(
    count("DaysToReview").alias("review_Count"), 
    sum("DaysToReview").alias("Total_DaysToReview")
)

# %%
'''Compute average days (speed)'''
Reviewers_time_byCountry_all = Reviewers_time_byCountry_all.toPandas()
Reviewers_time_byCountry_all['speed'] = Reviewers_time_byCountry_all['Total_DaysToReview'] / Reviewers_time_byCountry_all['review_Count'] 
display(Reviewers_time_byCountry_all)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
display(Scopus_data_allyear_counts_final.head(10))  

# %%
# Merge the duration metrics with Scopus publication counts
merged_df = pd.merge(Reviewers_time_byCountry_all, Scopus_data_allyear_counts_final, 
                     left_on='Reviewers_Country_lowercase_clean', right_on='Country_clean')  
display(merged_df)

# Keep only countries with publication count >= 100
merged_df100 = merged_df[merged_df['countAll']>=100]
display(merged_df100)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results'
merged_df100.to_csv(os.path.join(save_path, '2-审稿时长-merged_df100_Reviewers_speed_all.csv'), index=False)
