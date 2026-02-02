# %% [markdown]
# # Reviewer review-time calculation — all data

# %%
# Load the saved Parquet file (CountryProcessed)
all_Reviewers_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Reviewers_time_df_CountryProcessed.snappy.parquet")

# Check data size (row count)
row_count = all_Reviewers_time_df.count()
print(f"Data size (row count): {row_count}")

# Filter for “Accept” records
accepted_Reviewers_time_df = all_Reviewers_time_df.filter(all_Reviewers_time_df['DecisionFamily'] == 'Accept')
row_count = accepted_Reviewers_time_df.count()
print("Row count of accepted_Reviewers_time_df:", row_count) # Accept is a minority; we might compute the proportion, and also count how many reviewers each accepted paper has vs. rejected papers
# accepted_Reviewers_time_df.display()


# %%
'''Compute the number of reviews and total duration by country'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum
from pyspark.sql.functions import expr

# Group and aggregate
Reviewers_time_byCountry_accepted = accepted_Reviewers_time_df.groupBy("Reviewers_Country_lowercase_clean").agg(
    count("DaysToReview").alias("review_Count"), # Do not use ManuscriptNumberHashed, because some records have no DaysToReview; those without DaysToReview should not be counted
    sum("DaysToReview").alias("Total_DaysToReview")
)
# Show results
# display(Reviewers_time_byCountry_accepted)


# %%
'''Compute the average number of days — speed'''
Reviewers_time_byCountry_accepted = Reviewers_time_byCountry_accepted.toPandas()
Reviewers_time_byCountry_accepted['speed'] = Reviewers_time_byCountry_accepted['Total_DaysToReview'] / Reviewers_time_byCountry_accepted['review_Count'] # Compute the ratio
display(Reviewers_time_byCountry_accepted)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
display(Scopus_data_allyear_counts_final.head(10))  

# %%
# Merge the rate data with Scopus publication counts
merged_df = pd.merge(Reviewers_time_byCountry_accepted, Scopus_data_allyear_counts_final, 
                     left_on='Reviewers_Country_lowercase_clean', right_on='Country_clean')  
display(merged_df)

# Keep only countries with publication count >= 100
merged_df100 = merged_df[merged_df['countAll']>=100]
display(merged_df100)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results'
merged_df100.to_csv(os.path.join(save_path, '21-审稿时长-merged_df100_Reviewers_speed_accepted.csv'), index=False)
