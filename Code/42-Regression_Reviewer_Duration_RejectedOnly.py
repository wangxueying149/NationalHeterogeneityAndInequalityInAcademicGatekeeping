# %% [markdown]
# # Reviewer editing time RCA regression

# %% [markdown]
# ## 1 Data loading

# %%
'''Load data — rca'''
import pandas as pd

# All samples
file_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/22-审稿时长-merged_df100_Reviewers_speed_rejected.csv'
Reviewers_time_rca_rejected = pd.read_csv(file_path)
print(Reviewers_time_rca_rejected.head())  # Display the first few rows

'''Load data — related variables'''
rca_collected_data = pd.read_csv('/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject1_RCA_Regression/rca_collected_data_manual_processed.csv')
print(rca_collected_data.columns)
display(rca_collected_data)  

# %%
'''Merge data'''

import numpy as np

# Merge, keeping all rows from Reviewers_time_rca_rejected
Speed_Reviewer_rejected = pd.merge(Reviewers_time_rca_rejected, rca_collected_data, 
                     left_on='Reviewers_Country_lowercase_clean', right_on='country_clean', how='left')

Speed_Reviewer_rejected = Speed_Reviewer_rejected[['Reviewers_Country_lowercase_clean', 'speed', 
       '2018 GDP (constant 2015 US$)',
       '2018 Government expenditure on education, total (% of GDP)',
       '2018 Government expenditure on education, total (% of government expenditure)',
       '2018 Research and development expenditure (% of GDP)',
       '2018 Researchers in R&D (per million people)',
       '2018 Human Development Index (HDI)', 'culture_dimension_pdi',
       'culture_dimension_idv', 'culture_dimension_mas',
       'culture_dimension_uai', 'culture_dimension_ltowvs',
       'culture_dimension_ivr', # 'LanguagesOfficialOrNationrejectedanguage',
       'LanguagesGroup', 'Surface area (sq. km) 2018',
       'Land area (sq. km) 2018', 'Forest area (% of land area) 2018',
       'Agricultural land (% of land area) 2018',
       'Threatened species(Mammals) 2018', 'Threatened species(Birds) 2018',
       'Threatened species(Fishes) ', 'Threatened species(Higher plants) 2018',
       'Terrestrial protected areas(% of total land area) 2022',
       'Marine protected areas(% of territorial waters)2022',
       'VoiceAndAccountability 2018 Estimate',
       'PoliticalStabilityNoViolence 2018 Estimate',
       'GovernmentEffectiveness 2018 Estimate',
       'RegulatoryQuality 2018 Estimate', 'RuleOfLaw 2018 Estimate',
       'ControlOfCorruption 2018 Estimate', 'Openness Index']]

# Handle anomalies
Speed_Reviewer_rejected = Speed_Reviewer_rejected.replace('..',np.nan)
Speed_Reviewer_rejected['Threatened species(Higher plants) 2018'] = Speed_Reviewer_rejected['Threatened species(Higher plants) 2018'].replace(',', '', regex=True)
# Display the merged DataFrame
display(Speed_Reviewer_rejected)
display(Speed_Reviewer_rejected.describe())

# %%
'''Find columns that contain values that cannot be converted to float'''
import pandas as pd

# Define a function to find columns that contain values that cannot be converted to float
def find_non_convertible_columns(df):
    non_convertible_columns = []
    for column in df.columns:
        try:
            df[column].astype(float)
        except ValueError:
            non_convertible_columns.append(column)
    return non_convertible_columns

# Find columns that contain values that cannot be converted to float
problematic_columns = find_non_convertible_columns(Speed_Reviewer_rejected)

print("Columns that cannot be converted to float:", problematic_columns)

# %% [markdown]
# ## 2 Data processing
# 
# 

# %%
import pandas as pd

# Ensure column types are numeric and handle missing values
Speed_Reviewer_rejected['2018 GDP (constant 2015 US$)'] = pd.to_numeric(Speed_Reviewer_rejected['2018 GDP (constant 2015 US$)'], errors='coerce')
# Speed_Reviewer_rejected = Speed_Reviewer_rejected.dropna(subset=['2018 GDP (constant 2015 US$)'])

# Sort by GDP
Speed_Reviewer_rejected = Speed_Reviewer_rejected.sort_values(by='2018 GDP (constant 2015 US$)').reset_index(drop=True)

# Compute quartiles
Q1 = Speed_Reviewer_rejected['2018 GDP (constant 2015 US$)'].quantile(0.25)
Median = Speed_Reviewer_rejected['2018 GDP (constant 2015 US$)'].median()
Q3 = Speed_Reviewer_rejected['2018 GDP (constant 2015 US$)'].quantile(0.75)

# Define the grouping function
def gdp_to_category(gdp):
    if gdp <= Q1:
        return 'Low GDP'
    elif Q1 < gdp <= Median:
        return 'Lower GDP'
    elif Median < gdp <= Q3:
        return 'Medium GDP'
    else:
        return 'High GDP'

