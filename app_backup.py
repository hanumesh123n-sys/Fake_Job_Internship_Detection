import streamlit as st
import joblib
import pandas as pd
import re
import os

from datetime import datetime
from urllib.parse import urlparse

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="AI Job Scam Detector",
    page_icon="🛡️",
    layout="wide"
)

# =====================================
# LOAD MACHINE LEARNING MODEL
# =====================================

@st.cache_resource
def load_model():
    model = joblib.load("model.pkl")
    tfidf = joblib.load("tfidf.pkl")
    return model, tfidf


try:
    model, tfidf = load_model()
except Exception as e:
    st.error(f"Unable to load model: {e}")
    st.stop()


# =====================================
# SUSPICIOUS KEYWORDS
# =====================================

suspicious_keywords = [
    "registration fee",
    "processing fee",
    "pay now",
    "security deposit",
    "guaranteed job",
    "no experience required",
    "instant joining",
    "limited seats",
    "pay money",
    "advance payment",
    "job confirmation fee",
    "training fee"
]


# =====================================
# DETECT SUSPICIOUS REASONS
# =====================================

def detect_reasons(text):

    text_lower = text.lower()
    reasons = []

    for keyword in suspicious_keywords:

        if keyword in text_lower:
            reasons.append(
                f"Suspicious keyword detected: {keyword}"
            )

    if re.search(r'₹\s?\d+|\brs\.?\s?\d+', text_lower):
        reasons.append("Payment amount mentioned")

    return reasons


# =====================================
# URL ANALYSIS
# =====================================

def check_urls(text):

    urls = re.findall(
        r'https?://[^\s]+|www\.[^\s]+',
        text
    )

    results = []

    for url in urls:

        if url.startswith("www."):
            url = "http://" + url

        domain = urlparse(url).netloc.lower()

        suspicious = []

        if url.startswith("http://"):
            suspicious.append("Uses unencrypted HTTP")

        if any(short in domain for short in [
            "bit.ly", "tinyurl", "t.co", "cutt.ly"
        ]):
            suspicious.append("URL shortener detected")

        results.append({
            "url": url,
            "warnings": suspicious
        })

    return results


# =====================================
# SAVE PREDICTION HISTORY
# =====================================

def save_history(prediction, probability, risk):

    history_data = {
        "Date": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "Prediction": (
            "SCAM" if prediction == 1 else "GENUINE"
        ),
        "Scam Score": round(probability, 2),
        "Risk Level": risk
    }

    history_file = "history.csv"

    new_data = pd.DataFrame([history_data])

    if os.path.exists(history_file):

        old_data = pd.read_csv(history_file)

        new_data = pd.concat(
            [old_data, new_data],
            ignore_index=True
        )

    new_data.to_csv(
        history_file,
        index=False
    )


# =====================================
# WEBSITE HEADER
# =====================================

st.title("🛡️ AI-Based Fake Job & Internship Scam Detector")

st.write(
    "Detect suspicious job offers and internship messages "
    "using Machine Learning and Natural Language Processing."
)

st.divider()


# =====================================
# SIDEBAR NAVIGATION
# =====================================

st.sidebar.title("🧭 Navigation")

page = st.sidebar.radio(
    "Select Page",
    [
        "Home",
        "Job Scam Detector",
        "Dashboard",
        "Prediction History",
        "About Project"
    ]
)


# =====================================
# HOME PAGE
# =====================================

if page == "Home":

    st.header("Welcome to AI Job Scam Detector")

    st.write(
        "Our system analyses job and internship descriptions "
        "to identify potentially fraudulent opportunities."
    )

    col1, col2, col3 = st.columns(3)

    col1.info("🤖 Machine Learning")
    col2.success("🔍 Scam Detection")
    col3.warning("🛡️ Risk Analysis")

    st.subheader("How It Works")

    st.write("""
    1. Enter a job or internship description.
    2. The system extracts TF-IDF features.
    3. Random Forest analyses the message.
    4. Suspicious keywords and URLs are checked.
    5. Results and risk assessments are displayed.
    """)

    st.subheader("Why Use This System?")

    st.write("""
    - Identifies potentially fake job postings.
    - Detects suspicious payment requests.
    - Checks URLs for basic warning signs.
    - Provides a machine learning scam score.
    - Maintains prediction history.
    """)

    if st.button("Start Detection", type="primary"):
        st.success(
            "Select 'Job Scam Detector' from the sidebar."
        )


# =====================================
# JOB SCAM DETECTOR PAGE
# =====================================

