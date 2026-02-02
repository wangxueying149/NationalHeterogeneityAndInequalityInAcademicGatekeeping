# %% [markdown]
# # Editor assignment counts RCA — All data

# %%
# Read the saved Parquet file
filtered_data = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/filtered_data.snappy.parquet")

# Check dataset size (number of rows)
row_count = filtered_data.count()
print(f"Dataset size (rows): {row_count}")

# %% [markdown]
# ## Total editor assignment counts by country

# %%
'''Extract the required fields'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, col

# Use explode to expand each element of the array into a new row
exploded_data = filtered_data.select("ManuscriptNumberHashed", explode("Editors").alias("Editors"))
# Check row count
row_count = exploded_data.count()
print("Number of rows in exploded_data:", row_count)
# Select required columns
Editors_Country_df = exploded_data.select("ManuscriptNumberHashed", col("Editors.Country").alias("Editors_Country"))
# Check row count
row_count = Editors_Country_df.count()
print("Number of rows in Editors_Country_df:", row_count)
# Show results
Editors_Country_df.show(truncate=False)

# %%
'''Count unique values'''
from pyspark.sql.functions import expr

# Convert values in "Editors_Country" to title case (capitalize the first letter of each word)
Editors_Country_df = Editors_Country_df.withColumn("Editors_Country_lowercase", expr("initcap(Editors_Country)")) 

# Group and count
Editors_Country_counts = Editors_Country_df.groupBy("Editors_Country_lowercase").count()
print("Number of rows in Editors_Country_counts:", Editors_Country_counts.count())
display(Editors_Country_counts)

# %%
'''Sort the unique-value counts'''
Editors_Country_counts_sorted = Editors_Country_counts.orderBy("Editors_Country_lowercase")
display(Editors_Country_counts_sorted)

# %%
'''Country name cleaning with dataprep'''
from dataprep.clean import clean_country
# Convert to a pandas DataFrame
Editors_Country_counts_sorted_pandas = Editors_Country_counts_sorted.toPandas()
# Clean country names
Editors_Country_counts_sorted_pandas = clean_country(Editors_Country_counts_sorted_pandas, "Editors_Country_lowercase")
# Sort
Editors_Country_counts_sorted_pandas = Editors_Country_counts_sorted_pandas.sort_values(by='Editors_Country_lowercase')
# Reset index after sorting
Editors_Country_counts_sorted_pandas = Editors_Country_counts_sorted_pandas.reset_index(drop=True)
# Display results
print(type(Editors_Country_counts_sorted_pandas))
print("Number of rows in Editors_Country_counts_sorted_pandas:", Editors_Country_counts_sorted_pandas.count())
display(Editors_Country_counts_sorted_pandas)

'''Handle cases where clean_country fails'''
import pandas as pd
import numpy as np

def fill_nan_with_country(df):
    for index, row in df.iterrows():
        if pd.isna(row['Editors_Country_lowercase_clean']):
            df.at[index, 'Editors_Country_lowercase_clean'] = row['Editors_Country_lowercase']
    return df

fill_nan_with_country(Editors_Country_counts_sorted_pandas)
display(Editors_Country_counts_sorted_pandas)

# %%
'''Scopus country name corrections'''
import numpy as np
def country_correct_oneline(df,column,i,error_name,right_name):
  df.loc[df[column] == error_name, column] = right_name
  print(str(i)+" row: change incorrect name "+str(error_name)+" to: "+str(right_name))
  i=i+1
  return i


# Corrections (check against the original values above)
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

# Corrections (check against the original values above)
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
'''Apply corrections to Editors_Country_counts_sorted_pandas'''
i = country_correct(Editors_Country_counts_sorted_pandas,"Editors_Country_lowercase_clean") 
i = country_correct_Reviewers(Editors_Country_counts_sorted_pandas,"Editors_Country_lowercase_clean",i)
display(Editors_Country_counts_sorted_pandas)

# %%
Editors_Country_counts_sorted_pandas = Editors_Country_counts_sorted_pandas.dropna(subset=['Editors_Country_lowercase_clean'])
Editors_Country_counts_final = Editors_Country_counts_sorted_pandas.groupby('Editors_Country_lowercase_clean', as_index=False)['count'].sum() 
Editors_Country_counts_final = Editors_Country_counts_final.sort_values(by='count', ascending=False)
display(Editors_Country_counts_final)

# %%
'''Compute proportions'''
import pandas as pd

total_count = Editors_Country_counts_final['count'].sum() 
Editors_Country_counts_final['proportion'] = Editors_Country_counts_final['count'] / total_count 
display(Editors_Country_counts_final)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
# display(Scopus_data_allyear_counts_final)  

# Merge DataFrames
merged_df = pd.merge(Editors_Country_counts_final,
                     Scopus_data_allyear_counts_final, 
                                               left_on="Editors_Country_lowercase_clean", 
                                               right_on="Country_clean", 
                                               suffixes=('_editors', '_scopus'))
display(merged_df)

# %% [markdown]
# ## Ratio of editor counts to publication counts by country

# %%
'''Compute the ratio of editor counts to publication counts (including the raw data)'''
import numpy as np

merged_df['ratio'] = merged_df['count'] / merged_df['countAll']
merged_df['ratio'] = np.where(merged_df['Editors_Country_lowercase_clean'].isnull() |
                              merged_df['Country_clean'].isnull(),
                              np.nan,
                              merged_df['ratio'])

display(merged_df)

# %%
'''Compute the world average'''
import pandas as pd

# Sum over Scopus_data_allyear_counts_final (after country-name cleaning)
sum_of_Scopus = Scopus_data_allyear_counts_final["countAll"].sum()
print("Sum of Scopus:", sum_of_Scopus)

# Sum over merged_df (after country-name cleaning)
sum_of_Editors_all = merged_df["count"].sum()
print("Sum of Editors:", sum_of_Editors_all)

# Compute the world average
EDITOR_PUBLISH_RATION_WORLD_ALL = sum_of_Editors_all/sum_of_Scopus
print(EDITOR_PUBLISH_RATION_WORLD_ALL)

# %%
'''Compute RCA'''
merged_df["RCA"] = merged_df["ratio"] / EDITOR_PUBLISH_RATION_WORLD_ALL

# Keep only countries with publication count >= 100
merged_df100 = merged_df[merged_df['countAll']>=100]

display(merged_df)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject1_RCA_Regression/修复补充-250504/results'
merged_df100.to_csv(os.path.join(save_path, '1-编辑人次-RCA-merged100_RCA_editor_all.csv'), index=False)


