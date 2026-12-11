🛡️ AI-Based Fake Job & Internship Scam Detection System

1. Project Overview

This project is a Machine Learning and Natural Language Processing based web application that identifies potentially fraudulent job postings and internship offers.

Users can enter job descriptions and receive a prediction indicating whether the offer is potentially fake or genuine.

2. Project Objectives

- Detect fraudulent job and internship postings.
- Help job seekers identify suspicious offers.
- Analyse job descriptions using NLP.
- Provide scam risk scores and suspicious indicators.
- Offer an easy-to-use web application.

3. Technologies Used

- Python
- Machine Learning
- Random Forest Classifier
- Natural Language Processing (NLP)
- TF-IDF Vectorization
- Streamlit
- Pandas
- NumPy
- Scikit-learn

4. Main Features

1. Job and internship scam detection.
2. Genuine job prediction.
3. Scam probability score.
4. Low, Medium and High risk classification.
5. Suspicious keyword detection.
6. URL analysis.
7. Prediction history.
8. Detection dashboard.
9. CSV history download.

5. Project Structure

- app.py – Streamlit web application.
- predict.py – Job prediction.
- train_model.py – Model training.
- preprocess.py – Dataset preprocessing.
- model.pkl – Trained ML model.
- tfidf.pkl – TF-IDF vectorizer.
- requirements.txt – Python dependencies.
- dataset/ – Project dataset.

6. Installation and Execution

Step 1: Activate virtual environment

.\venv\Scripts\Activate.ps1

Step 2: Install dependencies

pip install -r requirements.txt

Step 3: Train the model

python train_model.py

Step 4: Run the website

streamlit run app.py

7. Project Workflow

1. User enters a job description.
2. Text is converted into TF-IDF features.
3. Random Forest analyses the input.
4. The system predicts Scam or Genuine.
5. Risk score and suspicious indicators are displayed.
6. Results are stored in prediction history.

8. Future Enhancements

- Screenshot scanning using OCR.
- PDF analysis report.
- Company verification.
- Multi-language support.
- Advanced URL security checking.
- Online deployment.

9. Disclaimer

The system provides machine-learning estimates. Its predictions are not proof that a job offer is genuine or fraudulent. Users should independently verify employers and job offers.