elif page == "Job Scam Detector":

    st.header("🔍 Job & Internship Scam Detection")

    st.write(
        "Paste a job or internship description below "
        "to analyse its authenticity."
    )

    job_text = st.text_area(
        "Enter Job Description",
        height=200,
        placeholder="Paste your job or internship offer here..."
    )

    if st.button("Analyse Job Offer", type="primary"):

        if not job_text.strip():

            st.warning("Please enter a job description.")

        else:

            # MACHINE LEARNING PREDICTION

            job_vector = tfidf.transform([job_text])

            prediction = model.predict(job_vector)[0]

            # SCAM PROBABILITY

            classes = list(model.classes_)

            if 1 not in classes:

                st.error(
                    "The trained model does not contain "
                    "the scam class (1). Check your training labels."
                )
                st.stop()

            scam_index = classes.index(1)

            scam_probability = (
                model.predict_proba(job_vector)[0][scam_index]
                * 100
            )

            # RISK LEVEL

            if scam_probability >= 60:

                risk = "HIGH RISK"

            elif scam_probability >= 30:

                risk = "MEDIUM RISK"

            else:

                risk = "LOW RISK"

            st.divider()

            # PREDICTION RESULT

            st.subheader("📋 Prediction Result")

            if prediction == 1:

                st.error("⚠️ FAKE JOB POSTING DETECTED")

            else:

                st.success("✅ LIKELY GENUINE JOB POSTING")

            col1, col2 = st.columns(2)

            col1.metric(
                "Model Scam Score",
                f"{scam_probability:.2f}%"
            )

            col2.metric(
                "Risk Level",
                risk
            )

            st.progress(int(scam_probability))

            st.caption(
                "This percentage is the model's estimated "
                "scam-class score, not a verified probability "
                "of real-world fraud."
            )

            # SUSPICIOUS INDICATORS

            st.subheader("🚨 Suspicious Indicators")

            reasons = detect_reasons(job_text)

            if reasons:

                for reason in reasons:

                    st.warning(reason)

            else:

                st.info(
                    "No predefined suspicious keywords detected."
                )

            # URL ANALYSIS

            st.subheader("🔗 URL Analysis")

            url_results = check_urls(job_text)

            if url_results:

                for item in url_results:

                    st.write("URL:", item["url"])

                    if item["warnings"]:

                        for warning in item["warnings"]:

                            st.warning(warning)

                    else:

                        st.success(
                            "No basic URL warning detected. "
                            "This does not verify website legitimacy."
                        )

            else:

                st.info("No URLs found in the message.")

            # SAVE HISTORY

            save_history(
                prediction,
                scam_probability,
                risk
            )

            st.success("Analysis completed successfully!")


# =====================================
# DASHBOARD PAGE
# =====================================

elif page == "Dashboard":

    st.header("📊 Detection Dashboard")

    history_file = "history.csv"

    if os.path.exists(history_file):

        history = pd.read_csv(history_file)

        total = len(history)

        scams = len(
            history[history["Prediction"] == "SCAM"]
        )

        genuine = len(
            history[history["Prediction"] == "GENUINE"]
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Analysed",
            total
        )

        col2.metric(
            "Scam Detected",
            scams
        )

        col3.metric(
            "Genuine Detected",
            genuine
        )

        st.divider()

        st.subheader("📈 Prediction Statistics")

        chart_data = pd.DataFrame(
            {
                "Count": [scams, genuine]
            },
            index=["Scam", "Genuine"]
        )

        st.bar_chart(chart_data)

        st.subheader("Recent Predictions")

        st.dataframe(
            history.tail(10),
            use_container_width=True
        )

    else:

        st.info(
            "No prediction history available yet. "
            "Analyse a job offer first."
        )


# =====================================
# PREDICTION HISTORY PAGE
# =====================================

elif page == "Prediction History":

    st.header("📜 Prediction History")

    history_file = "history.csv"

    if os.path.exists(history_file):

        history = pd.read_csv(history_file)

        st.dataframe(
            history,
            use_container_width=True
        )

        csv = history.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="⬇️ Download History",
            data=csv,
            file_name="prediction_history.csv",
            mime="text/csv"
        )

    else:

        st.info("No previous predictions available.")


# =====================================
# ABOUT PROJECT PAGE
# =====================================

elif page == "About Project":

    st.header("ℹ️ About Our Project")

    st.subheader("Project Name")

    st.write(
        "AI-Based Fake Job & Internship Scam Detection System"
    )

    st.subheader("Technologies Used")

    st.write("""
    - Python
    - Machine Learning
    - Random Forest Classifier
    - Natural Language Processing
    - TF-IDF Vectorization
    - Streamlit
    - Pandas
    - Scikit-learn
    """)

    st.subheader("Project Description")

    st.write("""
    This project analyses job descriptions and internship
    offers to identify potentially fraudulent opportunities.

    It uses a trained machine learning model to classify
    job postings and provides additional checks for
    suspicious keywords, payment requests and URLs.

    The system also maintains prediction history and
    displays statistics through an interactive dashboard.
    """)

    st.warning(
        "This tool provides an initial risk assessment. "
        "It cannot guarantee whether a job offer is genuine or fake."
    )


# =====================================
# FOOTER
# =====================================

st.divider()

st.caption(
    "🛡️ AI-Based Fake Job & Internship Scam Detection System"
)