# %% [markdown]
# # Editor engagement RCA — accepted papers only

# %%
# Load the saved Parquet file
filtered_data = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/filtered_data.snappy.parquet")

# Check data size (row count)
row_count = filtered_data.count()
print(f"Data size (row count): {row_count}")

# %%
# Filter for “Reject” records
rejected_dataset = filtered_data.filter(filtered_data['DecisionFamily'] == 'Reject')
row_count = rejected_dataset.count()
print("Row count of rejected_dataset:", row_count) # Reject is a minority; we might compute the proportion, and also count how many reviewers each rejected paper has vs. accepted papers
rejected_dataset.display()

# %% [markdown]
# ## Total editor engagements by country

# %%
'''Extract the needed data'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, col

# Use explode to split each element in the array into a new row
exploded_data = rejected_dataset.select("ManuscriptNumberHashed", explode("Editors").alias("Editors"))
# Check row count
row_count = exploded_data.count()
print("Row count of exploded_data:", row_count)
# Select required columns
Editors_Country_df_rejected = exploded_data.select("ManuscriptNumberHashed", col("Editors.Country").alias("Editors_Country"))
# Check row count
row_count = Editors_Country_df_rejected.count()
print("Row count of Editors_Country_df_rejected:", row_count)
# Show results
Editors_Country_df_rejected.show(truncate=False)

# %%
'''Count unique values'''
# Count unique values in the "Editors_Country" column
from pyspark.sql.functions import expr

# Convert values in "Editors_Country" to init-capitalized form
Editors_Country_df_rejected = Editors_Country_df_rejected.withColumn("Editors_Country_lowercase", expr("initcap(Editors_Country)")) 

# Group and count
Editors_Country_counts_rejected = Editors_Country_df_rejected.groupBy("Editors_Country_lowercase").count()
print("Row count of Editors_Country_counts_rejected:", Editors_Country_counts_rejected.count())
display(Editors_Country_counts_rejected)

# %%
'''Sort the unique-value count results'''
# Sort ascending by "Editors_Country_lowercase"
Editors_Country_counts_sorted_rejected = Editors_Country_counts_rejected.orderBy("Editors_Country_lowercase")
# Display the sorted DataFrame
display(Editors_Country_counts_sorted_rejected)

# %%
'''Country name cleaning with dataprep'''
# Clean the country names from the unique-value counts using dataprep; the original dataset is too large to use directly
from dataprep.clean import clean_country
# Convert to a pandas dataframe
Editors_Country_counts_sorted_pandas_rejected = Editors_Country_counts_sorted_rejected.toPandas()
# Clean country names
Editors_Country_counts_sorted_pandas_rejected = clean_country(Editors_Country_counts_sorted_pandas_rejected, "Editors_Country_lowercase")
# Sort
Editors_Country_counts_sorted_pandas_rejected = Editors_Country_counts_sorted_pandas_rejected.sort_values(by='Editors_Country_lowercase')
# Reset index (after sorting, reset index so later .loc behaves correctly)
Editors_Country_counts_sorted_pandas_rejected = Editors_Country_counts_sorted_pandas_rejected.reset_index(drop=True)
# Show results
print(type(Editors_Country_counts_sorted_pandas_rejected))
print("Row count of Editors_Country_counts_sorted_pandas_rejected:", Editors_Country_counts_sorted_pandas_rejected.count())
display(Editors_Country_counts_sorted_pandas_rejected)

'''Handle clean_country failures'''
import pandas as pd
import numpy as np

def fill_nan_with_country(df):
    for index, row in df.iterrows():
        if pd.isna(row['Editors_Country_lowercase_clean']):
            df.at[index, 'Editors_Country_lowercase_clean'] = row['Editors_Country_lowercase']
    return df

fill_nan_with_country(Editors_Country_counts_sorted_pandas_rejected)
display(Editors_Country_counts_sorted_pandas_rejected)

# %%
'''Scopus country name corrections'''
import numpy as np
def country_correct_oneline(df,column,i,error_name,right_name):
  df.loc[df[column] == error_name, column] = right_name
  print(str(i)+" row: corrected the wrong name "+str(error_name)+" to: "+str(right_name))
  i=i+1
  return i


# Corrections (please cross-check with the original data above)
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
'''Reviewers country name corrections'''
import numpy as np
def country_correct_oneline(df,column,i,error_name,right_name):
  df.loc[df[column] == error_name, column] = right_name
  print(str(i)+" row: corrected the wrong name "+str(error_name)+" to: "+str(right_name))
  i=i+1
  return i


# Corrections (please cross-check with the original data above)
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
'''Apply to Editors_Country_counts_sorted_pandas_rejected'''
i = country_correct(Editors_Country_counts_sorted_pandas_rejected,"Editors_Country_lowercase_clean") # Apply Scopus-specific fixes first, then apply reviewer-specific fixes
i = country_correct_Reviewers(Editors_Country_counts_sorted_pandas_rejected,"Editors_Country_lowercase_clean",i)
display(Editors_Country_counts_sorted_pandas_rejected)

# %%
Editors_Country_counts_sorted_pandas_rejected = Editors_Country_counts_sorted_pandas_rejected.dropna(subset=['Editors_Country_lowercase_clean'])
Editors_Country_counts_final_rejected = Editors_Country_counts_sorted_pandas_rejected.groupby('Editors_Country_lowercase_clean', as_index=False)['count'].sum() # Merge counts for the same country (sum them)
Editors_Country_counts_final_rejected = Editors_Country_counts_final_rejected.sort_values(by='count', ascending=False)
display(Editors_Country_counts_final_rejected)

# %%
'''Compute proportions'''
import pandas as pd

total_count = Editors_Country_counts_final_rejected['count'].sum() # Compute the total
Editors_Country_counts_final_rejected['proportion'] = Editors_Country_counts_final_rejected['count'] / total_count # Compute proportions
display(Editors_Country_counts_final_rejected)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
# display(Scopus_data_allyear_counts_final)  

# Merge dataframes
merged_df_rejected = pd.merge(Editors_Country_counts_final_rejected,
                     Scopus_data_allyear_counts_final, 
                                               left_on="Editors_Country_lowercase_clean", 
                                               right_on="Country_clean", 
                                               suffixes=('_editors', '_scopus'))
display(merged_df_rejected)

# %% [markdown]
# ## Ratio of editor count to publication count by country

# %%
'''Compute the ratio of editor count to publication count — including raw data'''
import numpy as np

# Compute the ratio column; if there is no match, fill ratio with np.nan
merged_df_rejected['ratio'] = merged_df_rejected['count'] / merged_df_rejected['countAll']
# Set ratio to np.nan for unmatched records
merged_df_rejected['ratio'] = np.where(merged_df_rejected['Editors_Country_lowercase_clean'].isnull() |
                              merged_df_rejected['Country_clean'].isnull(),
                              np.nan,
                              merged_df_rejected['ratio'])

# Print results
display(merged_df_rejected)

# %%
'''Compute the world average'''
# Idea: (total number of editors worldwide) / (total number of publications worldwide)
import pandas as pd

# Sum Scopus_data_allyear_counts_final (after country-name cleaning)
sum_of_Scopus = Scopus_data_allyear_counts_final["countAll"].sum()
print("Sum of Scopus:", sum_of_Scopus)

# Sum merged_df_rejected (after country-name cleaning)
sum_of_Editors_rejected = merged_df_rejected["count"].sum()
print("Sum of Editors:", sum_of_Editors_rejected)

# Compute the world average
EDITOR_PUBLISH_RATION_WORLD_rejected = sum_of_Editors_rejected/sum_of_Scopus
print(EDITOR_PUBLISH_RATION_WORLD_rejected)

# %%
'''Compute RCA'''
merged_df_rejected["RCA"] = merged_df_rejected["ratio"] / EDITOR_PUBLISH_RATION_WORLD_rejected

# Keep only countries with publication count >= 100
merged_df_rejected100 = merged_df_rejected[merged_df_rejected['countAll']>=100]

display(merged_df_rejected)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject1_RCA_Regression/修复补充-250504/results'
merged_df_rejected100.to_csv(os.path.join(save_path, '12-编辑人次仅拒绝-RCA-merged100_RCA_editor_rejected.csv'), index=False)

# %%