# Apply the grouping function
Speed_Reviewer_rejected['GDP Category'] = Speed_Reviewer_rejected['2018 GDP (constant 2015 US$)'].apply(gdp_to_category)

# Encode categories
Speed_Reviewer_rejected['GDP Category Code'] = Speed_Reviewer_rejected['GDP Category'].map({'Low GDP': 1, 'Lower GDP': 2, 'Medium GDP': 3, 'High GDP': 4})

# Show results
display(Speed_Reviewer_rejected)

# %%
Speed_Reviewer_rejected['GDP Category'].value_counts()

# %% [markdown]
# ### Variable name conversion

# %%
columns_to_test = ['speed',
       'GDP Category Code',
       '2018 Government expenditure on education, total (% of GDP)',
       '2018 Research and development expenditure (% of GDP)',
       '2018 Human Development Index (HDI)',
        'culture_dimension_pdi',
       'culture_dimension_idv', 
       'culture_dimension_mas',
       'culture_dimension_uai', 
       'culture_dimension_ltowvs',
       'culture_dimension_ivr',
       'LanguagesGroup', 
    #    'Surface area (sq. km) 2018',
    #    'Threatened species(Mammals) 2018', 
       'VoiceAndAccountability 2018 Estimate',
       'PoliticalStabilityNoViolence 2018 Estimate',
       'GovernmentEffectiveness 2018 Estimate',
       'RegulatoryQuality 2018 Estimate',
       'RuleOfLaw 2018 Estimate',
       'ControlOfCorruption 2018 Estimate',
        'Openness Index']

column_mapping = {
    'GDP Category Code': 'GDP',
    '2018 Government expenditure on education, total (% of GDP)': 'Education_Expenditure',
    '2018 Research and development expenditure (% of GDP)': 'RnD_Expenditure',
    '2018 Human Development Index (HDI)': 'HDI',
    'culture_dimension_pdi': 'Culture_PDI',
    'culture_dimension_idv': 'Culture_IDV',
    'culture_dimension_mas': 'Culture_MAS',
    'culture_dimension_uai': 'Culture_UAI',
    'culture_dimension_ltowvs': 'Culture_LTOWVS',
    'culture_dimension_ivr': 'Culture_IVR',
    'LanguagesGroup': 'Languages_Group',
    # 'Surface area (sq. km) 2018': 'Surface_Area',
    'VoiceAndAccountability 2018 Estimate': 'Voice_Accountability',
    'PoliticalStabilityNoViolence 2018 Estimate': 'Political_Stability',
    'GovernmentEffectiveness 2018 Estimate': 'Government_Effectiveness',
    'RegulatoryQuality 2018 Estimate': 'Regulatory_Quality',
    'RuleOfLaw 2018 Estimate': 'Rule_Law',
    'ControlOfCorruption 2018 Estimate': 'Control_Corruption',
    'Openness Index': 'Openness_Index'
}

# Rename columns in the DataFrame
Speed_Reviewer_rejected = Speed_Reviewer_rejected[columns_to_test].rename(columns=column_mapping)
print(Speed_Reviewer_rejected.columns)
print(Speed_Reviewer_rejected.shape)

Speed_Reviewer_rejected['Education_Expenditure'] = pd.to_numeric(
    Speed_Reviewer_rejected['Education_Expenditure'], errors='coerce')
Speed_Reviewer_rejected['RnD_Expenditure'] = pd.to_numeric(
    Speed_Reviewer_rejected['RnD_Expenditure'], errors='coerce')

# %% [markdown]
# ### Keep finite values only

# %%
import numpy as np

# Keep rows where ratio_speed is finite
Speed_Reviewer_rejected = Speed_Reviewer_rejected[np.isfinite(Speed_Reviewer_rejected['speed'])]

# %% [markdown]
# ## 3 Dependent-variable distribution and regression model selection

# %% [markdown]
# ### Dependent-variable distribution

# %%
display(Speed_Reviewer_rejected.describe().reset_index())

import matplotlib.pyplot as plt

# Assume you have already imported and read the dataframe Speed_Reviewer_rejected
# Speed_Reviewer_rejected = pd.read_csv('your_file.csv')

# Plot the editing time distribution
plt.figure(figsize=(10, 6))
plt.hist(Speed_Reviewer_rejected['speed'], bins=30, edgecolor='black', alpha=0.7)
plt.title('Distribution of Editing Time')
plt.xlabel('Editing Time')
plt.ylabel('Frequency')
plt.grid(True)
plt.show()

import matplotlib.pyplot as plt
import seaborn as sns

# Assume you have already imported and read the dataframe Speed_Reviewer_rejected
# Speed_Reviewer_rejected = pd.read_csv('your_file.csv')

# Plot the density curve of the editing time distribution
plt.figure(figsize=(10, 6))
sns.kdeplot(Speed_Reviewer_rejected['speed'], shade=True)
plt.title('Distribution of Editing Time')
plt.xlabel('Editing Time')
plt.ylabel('Density')
plt.grid(True)
plt.show()



