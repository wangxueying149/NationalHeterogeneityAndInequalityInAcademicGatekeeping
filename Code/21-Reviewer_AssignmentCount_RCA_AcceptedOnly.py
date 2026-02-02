# %% [markdown]
# # Reviewer counts RCA — accepted papers only

# %%
# Load the saved Parquet file
filtered_data = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/filtered_data.snappy.parquet")

# Check data size (row count)
row_count = filtered_data.count()
print(f"Data size (row count): {row_count}")

# %%
# Filter for “Accept” records
accepted_dataset = filtered_data.filter(filtered_data['DecisionFamily'] == 'Accept')
row_count = accepted_dataset.count()
print("Row count of accepted_dataset:", row_count) # Accept is a minority; we might compute the proportion, and also count how many reviewers each accepted paper has vs. rejected papers
accepted_dataset.display()

# %% [markdown]
# ## Total number of reviewer assignments by country

# %%
'''Extract the required data'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, col

# Use explode to split each element in the array into a new row
exploded_data = accepted_dataset.select("ManuscriptNumberHashed", explode("Reviewers").alias("Reviewers"))
# Check row count
row_count = exploded_data.count()
print("Row count of exploded_data:", row_count)
# Select required columns
Reviewers_Country_df_accepted = exploded_data.select("ManuscriptNumberHashed", col("Reviewers.Country").alias("Reviewers_Country"))
# Check row count
row_count = Reviewers_Country_df_accepted.count()
print("Row count of Reviewers_Country_df_accepted:", row_count)
# Show results
Reviewers_Country_df_accepted.show(truncate=False)

# %%
'''Count unique values'''
# Count unique values in the "Reviewers_Country" column
from pyspark.sql.functions import expr

# Convert values in "Reviewers_Country" to title case
Reviewers_Country_df_accepted = Reviewers_Country_df_accepted.withColumn("Reviewers_Country_lowercase", expr("initcap(Reviewers_Country)")) 

# Group and count
Reviewers_Country_counts_accepted = Reviewers_Country_df_accepted.groupBy("Reviewers_Country_lowercase").count()
print("Row count of Reviewers_Country_counts_accepted:", Reviewers_Country_counts_accepted.count())
display(Reviewers_Country_counts_accepted)

# %%
'''Sort the unique-count results'''
# Sort by "Reviewers_Country_lowercase" in ascending order
Reviewers_Country_counts_sorted_accepted = Reviewers_Country_counts_accepted.orderBy("Reviewers_Country_lowercase")
# Show the sorted DataFrame
display(Reviewers_Country_counts_sorted_accepted)

# %%
'''Country name cleaning with dataprep'''
# Clean the country names from the unique-count results with dataprep (the original data is too large to use directly)
from dataprep.clean import clean_country
# Convert to pandas DataFrame
Reviewers_Country_counts_sorted_pandas_accepted = Reviewers_Country_counts_sorted_accepted.toPandas()
# Clean country names
Reviewers_Country_counts_sorted_pandas_accepted = clean_country(Reviewers_Country_counts_sorted_pandas_accepted, "Reviewers_Country_lowercase")
# Sort
Reviewers_Country_counts_sorted_pandas_accepted = Reviewers_Country_counts_sorted_pandas_accepted.sort_values(by='Reviewers_Country_lowercase')
# Reset index (after sorting, reset index so that later .loc works correctly)
Reviewers_Country_counts_sorted_pandas_accepted = Reviewers_Country_counts_sorted_pandas_accepted.reset_index(drop=True)
# Show results
print(type(Reviewers_Country_counts_sorted_pandas_accepted))
print("Row count of Reviewers_Country_counts_sorted_pandas_accepted:", Reviewers_Country_counts_sorted_pandas_accepted.count())
display(Reviewers_Country_counts_sorted_pandas_accepted)

'''Handle clean_country failures'''
import pandas as pd
import numpy as np

def fill_nan_with_country(df):
    for index, row in df.iterrows():
        if pd.isna(row['Reviewers_Country_lowercase_clean']):
            df.at[index, 'Reviewers_Country_lowercase_clean'] = row['Reviewers_Country_lowercase']
    return df

fill_nan_with_country(Reviewers_Country_counts_sorted_pandas_accepted)
display(Reviewers_Country_counts_sorted_pandas_accepted)

# %%
'''Scopus country name corrections'''
import numpy as np
def country_correct_oneline(df,column,i,error_name,right_name):
  df.loc[df[column] == error_name, column] = right_name
  print(str(i)+" row: change incorrect name "+str(error_name)+" to: "+str(right_name))
  i=i+1
  return i


# Corrections (compare with the original data above)
def country_correct(df,column):
    i = 0
    i = country_correct_oneline(df,column,i,"American Samoa","United States") 
    i = country_correct_oneline(df,column,i,"Anguilla","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Aruba","Netherlands") 
    i = country_correct_oneline(df,column,i,"Bermuda","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Bouvet Island","Norway") 
    i = country_correct_oneline(df,column,i,"British Indian Ocean Territory","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Cayman Islands","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Curacao","Netherlands") 
    i = country_correct_oneline(df,column,i,"Faeroe Islands","Denmark") 
    i = country_correct_oneline(df,column,i,"Falkland Islands","United Kingdom") 
    i = country_correct_oneline(df,column,i,"French Guiana","France") 
    i = country_correct_oneline(df,column,i,"French Southern Territories","France") 
    i = country_correct_oneline(df,column,i,"Gibraltar","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Greenland","Denmark") 
    i = country_correct_oneline(df,column,i,"Guadeloupe","France") 
    i = country_correct_oneline(df,column,i,"Guam","United States") 
    i = country_correct_oneline(df,column,i,"Hong Kong","China") 
    i = country_correct_oneline(df,column,i,"Macau","China") 
    i = country_correct_oneline(df,column,i,"Martinique","France") 
    i = country_correct_oneline(df,column,i,"Mayotte","France") 
    i = country_correct_oneline(df,column,i,"Montserrat","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Netherlands Antilles","Netherlands") 
    i = country_correct_oneline(df,column,i,"New Caledonia","France") 
    i = country_correct_oneline(df,column,i,"Norfolk Island","Australia") 
    i = country_correct_oneline(df,column,i,"Northern Mariana Islands","United States") 
    i = country_correct_oneline(df,column,i,"Pitcairn","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Puerto Rico","United States") 
    i = country_correct_oneline(df,column,i,"Reunion","France") 
    i = country_correct_oneline(df,column,i,"South Georgia and South Sandwich Is.","United Kingdom") 
    i = country_correct_oneline(df,column,i,"St. Helena","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Svalbard and Jan Mayen Islands","Norway") 
    i = country_correct_oneline(df,column,i,"Taiwan","China")
    i = country_correct_oneline(df,column,i,"Tokelau","New Zealand") 
    i = country_correct_oneline(df,column,i,"Turks and Caicos Islands","United Kingdom") 
    i = country_correct_oneline(df,column,i,"United States Minor Outlying Islands","United States") 
    i = country_correct_oneline(df,column,i,"United States Virgin Islands","United States") 
    i = country_correct_oneline(df,column,i,"Wallis and Futuna Islands","France") 
    i = country_correct_oneline(df,column,i,"Virgin Islands (British)","United Kingdom") 
    return i

# %%
'''Reviewer country name corrections'''
import numpy as np
def country_correct_oneline(df,column,i,error_name,right_name):
  df.loc[df[column] == error_name, column] = right_name
  print(str(i)+" row: change incorrect name "+str(error_name)+" to: "+str(right_name))
  i=i+1
  return i


# Corrections (compare with the original data above)
def country_correct_Reviewers(df,column,i):
    i = country_correct_oneline(df,column,i,'',np.nan)
    i = country_correct_oneline(df,column,i,' ',np.nan)
    i = country_correct_oneline(df,column,i," Uk","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Anla",np.nan) 
    i = country_correct_oneline(df,column,i,"Bonaire, Saint Eustatius and Saba","Netherlands") 
    i = country_correct_oneline(df,column,i,"Christmas Island","Australia") 
    i = country_correct_oneline(df,column,i,"Cocos (Keeling) Islands","Australia") 
    i = country_correct_oneline(df,column,i,"Con",np.nan) 
    i = country_correct_oneline(df,column,i,"Con, The Democratic Republic Of The",np.nan) 
    i = country_correct_oneline(df,column,i,"Delaware","United States") 
    i = country_correct_oneline(df,column,i,"Great Britian","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Guernsey","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Isle of Man","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Jersey","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Lybia","Libya") 
    i = country_correct_oneline(df,column,i,"Monlia","Mongolia") 
    i = country_correct_oneline(df,column,i,"New Later",np.nan) 
    i = country_correct_oneline(df,column,i,"Please Choose A Country",np.nan) 
    i = country_correct_oneline(df,column,i,"Ran, Islamic Republic Of","Iran")  
    i = country_correct_oneline(df,column,i,"St. Barths","France") 
    i = country_correct_oneline(df,column,i,"Saint-Martin","France")  
    i = country_correct_oneline(df,column,i,"Serbia And Montenegro",np.nan)  
    i = country_correct_oneline(df,column,i,"Sint Maarten","Netherlands")  
    i = country_correct_oneline(df,column,i,"St. Pierre and Miquelon","France") 
    i = country_correct_oneline(df,column,i,"Taly",np.nan) 
    i = country_correct_oneline(df,column,i,"Uk","United Kingdom") 
    i = country_correct_oneline(df,column,i,"United Kindom","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Virgin Islands (british)","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Virgin Islands, British","United Kingdom") 
    i = country_correct_oneline(df,column,i,"Xx",np.nan) 
    i = country_correct_oneline(df,column,i,"Xxxxx",np.nan) 
    i = country_correct_oneline(df,column,i,"Xxxxxx",np.nan) 
    i = country_correct_oneline(df,column,i,"Aland Islands","Finland") 
    return i

# %%
'''Apply to Reviewers_Country_counts_sorted_pandas_accepted'''
i = country_correct(Reviewers_Country_counts_sorted_pandas_accepted,"Reviewers_Country_lowercase_clean") # First apply the Scopus-specific corrections, then apply the reviewer-specific corrections
i = country_correct_Reviewers(Reviewers_Country_counts_sorted_pandas_accepted,"Reviewers_Country_lowercase_clean",i)
display(Reviewers_Country_counts_sorted_pandas_accepted)

# %%
Reviewers_Country_counts_sorted_pandas_accepted = Reviewers_Country_counts_sorted_pandas_accepted.dropna(subset=['Reviewers_Country_lowercase_clean'])
Reviewers_Country_counts_final_accepted = Reviewers_Country_counts_sorted_pandas_accepted.groupby('Reviewers_Country_lowercase_clean', as_index=False)['count'].sum() # Merge counts for the same country (sum them)
Reviewers_Country_counts_final_accepted = Reviewers_Country_counts_final_accepted.sort_values(by='count', ascending=False)
display(Reviewers_Country_counts_final_accepted)

# %%
'''Compute proportions'''
import pandas as pd

total_count = Reviewers_Country_counts_final_accepted['count'].sum() # Compute total
Reviewers_Country_counts_final_accepted['proportion'] = Reviewers_Country_counts_final_accepted['count'] / total_count # Compute proportion
display(Reviewers_Country_counts_final_accepted)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
# display(Scopus_data_allyear_counts_final)  

# Merge DataFrames
merged_df_accepted = pd.merge(Reviewers_Country_counts_final_accepted,
                     Scopus_data_allyear_counts_final, 
                                               left_on="Reviewers_Country_lowercase_clean", 
                                               right_on="Country_clean", 
                                               suffixes=('_Reviewers', '_scopus'))
display(merged_df_accepted)

# %% [markdown]
# ## Ratio of reviewer counts to publication counts by country

# %%
'''Compute the ratio of editor counts to publication counts — including the raw data'''
import numpy as np

# Compute the ratio column; if there is no matching data, fill ratio with np.nan
merged_df_accepted['ratio'] = merged_df_accepted['count'] / merged_df_accepted['countAll']
# Set ratio to np.nan for rows without matches
merged_df_accepted['ratio'] = np.where(merged_df_accepted['Reviewers_Country_lowercase_clean'].isnull() |
                              merged_df_accepted['Country_clean'].isnull(),
                              np.nan,
                              merged_df_accepted['ratio'])

# Print results
display(merged_df_accepted)

# %%
'''Compute the world average'''
# Idea: total number of peer reviews worldwide / total number of publications worldwide
import pandas as pd

# Sum values in Scopus_data_allyear_counts_final (after country-name cleaning)
sum_of_Scopus = Scopus_data_allyear_counts_final["countAll"].sum()
print("Sum of Scopus:", sum_of_Scopus)

# Sum values in merged_df_accepted (after country-name cleaning)
sum_of_Reviewers_accepted = merged_df_accepted["count"].sum()
print("Sum of Reviewers:", sum_of_Reviewers_accepted)

# Compute world average
Reviewer_PUBLISH_RATION_WORLD_accepted = sum_of_Reviewers_accepted/sum_of_Scopus
print(Reviewer_PUBLISH_RATION_WORLD_accepted)

# %%
'''Compute RCA'''
merged_df_accepted["RCA"] = merged_df_accepted["ratio"] / Reviewer_PUBLISH_RATION_WORLD_accepted

# Keep only countries with publication count >= 100
merged_df_accepted100 = merged_df_accepted[merged_df_accepted['countAll']>=100]

display(merged_df_accepted)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject1_RCA_Regression/修复补充-250504/results'
merged_df_accepted100.to_csv(os.path.join(save_path, '21-审稿人次仅接受-RCA-merged100_RCA_Reviewer_accepted.csv'), index=False)

# %%


