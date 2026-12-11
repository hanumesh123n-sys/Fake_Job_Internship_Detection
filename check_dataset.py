import pandas as pd

# Load the job posting dataset
file_path = "dataset/fake_job_postings.csv"

data = pd.read_csv(file_path)

# Display dataset information
print("\nDATASET LOADED SUCCESSFULLY!")

print("\nDataset Shape:")
print(data.shape)

print("\nColumn Names:")
print(data.columns.tolist())

print("\nFirst 5 Job Postings:")
print(data.head())

print("\nGenuine and Fake Job Counts:")
print(data["fraudulent"].value_counts())

print("\nDataset Information:")
(data.info())
print("\nMissing Values:")
print(data.isnull().sum())

print("\nDuplicate Records:")
print(data.duplicated().sum())

print("\nJob Posting Distribution:")
print(data["fraudulent"].value_counts())

print("\nJob Posting Percentages:")
print(data["fraudulent"].value_counts(normalize=True) * 100)