# %%
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Create the figure
plt.figure(figsize=(10, 6))

# Set font size
plt.rcParams.update({'font.size': 22})

# Plot the editing time density curve and adjust color and transparency
sns.kdeplot(Speed_Reviewer_rejected['speed'], shade=False, label='Density Plot', color='#f2855d', alpha=1)

# Set title and labels
plt.title("Distribution of Editing Time", fontsize=26)
plt.xlabel('Editing Time', fontsize=24)
plt.ylabel('Probability', fontsize=24)

# Show legend
# plt.legend()

# Show grid
plt.grid(False)

# Save the figure
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/images/42-审稿时长-Reviewers_RCA_rejected_密度图.png'
plt.savefig(save_path, bbox_inches='tight')

# Show the plot
plt.show()

# %% [markdown]
# ### Normality

# %%
# Normality test
import scipy.stats as stats


# Extract the speed column
speed_values = Speed_Reviewer_rejected['speed'].dropna()

# Perform the Shapiro-Wilk test
shapiro_test = stats.shapiro(speed_values)
print(f'Shapiro-Wilk Test: W={shapiro_test.statistic}, p-value={shapiro_test.pvalue}')

# Interpret the result
if shapiro_test.pvalue > 0.05:
    print("The data are normally distributed")
else:
    print("The data are not normally distributed")

# %%
'''After log transform'''
import numpy as np
# Extract the speed column and apply a log transform
Speed_Reviewer_rejected['log_speed'] = np.log(Speed_Reviewer_rejected['speed'].replace(0, np.nan)).dropna()
# Check the distribution

# Plot the log_speed distribution
plt.figure(figsize=(10, 6))
plt.hist(Speed_Reviewer_rejected['log_speed'], bins=30, edgecolor='black', alpha=0.7)
plt.title('Distribution of log_speed')
plt.xlabel('log_speed')
plt.ylabel('Frequency')
plt.grid(True)
plt.show()

import matplotlib.pyplot as plt
import seaborn as sns

# Plot the density curve of the log_speed distribution
plt.figure(figsize=(10, 6))
sns.kdeplot(Speed_Reviewer_rejected['log_speed'], shade=True)
plt.title('Distribution of log_speed')
plt.xlabel('log_speed')
plt.ylabel('Density')
plt.grid(True)
plt.show()

# Extract the log_speed column
log_speed_values = Speed_Reviewer_rejected['log_speed'].dropna()

# Perform the Shapiro-Wilk test
shapiro_test = stats.shapiro(log_speed_values)
print(f'Shapiro-Wilk Test: W={shapiro_test.statistic}, p-value={shapiro_test.pvalue}')

# Interpret the result
if shapiro_test.pvalue > 0.05:
    print("The data are normally distributed")
else:
    print("The data are not normally distributed")

# %% [markdown]
# ### QQ plot — Inverse Gaussian distribution

# %%
import numpy as np
import scipy.stats as stats
import matplotlib.pyplot as plt

# Generate sample data: assume a positive, continuous, right-skewed variable
# For example, generate a sample size from an inverse Gaussian distribution
data = Speed_Reviewer_rejected['speed']

# Plot the QQ plot of the data against the inverse Gaussian distribution
fig, ax = plt.subplots()
stats.probplot(data, dist="invgauss", sparams=(1,), plot=ax)
ax.set_title('QQ Plot of Data Against Inverse Gaussian Distribution')
plt.show()


# %% [markdown]
# ## 4 Descriptive statistics and correlation matrix

# %% [markdown]
# ### Descriptive statistics

# %%
!pip install openpyxl

# %%
Speed_Reviewer_describe = Speed_Reviewer_rejected[['speed',
                'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']].describe()
print(Speed_Reviewer_describe)
print(Speed_Reviewer_describe)

# # Save — export to an Excel file
# excel_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/42-审稿时长-Reviewers_time_Speed_describe_rejected.xlsx' # Specify file path and name
# Speed_Reviewer_describe.to_excel(excel_path, index=True)

# print(f"Speed_Reviewer_describe results have been exported to {excel_path}")

# %% [markdown]
# ### Correlation matrix

# %%
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np

# Select columns to test
columns_to_test = [
                #  'Speed', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                  ]

import copy
corr_list = copy.deepcopy(columns_to_test)
corr_list.insert(0, 'speed')
data_to_test = Speed_Reviewer_rejected[corr_list]
data_to_test.rename(columns={'speed': 'Editing_Time'}, inplace=True)

# Compute the correlation matrix
correlation_matrix = data_to_test.corr()

# Create a mask to hide the upper-right half
mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))

# Set figure size
plt.figure(figsize=(10, 8))
# Set font size
plt.rcParams.update({'font.size': 10})

# Draw a heatmap with seaborn, applying the mask and colormap
heatmap = sns.heatmap(correlation_matrix, mask=mask, annot=True, fmt=".2f", cmap='coolwarm', vmin=-1, vmax=1)

# Set title and labels
plt.title("Correlation Heatmap of Editing Time", fontsize=26)


