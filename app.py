import streamlit as st
import joblib
import auth 
import pandas as pd
import re
import os
if "user" not in st.session_state:
    st.session_state.user = None
from xml.sax.saxutils import escape
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

from datetime import datetime
from urllib.parse import urlparse
from PIL import Image, ImageOps, ImageEnhance
import pytesseract

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Job Scam Detector",
    page_icon="🛡️",
    layout="wide"
)

# ==================================================
# MODERN CYBERSECURITY UI THEME
# ==================================================

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #F4F7FB;
    color: #172B4D;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #102A43;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Sidebar navigation */
[data-testid="stSidebar"] [role="radiogroup"] label {
    background-color: transparent;
    border-radius: 8px;
    padding: 8px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #1E4566;
}

/* Main headings */
h1, h2, h3 {
    color: #102A43 !important;
    font-weight: 700 !important;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #DCE6EF;
    box-shadow: 0 3px 10px rgba(16, 42, 67, 0.06);
}

/* Buttons */
.stButton > button {
    background-color: #0D9488;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 10px 18px;
}

.stButton > button:hover {
    background-color: #0F766E;
    color: white;
    border: none;
}

/* Download button */
.stDownloadButton > button {
    background-color: #0D9488;
    color: white;
    border-radius: 8px;
    border: none;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea {
    border-radius: 8px;
    border: 1px solid #CBD5E1;
}

/* Data tables */
div[data-testid="stDataFrame"] {
    border: 1px solid #DCE6EF;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #DCE6EF;
}
/* LOGIN PAGE DESIGN */

.login-heading {
    text-align: center;
    color: #102A43;
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 8px;
}

.login-subtitle {
    text-align: center;
    color: #64748B;
    font-size: 16px;
    margin-bottom: 25px;
}

/* Login forms */

div[data-testid="stForm"] {
    background-color: #FFFFFF;
    padding: 25px;
    border: 1px solid #DCE6EF;
    border-radius: 14px;
    box-shadow: 0 4px 15px rgba(16,42,67,0.07);
}

/* Login tabs */

div[data-testid="stTabs"] button {
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# LOGIN AND REGISTRATION SYSTEM
# ==================================================

# Create database tables
auth.init_db()

# Initialize login session
if "user" not in st.session_state:
    st.session_state.user = None


# Show login screen if user is not logged in
if st.session_state.user is None:

    st.markdown(
        '<div class="login-heading">🛡️ AI Job Scam Detector</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="login-subtitle">'
        'AI-Powered Fake Job & Internship Protection'
        '</div>',
        unsafe_allow_html=True
    )

    st.info("🔐 Secure Login Portal — Please sign in to continue.")

    login_tab, register_tab, admin_tab = st.tabs([
        "User Login",
        "User Registration",
        "Admin Login"
    ])

    # USER LOGIN
    with login_tab:
        st.subheader("User Login")

        with st.form("user_login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Login")

        if login_button:
            user = auth.verify_user(username, password)

            if user:
                st.session_state.user = user
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

    # USER REGISTRATION
    with register_tab:
        st.subheader("Create New Account")

        with st.form("register_form"):
            new_username = st.text_input("Choose Username")
            new_password = st.text_input("Choose Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            register_button = st.form_submit_button("Register")

        if register_button:
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                success, message = auth.register_user(
                    new_username,
                    new_password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

    # ADMIN LOGIN
    with admin_tab:
        st.subheader("Administrator Login")

        with st.form("admin_login_form"):
            admin_username = st.text_input("Admin Username")
            admin_password = st.text_input("Admin Password", type="password")
            admin_button = st.form_submit_button("Admin Login")

        if admin_button:
            admin = auth.verify_admin(
                admin_username,
                admin_password
            )

            if admin:
                st.session_state.user = admin
                st.success("Admin login successful!")
                st.rerun()
            else:
                st.error("Invalid admin credentials.")

    st.stop()

# LOGGED-IN USER DETAILS
if st.session_state.user is not None:

    st.sidebar.write(
        "Logged in as: " + st.session_state.user["username"]
    )

    st.sidebar.write(
        "Role: " + st.session_state.user["role"].upper()
    )

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()


# ==================================================
# TESSERACT OCR CONFIGURATION
# ==================================================

# Change this path if Tesseract is installed elsewhere.
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

# ==================================================
# LOAD MACHINE LEARNING MODEL
# ==================================================

@st.cache_resource
def load_model():
    model = joblib.load("model.pkl")
    tfidf = joblib.load("tfidf.pkl")
    return model, tfidf


try:
    model, tfidf = load_model()

except Exception as e:
    st.error(f"Unable to load ML model: {e}")
    st.stop()


# ==================================================
# SUSPICIOUS KEYWORDS
# ==================================================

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
    "training fee",
    "work from home",
    "selected immediately",
    "easy money",
    "send otp",
    "personal bank account"
]


# ==================================================
# SCAM REASON DETECTION
# ==================================================

def detect_reasons(text):

    text_lower = text.lower()
    reasons = []

    for keyword in suspicious_keywords:

        if keyword in text_lower:
            reasons.append(
                f"Suspicious keyword detected: {keyword}"
            )

    if re.search(r'₹\s?[\d,]+|\brs\.?\s?[\d,]+', text_lower):
        reasons.append("Payment amount mentioned")

    if re.search(r'\b\d{10}\b', text):
        reasons.append("Phone number found in message")

    if "otp" in text_lower:
        reasons.append("OTP-related request detected")

    return list(dict.fromkeys(reasons))


# ==================================================
# URL ANALYSIS
# ==================================================

def check_urls(text):

    urls = re.findall(
        r'https?://[^\s]+|www\.[^\s]+',
        text,
        re.IGNORECASE
    )

    results = []

    for url in urls:

        url = url.rstrip(".,;!?)\"]}")

        if url.lower().startswith("www."):
            url = "http://" + url

        domain = urlparse(url).netloc.lower()

        suspicious = []

        if url.lower().startswith("http://"):
            suspicious.append("Uses unencrypted HTTP")

        if any(short in domain for short in [
            "bit.ly",
            "tinyurl",
            "t.co",
            "cutt.ly",
            "is.gd"
        ]):
            suspicious.append("URL shortener detected")

        results.append({
            "url": url,
            "warnings": suspicious
        })

    return results


# ==================================================
# OCR SCREENSHOT TEXT EXTRACTION
# ==================================================

def extract_text_from_image(uploaded_file):

    image = Image.open(uploaded_file).convert("RGB")

    # Improve image readability
    image = ImageOps.grayscale(image)

    image = ImageEnhance.Contrast(image).enhance(2)

    image = ImageEnhance.Sharpness(image).enhance(2)

    extracted_text = pytesseract.image_to_string(
        image,
        lang="eng",
        config="--psm 6"
    )

    return extracted_text


# ==================================================
# MACHINE LEARNING PREDICTION
# ==================================================

def analyse_job(text):

    job_vector = tfidf.transform([text])

    prediction = model.predict(job_vector)[0]

    def is_scam_label(label):

        return str(label).strip().lower() in [
            "1", "scam", "fake", "fraud"
        ]

    classes = list(model.classes_)

    scam_index = next(
        (i for i, label in enumerate(classes)
         if is_scam_label(label)),
        None
    )

    if hasattr(model, "predict_proba") and scam_index is not None:

        scam_probability = (
            model.predict_proba(job_vector)[0][scam_index] * 100
        )

    else:

        scam_probability = (
            100.0 if is_scam_label(prediction) else 0.0
        )

    is_scam = is_scam_label(prediction)

    if scam_probability >= 60:
        risk = "HIGH RISK"

    elif scam_probability >= 30:
        risk = "MEDIUM RISK"

    else:
        risk = "LOW RISK"

    return is_scam, scam_probability, risk

# ==================================================
# SAVE PREDICTION HISTORY FOR LOGGED-IN USER
# ==================================================

def save_history(prediction, score, risk, source):

    current_user = st.session_state.user

    history_data = {
        "user_id": current_user["id"],
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": source,
        "prediction": "SCAM" if prediction else "GENUINE",
        "score": round(score, 2),
        "risk": risk
    }

    auth.save_prediction(
        history_data["user_id"],
        history_data["date"],
        history_data["source"],
        history_data["prediction"],
        history_data["score"],
        history_data["risk"]
    )

    # ==================================================
# GENERATE PDF REPORT
# ==================================================

def generate_pdf_report(
    job_text,
    source,
    is_scam,
    scam_probability,
    risk,
    reasons,
    url_results,
    username
):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph(
        "<b>AI-Based Fake Job &amp; Internship Scam Detector</b>",
        styles["Title"]
    ))

    content.append(Spacer(1, 20))

    content.append(Paragraph(
        "<b>Prediction Report</b>",
        styles["Heading2"]
    ))

    content.append(Paragraph(
        f"<b>Username:</b> {escape(str(username))}",
        styles["Normal"]
    ))

    content.append(Paragraph(
        f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles["Normal"]
    ))

    content.append(Paragraph(
        f"<b>Source:</b> {escape(str(source))}",
        styles["Normal"]
    ))

    result = "SCAM" if is_scam else "LIKELY GENUINE"

    content.append(Spacer(1, 15))

    content.append(Paragraph(
        "<b>Analysis Result</b>",
        styles["Heading2"]
    ))

    content.append(Paragraph(
        f"<b>Prediction:</b> {result}",
        styles["Normal"]
    ))

    content.append(Paragraph(
        f"<b>Scam Score:</b> {scam_probability:.2f}%",
        styles["Normal"]
    ))

    content.append(Paragraph(
        f"<b>Risk Level:</b> {escape(str(risk))}",
        styles["Normal"]
    ))

    content.append(Spacer(1, 15))

    content.append(Paragraph(
        "<b>Analysed Job Text</b>",
        styles["Heading2"]
    ))

    content.append(Paragraph(
        escape(job_text).replace("\n", "<br/>"),
        styles["BodyText"]
    ))

    content.append(Spacer(1, 15))

    content.append(Paragraph(
        "<b>Suspicious Indicators</b>",
        styles["Heading2"]
    ))

    if reasons:
        for reason in reasons:
            content.append(Paragraph(
                "• " + escape(str(reason)),
                styles["BodyText"]
            ))
    else:
        content.append(Paragraph(
            "No predefined suspicious indicators detected.",
            styles["BodyText"]
        ))

    content.append(Spacer(1, 15))

    content.append(Paragraph(
        "<b>URL Analysis</b>",
        styles["Heading2"]
    ))

    if url_results:
        for item in url_results:
            content.append(Paragraph(
                "<b>URL:</b> " + escape(str(item["url"])),
                styles["BodyText"]
            ))

            if item["warnings"]:
                for warning in item["warnings"]:
                    content.append(Paragraph(
                        "Warning: " + escape(str(warning)),
                        styles["BodyText"]
                    ))
            else:
                content.append(Paragraph(
                    "No basic URL warning detected.",
                    styles["BodyText"]
                ))
    else:
        content.append(Paragraph(
            "No URLs found.",
            styles["BodyText"]
        ))

    content.append(Spacer(1, 20))

    content.append(Paragraph(
        "Note: This is an automated screening result, not proof "
        "of fraud or legitimacy. Verify the employer independently.",
        styles["Italic"]
    ))

    pdf.build(content)

    buffer.seek(0)

    return buffer.getvalue()



# ==================================================
# DISPLAY ANALYSIS RESULTS
# ==================================================

def display_results(job_text, source):

    is_scam, scam_probability, risk = analyse_job(job_text)

    st.divider()

    st.subheader("📊 Prediction Result")

    if is_scam:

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

    st.progress(
        max(0, min(100, int(scam_probability)))
    )

    st.caption(
        "The scam score is the model's estimated scam-class "
        "score, not a verified probability of real-world fraud."
    )

    # Suspicious indicators

    st.subheader("🚨 Suspicious Indicators")

    reasons = detect_reasons(job_text)

    if reasons:

        for reason in reasons:
            st.warning(reason)

    else:

        st.info(
            "No predefined suspicious keywords detected."
        )

    # URL analysis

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

    # Save history

    save_history(
        is_scam,
        scam_probability,
        risk,
        source
    )

    st.success("Analysis completed and history saved!")

# PDF REPORT DOWNLOAD

    pdf_data = generate_pdf_report(
        job_text,
        source,
        is_scam,
        scam_probability,
        risk,
        reasons,
        url_results,
        st.session_state.user["username"]
    )

    st.download_button(
        label="📄 Download PDF Report",
        data=pdf_data,
        file_name="job_scam_analysis_report.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    st.caption(
        "Always verify the employer through independent official "
        "channels before sharing money or personal information."
    )


# ==================================================
# WEBSITE HEADER
# ==================================================

st.title("🛡️ AI-Based Fake Job & Internship Scam Detector")

st.write(
    "Detect suspicious job offers and internship messages "
    "using Machine Learning, NLP and OCR technology."
)

st.divider()


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🧭 Navigation")

current_user = st.session_state.user

if current_user["role"] == "admin":

    menu_options = [
        "Home",
        "Job Scam Detector",
        "Dashboard",
        "Prediction History",
        "User Management",
        "About Project"
    ]

else:

    menu_options = [
        "Home",
        "Job Scam Detector",
        "Dashboard",
        "Prediction History",
        "About Project"
    ]

page = st.sidebar.radio(
    "Select Page",
    menu_options
)


# ==================================================
# HOME PAGE
# ==================================================

if page == "Home":

    st.header("Welcome to AI Job Scam Detector")

    st.write(
        "Our system analyses job descriptions, WhatsApp "
        "messages and recruitment email screenshots to "
        "identify potentially fraudulent opportunities."
    )

    col1, col2, col3 = st.columns(3)

    col1.info("🤖 Machine Learning")
    col2.success("🔍 Scam Detection")
    col3.warning("🛡️ Risk Analysis")

    st.subheader("✨ Main Features")

    st.markdown("""
    - Job description scam detection
    - WhatsApp screenshot analysis
    - Email screenshot analysis
    - OCR text extraction
    - Random Forest prediction
    - Suspicious keyword detection
    - URL analysis
    - Risk score assessment
    - Prediction history
    - Detection dashboard
    """)

    st.subheader("How It Works")

    st.write("""
    1. Enter a job description or upload a screenshot.
    2. OCR extracts text from uploaded screenshots.
    3. TF-IDF converts text into machine learning features.
    4. Random Forest predicts the scam category.
    5. The system displays the result and risk score.
    6. The prediction is saved in history.
    """)


# ==================================================
# JOB SCAM DETECTOR
# ==================================================

elif page == "Job Scam Detector":

    st.header("🔍 Job & Internship Scam Detection")

    st.write(
        "Analyse job descriptions, WhatsApp screenshots "
        "and email screenshots."
    )

    input_type = st.radio(
        "Choose Analysis Type",
        [
            "Job Description",
            "WhatsApp Screenshot",
            "Email Screenshot"
        ],
        horizontal=True
    )

    job_text = ""

    # ----------------------------------------------
    # MANUAL JOB DESCRIPTION
    # ----------------------------------------------

    if input_type == "Job Description":

        st.subheader("📝 Enter Job Description")

        job_text = st.text_area(
            "Paste the job or internship offer",
            height=220,
            placeholder="Paste job description here..."
        )

    # ----------------------------------------------
    # WHATSAPP SCREENSHOT ANALYSIS
    # ----------------------------------------------

    elif input_type == "WhatsApp Screenshot":

        st.subheader("📱 WhatsApp Screenshot Analysis")

        uploaded_file = st.file_uploader(
            "Upload WhatsApp job offer screenshot",
            type=["png", "jpg", "jpeg"],
            key="whatsapp_upload"
        )

        if uploaded_file is not None:

            image = Image.open(uploaded_file).convert("RGB")

            extracted_text = pytesseract.image_to_string(image, config="--psm 6").strip()
            st.text_area("Extracted Text from Screenshot", extracted_text, height=150)

            st.image(
                image,
                caption="Uploaded WhatsApp Screenshot",
                use_container_width=True
            )

            try:

                job_text = extract_text_from_image(uploaded_file)

                st.success("OCR text extraction completed!")

            except Exception as e:

                st.error(f"OCR Error: {e}")

            st.subheader("📝 Extracted WhatsApp Text")

            job_text = st.text_area(
                "Review or edit extracted text",
                value=job_text,
                height=220,
                key="whatsapp_text"
            )

    # ----------------------------------------------
    # EMAIL SCREENSHOT ANALYSIS
    # ----------------------------------------------

    elif input_type == "Email Screenshot":

        st.subheader("📧 Email Screenshot Analysis")

        uploaded_file = st.file_uploader(
            "Upload recruitment email screenshot",
            type=["png", "jpg", "jpeg"],
            key="email_upload"
        )

        if uploaded_file is not None:

            image = Image.open(uploaded_file).convert("RGB")

            st.image(
                image,
                caption="Uploaded Email Screenshot",
                use_container_width=True
            )

            try:

                job_text = extract_text_from_image(uploaded_file)

                st.success("Email OCR extraction completed!")

            except Exception as e:

                st.error(f"OCR Error: {e}")

            st.subheader("📝 Extracted Email Text")

            job_text = st.text_area(
                "Review or edit extracted text",
                value=job_text,
                height=220,
                key="email_text"
            )

    # ----------------------------------------------
    # ANALYSE BUTTON
    # ----------------------------------------------

    if st.button(
        "🔍 Analyse Job Offer",
        type="primary",
        use_container_width=True
    ):

        if not job_text.strip():

            st.warning(
                "Please enter job text or upload a readable screenshot."
            )

        else:

            if input_type == "WhatsApp Screenshot":
                source = "WhatsApp Screenshot"

            elif input_type == "Email Screenshot":
                source = "Email Screenshot"

            else:
                source = "Manual Job Description"

            try:

                display_results(job_text, source)

            except Exception as e:

                st.error(f"Analysis error: {e}")


# ==================================================
# DASHBOARD
# ==================================================

elif page == "Dashboard":

    st.header("📊 Detection Dashboard")

    current_user = st.session_state.user

    if current_user["role"] == "admin":

        records = auth.get_all_history()

        columns = [
            "Date", "Username", "Source",
            "Prediction", "Scam Score", "Risk Level"
        ]

    else:

        records = auth.get_user_history(current_user["id"])

        columns = [
            "Date", "Source", "Prediction",
            "Scam Score", "Risk Level"
        ]

    if records:

        history = pd.DataFrame(records, columns=columns)

        total = len(history)

        scams = len(history[history["Prediction"] == "SCAM"])

        genuine = len(history[history["Prediction"] == "GENUINE"])

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Analysed", total)
        col2.metric("Scam Detected", scams)
        col3.metric("Genuine Detected", genuine)

        st.subheader("📈 Prediction Statistics")

        chart_data = pd.DataFrame(
            {"Count": [scams, genuine]},
            index=["Scam", "Genuine"]
        )

        st.bar_chart(chart_data)

        st.subheader("Analysis Source Statistics")

        st.bar_chart(history["Source"].value_counts())

        if current_user["role"] == "admin":

            st.subheader("👥 User-wise Predictions")

            st.bar_chart(
                history["Username"].value_counts()
            )

    else:

        st.info("No prediction history available yet.")


# ==================================================
# PREDICTION HISTORY
# ==================================================

elif page == "Prediction History":

    st.header("📜 Prediction History")

    current_user = st.session_state.user

    if current_user["role"] == "admin":

        records = auth.get_all_history()

        columns = [
            "Date",
            "Username",
            "Source",
            "Prediction",
            "Scam Score",
            "Risk Level"
        ]

    else:

        records = auth.get_user_history(current_user["id"])

        columns = [
            "Date",
            "Source",
            "Prediction",
            "Scam Score",
            "Risk Level"
        ]

    if records:

        history = pd.DataFrame(records, columns=columns)

        st.dataframe(
            history,
            use_container_width=True
        )

        csv = history.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Prediction History",
            csv,
            "prediction_history.csv",
            "text/csv"
        )

    else:

        st.info("No previous predictions available.")

# ==================================================
# ADMIN USER MANAGEMENT
# ==================================================

elif page == "User Management":

    if st.session_state.user["role"] != "admin":

        st.error("Access denied. Admin only.")

    else:

        st.header("👥 Admin User Management")

        users = auth.get_all_users()

        if users:

            columns = [
                "User ID",
                "Username",
                "Role",
                "Total Predictions"
            ]

            user_data = pd.DataFrame(
                users,
                columns=columns
            )

            col1, col2 = st.columns(2)

            col1.metric("Total Registered Users", len(users))

            col2.metric(
                "Total Predictions",
                int(user_data["Total Predictions"].sum())
            )

            st.subheader("📋 Registered Users")

            st.dataframe(
                user_data,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("📊 User Prediction Statistics")

            st.bar_chart(
                user_data.set_index("Username")["Total Predictions"]
            )

        else:

            st.info("No registered users found.")


# ==================================================
# ABOUT PROJECT
# ==================================================

elif page == "About Project":

    st.header("ℹ️ About Our Project")

    st.subheader("Project Name")

    st.write(
        "AI-Based Fake Job & Internship Scam Detection System"
    )

    st.subheader("Technologies Used")

    st.markdown("""
    - Python
    - Machine Learning
    - Random Forest Classifier
    - Natural Language Processing
    - TF-IDF Vectorization
    - Streamlit
    - Pandas
    - Scikit-learn
    - Tesseract OCR
    - Pillow
    """)

    st.subheader("Main Features")

    st.markdown("""
    - Job description analysis
    - WhatsApp screenshot analysis
    - Email screenshot analysis
    - OCR text extraction
    - Scam probability scoring
    - Suspicious keyword detection
    - URL analysis
    - Risk assessment
    - User-specific prediction history
    - Detection dashboard
    - User and Admin login
    """)

    st.subheader("Project Description")

    st.write("""
    The system analyses job descriptions and recruitment
    messages to identify potentially fraudulent offers.

    It uses Machine Learning and Natural Language Processing
    to predict whether a job offer is likely to be genuine
    or fraudulent.

    OCR technology extracts text from WhatsApp and email
    screenshots so that those messages can also be analysed.
    """)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "🛡️ AI-Based Fake Job & Internship Scam Detection System"
)