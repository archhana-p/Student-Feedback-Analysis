import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set visual style for plots
sns.set_theme(style="whitegrid")

print("==================================================")
print("     STUDENT FEEDBACK ANALYSIS PROJECT")
print("==================================================")

# ==========================================
# STEP 1: GENERATE DATASET
# ==========================================
print("\n[Step 1] Generating mock dataset...")
np.random.seed(42)
num_records = 600

departments = ['Computer Science', 'Electronics', 'Mechanical', 'Business', 'Humanities']
years = ['1st Year', '2nd Year', '3rd Year', '4th Year']

data = {
    'Student_ID': [f'STU{i:04d}' for i in range(1, num_records + 1)],
    'Department': np.random.choice(departments, num_records),
    'Year_of_Study': np.random.choice(years, num_records),
    'Teaching_Quality': np.random.randint(2, 6, num_records),
    'Infrastructure': np.random.randint(1, 6, num_records),
    'Laboratories': np.random.randint(2, 6, num_records),
    'Library_Facilities': np.random.randint(3, 6, num_records),
    'Curriculum_Relevance': np.random.randint(2, 6, num_records),
    'Extracurricular_Activities': np.random.randint(1, 6, num_records)
}

df = pd.DataFrame(data)

# Save raw data to a CSV file (useful for submission proof)
df.to_csv('student_feedback.csv', index=False)
print(f"-> Dataset created successfully with {df.shape[0]} rows and saved as 'student_feedback.csv'.")

# ==========================================
# STEP 2: DATA CLEANING & PREPROCESSING
# ==========================================
print("\n[Step 2] Cleaning data (handling missing values)...")
rating_cols = [
    'Teaching_Quality', 'Infrastructure', 'Laboratories', 
    'Library_Facilities', 'Curriculum_Relevance', 'Extracurricular_Activities'
]

# Artificially introduce a few missing values to demonstrate data cleaning technique
df.loc[10:15, 'Infrastructure'] = np.nan
df.loc[25:28, 'Laboratories'] = np.nan

print("Missing values detected before cleaning:")
print(df[rating_cols].isnull().sum())

# Fill missing values with the median rating for each column using Pandas/NumPy
for col in rating_cols:
    median_val = df[col].median()
    df[col].fillna(median_val, inplace=True)

print("\nMissing values after cleaning:")
print(df[rating_cols].isnull().sum())

# ==========================================
# STEP 3: STATISTICAL ANALYSIS
# ==========================================
print("\n[Step 3] Performing statistical aggregation...")

# Calculate overall average rating per category
overall_means = df[rating_cols].mean().reset_index()
overall_means.columns = ['Category', 'Average_Rating']
overall_means = overall_means.sort_values(by='Average_Rating', ascending=False)

print("\n--- Overall Average Ratings (Scale 1 to 5) ---")
print(overall_means.to_string(index=False))

# Calculate department-wise breakdown
dept_summary = df.groupby('Department')[rating_cols].mean()
print("\n--- Department-Wise Average Ratings ---")
print(dept_summary)

# ==========================================
# STEP 4: DATA VISUALIZATION
# ==========================================
print("\n[Step 4] Generating charts using Matplotlib and Seaborn...")
print("-> Close each pop-up graph window to proceed to the next chart.")

# Figure 1: Overall Average Ratings Bar Plot
plt.figure(figsize=(10, 5))
ax = sns.barplot(x='Average_Rating', y='Category', data=overall_means, palette='Blues_r', hue='Category', legend=False)
plt.title('Overall Student Satisfaction by Category', fontsize=14, fontweight='bold')
plt.xlabel('Mean Rating (Scale 1-5)', fontsize=11)
plt.ylabel('Feedback Category', fontsize=11)
plt.xlim(0, 5)

# Annotate exact numerical values on bars
for p in ax.patches:
    ax.annotate(f"{p.get_width():.2f}", 
                (p.get_width() + 0.1, p.get_y() + p.get_height() / 2.),
                ha='center', va='center', fontsize=10, color='black', xytext=(10, 0),
                textcoords='offset points')

plt.tight_layout()
plt.show()

# Figure 2: Department-Wise Heatmap
plt.figure(figsize=(10, 6))
sns.heatmap(dept_summary, annot=True, cmap='YlGnBu', fmt='.2f', linewidths=.8, vmin=1, vmax=5)
plt.title('Heatmap of Feedback Categories Across Departments', fontsize=14, fontweight='bold')
plt.xlabel('Feedback Parameters', fontsize=11)
plt.ylabel('Department', fontsize=11)
plt.tight_layout()
plt.show()

# Figure 3: Distribution Boxplot Across Parameters
plt.figure(figsize=(12, 6))
df_melted = df.melt(value_vars=rating_cols, var_name='Category', value_name='Rating')
sns.boxplot(x='Category', y='Rating', data=df_melted, palette='Set3')
plt.xticks(rotation=25, ha='right')
plt.title('Spread and Variance of Student Ratings', fontsize=14, fontweight='bold')
plt.xlabel('Feedback Category', fontsize=11)
plt.ylabel('Rating Score', fontsize=11)
plt.tight_layout()
plt.show()

print("\n==================================================")
print(" Project executed successfully! Ready for submission.")
print("==================================================")