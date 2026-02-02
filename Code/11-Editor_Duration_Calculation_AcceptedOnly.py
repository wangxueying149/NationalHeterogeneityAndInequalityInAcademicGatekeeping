# %% [markdown]
# # Editor time calculation — all data

# %%
# Load the saved Parquet file
all_Editors_time_df = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/all_Editors_time_df_CountryProcessed.snappy.parquet")

# Check data size (row count)
row_count = all_Editors_time_df.count()
print(f"Data size (row count): {row_count}")

# Filter for “Accept” records
accepted_Editors_time_df = all_Editors_time_df.filter(all_Editors_time_df['DecisionFamily'] == 'Accept')
row_count = accepted_Editors_time_df.count()
print("Row count of accepted_Editors_time_df:", row_count) # Accept is a minority; we might compute the proportion, and also count how many reviewers each accepted paper has vs. rejected papers
# accepted_Editors_time_df.display()

# %%
'''Compute assignment counts and total duration for each country'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, sum
from pyspark.sql.functions import expr

# Group and aggregate
Editors_time_byCountry_accepted = accepted_Editors_time_df.groupBy("Editors_Country_lowercase_clean").agg(
    count("DaysToAssignment").alias("Assignment_Count"), # Cannot use ManuscriptNumberHashed, because some records have no DaysToAssignment; those without DaysToAssignment should not be counted
    sum("DaysToAssignment").alias("Total_DaysToAssignment")
)
# Display results
display(Editors_time_byCountry_accepted.head(10))

# %%
'''Compute average days used — speed'''
Editors_time_byCountry_accepted = Editors_time_byCountry_accepted.toPandas()
Editors_time_byCountry_accepted['speed'] = Editors_time_byCountry_accepted['Total_DaysToAssignment'] / Editors_time_byCountry_accepted['Assignment_Count'] # Compute the ratio
display(Editors_time_byCountry_accepted)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
display(Scopus_data_allyear_counts_final.head(10))  

# %%
# Merge the rate data with Scopus publication counts
merged_df = pd.merge(Editors_time_byCountry_accepted, Scopus_data_allyear_counts_final, 
                     left_on='Editors_Country_lowercase_clean', right_on='Country_clean')  
display(merged_df)

# Keep only countries with publication count >= 100
merged_df100 = merged_df[merged_df['countAll']>=100]
display(merged_df100)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results'
merged_df100.to_csv(os.path.join(save_path, '11-编辑时长仅接受-merged_df100_Editors_speed_accepted.csv'), index=False)
