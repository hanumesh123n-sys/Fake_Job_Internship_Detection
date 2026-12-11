import joblib

# Load trained model and TF-IDF
model = joblib.load("model.pkl")
tfidf = joblib.load("tfidf.pkl")

# Enter a job description
job = input("Enter job description: ")

# Convert text into numerical features
job_vector = tfidf.transform([job])

# Predict
prediction = model.predict(job_vector)

if prediction[0] == 1:
    print("⚠️ This is a FAKE job posting!")
else:
    print("✅ This is a GENUINE job posting!")