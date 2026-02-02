# %% [markdown]
# # Reviewer assignment counts RCA — All data

# %%
# Read the saved Parquet file
filtered_data = spark.read.format("parquet").load("/Workspace/Projects/proj_1082_prw_003/sandbox/primaryObject3_manuscript/results/data/filtered_data.snappy.parquet")

# Check dataset size (number of rows)
row_count = filtered_data.count()
print(f"Dataset size (rows): {row_count}")

# %%


# %% [markdown]
# ## Total reviewer assignment counts by country

# %%
'''Extract the required fields'''
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, col

exploded_data = filtered_data.select("ManuscriptNumberHashed", explode("Reviewers").alias("Reviewers"))
row_count = exploded_data.count()
print("Number of rows in exploded_data:", row_count)
Reviewers_Country_df = exploded_data.select("ManuscriptNumberHashed", col("Reviewers.Country").alias("Reviewers_Country"))
row_count = Reviewers_Country_df.count()
print("Number of rows in Reviewers_Country_df:", row_count)
Reviewers_Country_df.show(truncate=False)

# %%
'''Count unique values'''
from pyspark.sql.functions import expr

# Convert values in "Reviewers_Country" to title case (capitalize the first letter of each word)
Reviewers_Country_df = Reviewers_Country_df.withColumn("Reviewers_Country_lowercase", expr("initcap(Reviewers_Country)")) 

# Group and count
Reviewers_Country_counts = Reviewers_Country_df.groupBy("Reviewers_Country_lowercase").count()
print("Number of rows in Reviewers_Country_counts:", Reviewers_Country_counts.count())
display(Reviewers_Country_counts)

# %%
'''Sort the unique-value counts'''
Reviewers_Country_counts_sorted = Reviewers_Country_counts.orderBy("Reviewers_Country_lowercase")
display(Reviewers_Country_counts_sorted)

# %%
'''Country name cleaning with dataprep'''
from dataprep.clean import clean_country
Reviewers_Country_counts_sorted_pandas = Reviewers_Country_counts_sorted.toPandas()
Reviewers_Country_counts_sorted_pandas = clean_country(Reviewers_Country_counts_sorted_pandas, "Reviewers_Country_lowercase")
Reviewers_Country_counts_sorted_pandas = Reviewers_Country_counts_sorted_pandas.sort_values(by='Reviewers_Country_lowercase')
Reviewers_Country_counts_sorted_pandas = Reviewers_Country_counts_sorted_pandas.reset_index(drop=True)
print(type(Reviewers_Country_counts_sorted_pandas))
print("Number of rows in Reviewers_Country_counts_sorted_pandas:", Reviewers_Country_counts_sorted_pandas.count())
display(Reviewers_Country_counts_sorted_pandas)

'''Handle cases where clean_country fails'''
import pandas as pd
import numpy as np

def fill_nan_with_country(df):
    for index, row in df.iterrows():
        if pd.isna(row['Reviewers_Country_lowercase_clean']):
            df.at[index, 'Reviewers_Country_lowercase_clean'] = row['Reviewers_Country_lowercase']
    return df

fill_nan_with_country(Reviewers_Country_counts_sorted_pandas)
display(Reviewers_Country_counts_sorted_pandas)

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
'''Apply corrections to Reviewers_Country_counts_sorted_pandas'''
i = country_correct(Reviewers_Country_counts_sorted_pandas,"Reviewers_Country_lowercase_clean") 
i = country_correct_Reviewers(Reviewers_Country_counts_sorted_pandas,"Reviewers_Country_lowercase_clean",i)
display(Reviewers_Country_counts_sorted_pandas)

# %%
Reviewers_Country_counts_sorted_pandas = Reviewers_Country_counts_sorted_pandas.dropna(subset=['Reviewers_Country_lowercase_clean'])
Reviewers_Country_counts_final = Reviewers_Country_counts_sorted_pandas.groupby('Reviewers_Country_lowercase_clean', as_index=False)['count'].sum() 
Reviewers_Country_counts_final = Reviewers_Country_counts_final.sort_values(by='count', ascending=False)
display(Reviewers_Country_counts_final)

# %%
'''Compute proportions'''
import pandas as pd

total_count = Reviewers_Country_counts_final['count'].sum() 
Reviewers_Country_counts_final['proportion'] = Reviewers_Country_counts_final['count'] / total_count 
display(Reviewers_Country_counts_final)

# %%
'''Read'''
import pandas as pd
Scopus_data_allyear_counts_final = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/results/Scopus_data_allyear_counts_final.csv')
# display(Scopus_data_allyear_counts_final)  

# Merge DataFrames
merged_df = pd.merge(Reviewers_Country_counts_final,
                     Scopus_data_allyear_counts_final, 
                                               left_on="Reviewers_Country_lowercase_clean", 
                                               right_on="Country_clean", 
                                               suffixes=('_Reviewers', '_scopus'))
display(merged_df)

# %% [markdown]
# ## Ratio of reviewer counts to publication counts by country

# %%
'''Compute the ratio of reviewer counts to publication counts (including the raw data)'''
import numpy as np

merged_df['ratio'] = merged_df['count'] / merged_df['countAll']
merged_df['ratio'] = np.where(merged_df['Reviewers_Country_lowercase_clean'].isnull() |
                              merged_df['Country_clean'].isnull(),
                              np.nan,
                              merged_df['ratio'])

display(merged_df)

# %%
'''Compute the world average'''
import pandas as pd

sum_of_Scopus = Scopus_data_allyear_counts_final["countAll"].sum()
print("Sum of Scopus:", sum_of_Scopus)

sum_of_Reviewers_all = merged_df["count"].sum()
print("Sum of Reviewers:", sum_of_Reviewers_all)

# Compute the world average
Reviewer_PUBLISH_RATION_WORLD_ALL = sum_of_Reviewers_all/sum_of_Scopus
print(Reviewer_PUBLISH_RATION_WORLD_ALL)

# %%
'''Compute RCA'''
merged_df["RCA"] = merged_df["ratio"] / Reviewer_PUBLISH_RATION_WORLD_ALL

# Keep only countries with publication count >= 100
merged_df100 = merged_df[merged_df['countAll']>=100]

display(merged_df)

'''Save'''
import os
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject1_RCA_Regression/修复补充-250504/results'
merged_df100.to_csv(os.path.join(save_path, '2-审稿人次-RCA-merged100_RCA_Reviewer_all.csv'), index=False)