# Set x-axis label rotation and alignment
plt.xticks(rotation=45, ha='right', fontsize=20)  # ha='right' ensures right alignment

# Set y-axis label alignment
plt.yticks(rotation=0, ha='right', fontsize=20)  # ha='right' ensures right alignment

# Save the figure
save_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/42-审稿时长-Reviewers_Speed_rejected_相关性矩阵.png'
plt.savefig(save_path, bbox_inches='tight')

# Show the heatmap
plt.show()


# %% [markdown]
# ## 5 Bartlett’s test and KMO

# %%
'''Bartlett’s test'''
import pandas as pd
import numpy as np
from scipy.stats import bartlett

# Assume merged_df is the merged DataFrame
# Extract numeric columns for Bartlett’s test
columns_to_test = [
   'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                 
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                  ]

# Process data: convert non-numeric to NaN, and cast all columns to float
for col in columns_to_test:
    Speed_Reviewer_rejected[col] = pd.to_numeric(Speed_Reviewer_rejected[col], errors='coerce')

# Keep rows with these columns and no missing values
filtered_data = Speed_Reviewer_rejected[columns_to_test].dropna()

# Perform Bartlett’s test
statistic, p_value = bartlett(*[filtered_data[col] for col in columns_to_test])

# Print Bartlett’s test statistic and p-value (formatted to 4+ decimals)
print(f"Bartlett's test statistic: {statistic:.4f}")
print(f"Bartlett's test p-value: {p_value:.4f}")


# %%
!pip install factor_analyzer

# %%
'''KMO test'''
import pandas as pd
import numpy as np
from factor_analyzer import calculate_kmo
from sklearn.preprocessing import StandardScaler

# Extract numeric columns for the KMO test
# columns_to_test = [
#                   'GDP', 
#                   'Education_Expenditure', 
#                   'RnD_Expenditure', 
#                   'HDI',
#                   'Culture_PDI', 
#                   'Culture_IDV', 
#                   'Culture_MAS', 
#                   'Culture_UAI',
#                   'Culture_LTOWVS', 
#                   'Culture_IVR', 
#                   'Languages_Group', 
#                   'Surface_Area',
#                   'Political_Stability', 
#                   'Openness_Index']
columns_to_test = [
                 'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                 
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                  ]

# Process data: convert non-numeric to NaN, and cast all columns to float
for col in columns_to_test:
    Speed_Reviewer_rejected[col] = pd.to_numeric(Speed_Reviewer_rejected[col], errors='coerce')

# Keep rows with these columns and no missing values
filtered_data = Speed_Reviewer_rejected[columns_to_test].dropna()

# # Check whether the filtered data is empty
# if filtered_data.empty:
#     raise ValueError("Filtered data is empty. Please check the input data for valid numeric values.")

# # Standardize data
# scaler = StandardScaler()
# scaled_data = scaler.fit_transform(filtered_data)

# Run the KMO test
kmo_rejected, kmo_model = calculate_kmo(filtered_data)

# Print KMO test results
print(f"KMO test statistic for each variable: {kmo_rejected}")
print(f"KMO test statistic for the overall dataset: {kmo_model:.4f}")

# %% [markdown]
# ## 6 Select variables — Inverse Gaussian regression

# %%
!pip install statsmodels

# %% [markdown]
# ### Group 0 — only control variables and y

# %%
'''Regression'''

