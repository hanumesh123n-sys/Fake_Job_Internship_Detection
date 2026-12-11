import pandas as pd

data = pd.read_csv("dataset/fake_job_postings.csv")

print("Original Dataset:", data.shape)

data = data[[
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits",
    "fraudulent"
]].copy()

data["text"] = (
    data["title"].fillna("") + " " +
    data["company_profile"].fillna("") + " " +
    data["description"].fillna("") + " " +
    data["requirements"].fillna("") + " " +
    data["benefits"].fillna("")
)

data = data[data["text"].str.strip() != ""]

data = data.drop_duplicates()
data = data[["text", "fraudulent"]]

data.to_csv("dataset/cleaned_jobs.csv", index=False)

print("\nData Cleaning Completed!")
print("Cleaned Dataset:", data.shape)
print("\nClass Distribution:")
print(data["fraudulent"].value_counts())
print("\nSaved as dataset/cleaned_jobs.csv")