# Select variables for regression
columns_to_reg = [
  'speed',
                  # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  # 'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
               'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                ]

reg_data = Speed_Reviewer_rejected[columns_to_reg]  


# Print column names
print(reg_data.shape)
print(reg_data.columns)

'''Data processing'''

for column in ['speed',
                  # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  # 'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']:
    reg_data[column] = pd.to_numeric(reg_data[column], errors='coerce')

print(reg_data.dtypes)

'''Regression'''

import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import glm

# Assume reg_data is your DataFrame containing dependent and independent variables
# Make sure you use appropriate DataFrame and variable names

# Build the model formula
formula = 'speed ~ GDP + Education_Expenditure + RnD_Expenditure + HDI +  Voice_Accountability + Political_Stability + Government_Effectiveness + Regulatory_Quality + Rule_Law + Control_Corruption'
#   Languages_Group + Culture_PDI + Culture_IDV + Culture_MAS + Culture_UAI + Culture_LTOWVS + Culture_IVR  +

# Example of the link function
link = sm.families.links.log()

# Build and fit an InverseGaussian regression model
model1 = glm(formula, data=reg_data, family=sm.families.InverseGaussian(link=link)).fit(cov_type='HC3')  # HC3: further adjusts leverage-point influence, suitable for small samples.

# Print regression results
display(model1.summary())




# %%
'''White test'''
from statsmodels.stats.diagnostic import het_white

test_statistic, p_value, f_statistic, f_p_value = het_white(model1.resid_response, model1.model.exog)

print(f"Test Statistic: {test_statistic}")
print(f"p-Value: {p_value}")

# %%
'''VIF test'''
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# Ensure df contains only independent variables
# Select independent variables
reg_data_independence = reg_data[[
                  # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  # 'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']]  
reg_data_independence = reg_data_independence.dropna()

# Add a constant term for intercept VIF
X = add_constant(reg_data_independence)

# Create a DataFrame to store VIF scores
vif_data = pd.DataFrame()
vif_data["feature"] = X.columns

# Compute VIF score for each variable
vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]

print(vif_data)


# %% [markdown]
# ### Group 1 — language + controls + y

# %%
'''Regression'''

# Select variables for regression
columns_to_reg = ['speed',
                   # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']


reg_data = Speed_Reviewer_rejected[columns_to_reg]  


# Print the updated column names to see the effect
print(reg_data.shape)
print(reg_data.columns)

'''Data processing'''

for column in  ['speed',
                  # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']:
    reg_data[column] = pd.to_numeric(reg_data[column], errors='coerce')

print(reg_data.dtypes)

'''Regression'''

import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import glm

# Assume reg_data is your DataFrame containing dependent and independent variables
# Make sure you use appropriate DataFrame and variable names

# Build the model formula
formula = 'speed ~ GDP + Education_Expenditure + RnD_Expenditure + HDI + Languages_Group  + Voice_Accountability + Political_Stability + Government_Effectiveness + Regulatory_Quality + Rule_Law + Control_Corruption'
#     + Culture_PDI + Culture_IDV + Culture_MAS + Culture_UAI + Culture_LTOWVS + Culture_IVR 

# Example of the link function
link = sm.families.links.log()

# Build and fit an InverseGaussian regression model
model2 = glm(formula, data=reg_data, family=sm.families.InverseGaussian(link=link)).fit(cov_type='HC3')  # HC3: further adjusts leverage-point influence, suitable for small samples.

# Print regression results
display(model2.summary())




# %%
'''White test'''
from statsmodels.stats.diagnostic import het_white

test_statistic, p_value, f_statistic, f_p_value = het_white(model2.resid_response, model2.model.exog)

print(f"Test Statistic: {test_statistic}")
print(f"p-Value: {p_value}")

# %%
'''VIF test'''
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# Ensure df contains only independent variables
# Select independent variables
reg_data_independence = reg_data[[
                   # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']]  
reg_data_independence = reg_data_independence.dropna()

# Add a constant term for intercept VIF
X = add_constant(reg_data_independence)

# Create a DataFrame to store VIF scores
vif_data = pd.DataFrame()
vif_data["feature"] = X.columns

# Compute VIF score for each variable
vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]

print(vif_data)


# %% [markdown]
# ### Group 2 — culture + controls + y

# %%
'''Regression'''

# Select variables for regression
columns_to_reg = ['speed',
                   'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                #   'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']


reg_data = Speed_Reviewer_rejected[columns_to_reg]  

# Print the updated column names to see the effect
print(reg_data.shape)
print(reg_data.columns)

'''Data processing'''

for column in ['speed',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                #   'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption']:
    reg_data[column] = pd.to_numeric(reg_data[column], errors='coerce')

print(reg_data.dtypes)

'''Regression'''

import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import glm

# Assume reg_data is your DataFrame containing dependent and independent variables
# Make sure you use appropriate DataFrame and variable names

# Build the model formula
formula = 'speed ~ GDP + Education_Expenditure + RnD_Expenditure + HDI + Culture_PDI + Culture_IDV + Culture_MAS + Culture_UAI + Culture_LTOWVS + Culture_IVR  + Voice_Accountability + Political_Stability + Government_Effectiveness + Regulatory_Quality + Rule_Law + Control_Corruption'
#     + Languages_Group

# Example of the link function
link = sm.families.links.log()

# Build and fit an InverseGaussian regression model
model3 = glm(formula, data=reg_data, family=sm.families.InverseGaussian(link=link)).fit(cov_type='HC3')  # HC3: further adjusts leverage-point influence, suitable for small samples.

# Print regression results
display(model3.summary())




# %%
'''White test'''
from statsmodels.stats.diagnostic import het_white

test_statistic, p_value, f_statistic, f_p_value = het_white(model3.resid_response, model3.model.exog)

print(f"Test Statistic: {test_statistic}")
print(f"p-Value: {p_value}")

# %%
'''VIF test'''
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# Ensure df contains only independent variables
# Select independent variables
reg_data_independence = reg_data[[
    'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                #   'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
]]  
reg_data_independence = reg_data_independence.dropna()

# Add a constant term for intercept VIF
X = add_constant(reg_data_independence)

# Create a DataFrame to store VIF scores
vif_data = pd.DataFrame()
vif_data["feature"] = X.columns

# Compute VIF score for each variable
vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]

print(vif_data)


# %% [markdown]
# ### Group 3 — all variables

# %%
'''Regression'''

# Select variables for regression
columns_to_reg = [
    'speed',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                  ]

reg_data = Speed_Reviewer_rejected[columns_to_reg]  


# Print the updated column names to see the effect
print(reg_data.shape)
print(reg_data.columns)

'''Data processing'''

for column in ['speed',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                  ]:
    reg_data[column] = pd.to_numeric(reg_data[column], errors='coerce')

print(reg_data.dtypes)

'''Regression'''

import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import glm

# Assume reg_data is your DataFrame containing dependent and independent variables
# Make sure you use appropriate DataFrame and variable names

# Build the model formula
formula = 'speed ~ GDP + Education_Expenditure + RnD_Expenditure + HDI + Languages_Group + Culture_PDI + Culture_IDV + Culture_MAS + Culture_UAI + Culture_LTOWVS + Culture_IVR  + Voice_Accountability + Political_Stability + Government_Effectiveness + Regulatory_Quality + Rule_Law + Control_Corruption'
#   Surface_Area + + Threatened_Species_Mammals  + Openness_Index
# 

# Example of the link function
link = sm.families.links.log()

# Build and fit an InverseGaussian regression model
model4 = glm(formula, data=reg_data, family=sm.families.InverseGaussian(link=link)).fit(cov_type='HC3')  # HC3: further adjusts leverage-point influence, suitable for small samples.

# Print regression results
display(model4.summary())




# %%
'''White test'''
from statsmodels.stats.diagnostic import het_white

test_statistic, p_value, f_statistic, f_p_value = het_white(model4.resid_response, model4.model.exog)

print(f"Test Statistic: {test_statistic}")
print(f"p-Value: {p_value}")

# %%
'''VIF test'''
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# Ensure df contains only independent variables
# Select independent variables
reg_data_independence = reg_data[[
                  # 'GDP', 
                  # 'Education_Expenditure', 
                  # 'RnD_Expenditure', 
                  # 'HDI',
                  # 'Culture_PDI', 
                  # 'Culture_IDV', 
                  # 'Culture_MAS', 
                  # 'Culture_UAI',
                  # 'Culture_LTOWVS', 
                  # 'Culture_IVR', 
                  # 'Languages_Group', 
                  # 'Surface_Area',
                  # 'Political_Stability', 
                  # 'Openness_Index'

                  'GDP', 
                  'Education_Expenditure', 
                  'RnD_Expenditure', 
                  'HDI',
                  'Culture_PDI', 
                  'Culture_IDV', 
                  'Culture_MAS', 
                  'Culture_UAI',
                  'Culture_LTOWVS', 
                  'Culture_IVR', 
                  'Languages_Group', 
                #   'Surface_Area',
                'Voice_Accountability',
                'Political_Stability',
                'Government_Effectiveness',
                'Regulatory_Quality',
                'Rule_Law',
                'Control_Corruption'
                  # 'Openness_Index'
                  ]]  
reg_data_independence = reg_data_independence.dropna()

# Add a constant term for intercept VIF
X = add_constant(reg_data_independence)

# Create a DataFrame to store VIF scores
vif_data = pd.DataFrame()
vif_data["feature"] = X.columns

# Compute VIF score for each variable
vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]

print(vif_data)


# %% [markdown]
# ### Summarize into a three-line table

# %%
# Extract regression results
def extract_results(model):
    results = pd.DataFrame({
        'Coefficient': model.params,
        'Standard Error': model.bse,
        'p-value': model.pvalues
    })
    results['Significance'] = results['p-value'].apply(lambda x: '***' if x < 0.001 else ('**' if x < 0.01 else ('*' if x < 0.05 else '')))
    results['Formatted'] = results.apply(lambda row: f"{row['Coefficient']:.3f}{row['Significance']} ({row['Standard Error']:.4f})", axis=1)
    return results

# Format results and ensure alignment
models = [model1, model2, model3, model4]
results_list = [extract_results(model) for model in models]

# Get the set of all variables
rejected_vars = set()
for results in results_list:
    rejected_vars.update(results.index)

# Order variables in the specified order
ordered_vars = ['GDP', 'Education_Expenditure', 'RnD_Expenditure', 'HDI', 'Voice_Accountability','Political_Stability','Government_Effectiveness','Regulatory_Quality','Rule_Law','Control_Corruption',
                'Languages_Group', 'Culture_PDI', 'Culture_IDV', 'Culture_MAS', 'Culture_UAI', 'Culture_LTOWVS', 'Culture_IVR']

# Ensure all variables are in ordered_vars
ordered_vars = [var for var in ordered_vars if var in rejected_vars]

# Align all results and sort in the specified order
aligned_results = []
for results in results_list:
    aligned_result = pd.DataFrame(index=ordered_vars)
    aligned_result = aligned_result.join(results)
    aligned_results.append(aligned_result)

# Fill missing values
for aligned_result in aligned_results:
    aligned_result.fillna(np.nan, inplace=True)

# Merge results and add N, Log likelihood, chi2
model_stats = {
    'N': [model.nobs for model in models],
    'Log likelihood': [model.llf for model in models],
    'chi2': [model.pearson_chi2 for model in models]
}

merged_results = pd.DataFrame({
    'Variable': aligned_results[0].index,
    'Model 1': aligned_results[0]['Formatted'],
    'Model 2': aligned_results[1]['Formatted'],
    'Model 3': aligned_results[2]['Formatted'],
    'Model 4': aligned_results[3]['Formatted']
}).reset_index(drop=True)

# Add statistic rows
for stat_name, stat_values in model_stats.items():
    stat_row = pd.DataFrame({
        'Variable': [stat_name],
        'Model 1': [stat_values[0]],
        'Model 2': [stat_values[1]],
        'Model 3': [stat_values[2]],
        'Model 4': [stat_values[3]]
    })
    merged_results = pd.concat([merged_results, stat_row], ignore_index=True)

# Save to Excel
excel_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/42-审稿时长-Reviewer_RCA_rejected_results-原始变量.xlsx'
with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
    merged_results.to_excel(writer, index=False, sheet_name='Results')
    # Add more custom formatting settings to meet the three-line table requirements

print(f"Results saved to {excel_path}")

# %% [markdown]
# ## 7 PCA and Inverse Gaussian regression

# %% [markdown]
# ### PCA

# %%
'''Scree plot'''
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import seaborn as sns

# Assume 'filtered_data' is the DataFrame after removing NaN values
# And it has been defined in the previous code

# Standardize data
scaler = StandardScaler()
filtered_data_scaled = scaler.fit_transform(filtered_data)

# Run PCA
pca = PCA()
pca.fit(filtered_data_scaled)

# Get explained variance ratio for each principal component
explained_variance = pca.explained_variance_ratio_

# Plot the scree plot
plt.figure(figsize=(10, 6))
sns.lineplot(x=range(1, len(explained_variance) + 1), y=explained_variance, marker='o')
plt.title('Scree plot')
plt.xlabel('Principal components')
plt.ylabel('Explained variance ratio')
plt.xticks(range(1, len(explained_variance) + 1))
plt.grid(True)
plt.show()


# %%
'''PCA — factor extraction table'''

import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import numpy as np

filtered_data = Speed_Reviewer_rejected[columns_to_test].dropna() # ValueError: Input contains NaN, infinity or a value too large for dtype('float64').

# Standardize data
scaler = StandardScaler()
filtered_data_scaled = scaler.fit_transform(filtered_data)

print(filtered_data_scaled.shape)

# Initialize PCA model and set number of components to keep
pca = PCA(n_components=min(len(filtered_data.columns), len(filtered_data)))
pca.fit(filtered_data_scaled)

# Extract eigenvalues, explained variance ratios, and cumulative explained variance ratios
eigenvalues = pca.explained_variance_
explained_variance_ratio = pca.explained_variance_ratio_
cumulative_explained_variance_ratio = np.cumsum(explained_variance_ratio)

# Create the same DataFrame as in the figure
factor_numbers = range(1, len(eigenvalues) + 1)
pca_df = pd.DataFrame({
    'Factor No.': factor_numbers,
    'Eigenvalue': eigenvalues,
    'Variance Contribution': explained_variance_ratio,
    'Cumulative Contribution': cumulative_explained_variance_ratio
})

print(pca_df)

# Export to an Excel file
excel_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/42-审稿时长-Reviewer_pca_factorExtraction_results_rejected.xlsx' # Specify file path and name
pca_df.to_excel(excel_path, index=False)

print(f"PCA results have been exported to {excel_path}")

# %%
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from factor_analyzer import Rotator

# Assume 'filtered_data' is the DataFrame after removing NaN values
# And it has been defined in the previous code

# Run PCA
pca = PCA(n_components=5)  # Set the number of principal components to 3
pca.fit(filtered_data_scaled)

# Transform data into lower-dimensional space
filtered_data_pca = pca.transform(filtered_data_scaled)

print(filtered_data_pca.shape)

# Get the loading matrix
loadings = pca.components_.T

# Apply rotation
rotator = Rotator(method='varimax')
rotated_loadings = rotator.fit_transform(loadings)

# Create the same DataFrame as in the figure
variable_names = list(filtered_data.columns)
rotated_df = pd.DataFrame(
    rotated_loadings,
    columns=['PC1', 'PC2', 'PC3', 'PC4', 'PC5'],
    index=variable_names[:rotated_loadings.shape[0]]
)
rotated_df.index.name = 'Variable Name'

# Display the DataFrame
print(rotated_df)

# Export to an Excel file
excel_path = '/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/42-审稿时长-Reviewer_pca_RotationalComponentMatrix_results_rejected.xlsx' # Specify file path and name
rotated_df.to_excel(excel_path, index=True)

print(f"PCA results have been exported to {excel_path}")

# %%
!pip install adjustText

# %%
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt
import seaborn as sns
from adjustText import adjust_text

# Get the loading matrix
loadings = pca.components_.T

# Define variable names
variable_names = list(filtered_data.columns)

# Plot loadings for each principal component
fig, axes = plt.subplots(2, 3, figsize=(18, 12))

for i in range(5):
    ax = axes[i // 3, i % 3]
    sns.scatterplot(x=[f'Variable {j+1}' for j in range(len(variable_names))], y=loadings[:, i], ax=ax, s=100, color='black')
    texts = []
    for j in range(len(variable_names)):
        texts.append(ax.text(j, loadings[j, i], variable_names[j], fontsize=12, ha='right'))
    ax.set_title(f'Principal Component {i+1}', fontsize=16)
    ax.set_xlabel('Variable', fontsize=14)
    ax.set_ylabel(f'Loading of Principal Component {i+1}', fontsize=14)
    ax.set_ylim(-1, 1)
    ax.axhline(0, color='grey', lw=0.5)
    ax.grid(False)
    ax.set_xticklabels([])  # Hide x-axis tick labels
    adjust_text(texts, ax=ax, arrowprops=dict(arrowstyle="-", color='grey', lw=1))

# Hide the 6th subplot
fig.delaxes(axes[1, 2])

# Adjust layout and set global title font size
plt.tight_layout()
plt.savefig('/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/images/42-审稿时长-editor_time_pca_loadings_plot-rejected.png', dpi=300, bbox_inches='tight')  # Save as PNG
# plt.savefig('pca_loadings_plot.pdf', bbox_inches='tight')  # Or save as PDF

plt.show()

# %% [markdown]
# ### Inverse Gaussian regression

# %%
# Convert data format
column_names = ['PC1', 'PC2', 'PC3', 'PC4', 'PC5']
filtered_data_pca_df = pd.DataFrame(filtered_data_pca, columns=column_names)
print(filtered_data_pca_df)
columns_to_pcaRegression = columns_to_test + ['speed']
filtered_data_pca_df['speed'] = Speed_Reviewer_rejected[columns_to_pcaRegression].dropna().reset_index()['speed']
display(filtered_data_pca_df)

# %%
import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import glm


# Build the model formula
formula = 'speed ~ PC1 + PC2 + PC3 + PC4 + PC5' 

# Example of the link function
link = sm.families.links.log()

# Build and fit an InverseGaussian regression model
model = glm(formula, data=filtered_data_pca_df, family=sm.families.InverseGaussian(link=link)).fit(cov_type='HC3')  # HC3: further adjusts leverage-point influence, suitable for small samples.

# Print regression results
display(model.summary())


# %%
import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import glm
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.styles import Font, Alignment

# Assume filtered_data_pca_df has been defined
# Build the model formula
formula = 'speed ~ PC1 + PC2 + PC3 + PC4 + PC5'

# Example of the link function
link = sm.families.links.log()

# Build and fit an InverseGaussian regression model
model = glm(formula, data=filtered_data_pca_df, family=sm.families.InverseGaussian(link=link)).fit(cov_type='HC3')

# Print regression results
summary = model.summary()

# Extract tables from the summary
summary_tables = summary.tables
dfs = [pd.DataFrame(table.data) for table in summary_tables]

# Extract extra information
n_obs = model.nobs
log_likelihood = model.llf
pearson_chi2 = model.pearson_chi2

# Create a new Excel workbook
wb = Workbook()
ws = wb.active
ws.title = "Model Summary"

# Write extra information
extra_info = [
    ["N Observations", n_obs],
    ["Log Likelihood", log_likelihood],
    ["Pearson chi2", pearson_chi2]
]

for row in extra_info:
    ws.append(row)

# Blank line
ws.append([])

# Convert DataFrames into an Excel table
for df in dfs:
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=False), ws.max_row + 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(row=r_idx, column=c_idx, value=value)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            if r_idx == 1 or r_idx == 2:
                cell.font = Font(bold=True)

# Adjust column widths
for col in ws.columns:
    max_length = 0
    column = col[0].column_letter
    for cell in col:
        try:
            if len(str(cell.value)) > max_length:
                max_length = len(cell.value)
        except:
            pass
    adjusted_width = (max_length + 2)
    ws.column_dimensions[column].width = adjusted_width

# Save to an Excel file
wb.save('/Workspace/Projects/proj_1082_prw_003/sandbox/Regression/primaryObject3_Regression/修改补充-20250504/results/42-审稿时长-Reviewer_pca_Regression_results_rejected.xlsx')


# %% [markdown]
# ### VIF

# %%
filtered_data_pca_df.columns

# %%
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

# Ensure df contains only independent variables
# Select independent variables
filtered_data_pca_independence = filtered_data_pca_df[['PC1', 'PC2', 'PC3', 'PC4', 'PC5']]  

# Add a constant term for intercept VIF
X = add_constant(filtered_data_pca_independence)

# Create a DataFrame to store VIF scores
vif_data = pd.DataFrame()
vif_data["feature"] = X.columns

# Compute VIF score for each variable
vif_data["VIF"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]

print(vif_data)


# %% [markdown]
# ### White test

# %%
from statsmodels.stats.diagnostic import het_white

# Assume model is the fitted GLM result
test_statistic, p_value, f_statistic, f_p_value = het_white(model.resid_response, model.model.exog)

print(f"Test Statistic: {test_statistic}")
print(f"p-Value: {p_value}")
