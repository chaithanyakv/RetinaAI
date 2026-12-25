

import streamlit as st
import tensorflow as tf
import numpy as np
import cv2

from io import BytesIO
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image as PDFImage,
    Table,
    TableStyle,
    PageBreak
)

from gradcam.gradcam import generate_gradcam


st.set_page_config(
    page_title="RetinaAI | DR Analysis",
    page_icon="👁️",
    layout="wide"
)


# ---------------- DESIGN ----------------

st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp {
    background: #0B1424;
    color: #DCE3EC;
}

/* PAGE WIDTH */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1250px;
}

/* HEADINGS */
h1, h2, h3, h4 {
    color: #DCE3EC !important;
    font-weight: 700;
}

/* GENERAL TEXT */
p, label {
    color: #AFC2D8;
}

/* CONTENT CARDS */
.section-card {
    background: #17263B;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #34465E;
    margin-bottom: 20px;
}

/* METRIC CARDS */
div[data-testid="stMetric"] {
    background: #17263B;
    padding: 20px;
    border: 1px solid #34465E;
    border-radius: 15px;
}

/* BUTTONS */
.stButton button,
.stButton button p,
.stButton button span {
    background-color: #AFC2D8 !important;
    color: #0B1424 !important;
    border: 1px solid #DCE3EC !important;
    border-radius: 4px;
    padding: 4px 4px;
    font-weight: 400 !important;
    opacity: 1 !important;
    visibility: visible !important;
}

.stButton button:hover {
    background-color: #DCE3EC !important;
    color: #0B1424 !important;
}

/* FILE UPLOADER */
div[data-testid="stFileUploader"] {
    background: #17263B;
    padding: 18px;
    border: 1px dashed #8EA4BE;
    border-radius: 16px;
}

/* EXPANDER */
div[data-testid="stExpander"] {
    background: #17263B;
    border: 1px solid #34465E;
    border-radius: 13px;
}

/* FOOTER */
.footer {
    text-align: center;
    color: #8EA4BE;
    font-size: 13px;
    padding-top: 30px;
    margin-top: 30px;
    border-top: 1px solid #34465E;
}
/* SIDEBAR NAVIGATION */

[data-testid="stSidebar"] {
    background: #0B1424;
    border-right: 1px solid #34465E;
}

[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 12px;
}

[data-testid="stSidebar"] [role="radio"] {
    background: #17263B;
    border: 1px solid #34465E;
    border-radius: 10px;
    padding: 12px 14px;
}

[data-testid="stSidebar"] [role="radio"][aria-checked="true"] {
    background: #263B55;
    border: 1px solid #AFC2D8;
}

</style>
""", unsafe_allow_html=True)


# ---------------- PDF REPORT GENERATOR ----------------

def create_patient_report():

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#17263B"),
        alignment=TA_CENTER,
        fontSize=22,
        spaceAfter=10
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17263B"),
        fontSize=14,
        spaceBefore=18,
        spaceAfter=10
    )

    normal_style = ParagraphStyle(
        "ReportText",
        parent=styles["Normal"],
        fontSize=10,
        leading=15
    )

    story = []

    # REPORT TITLE
    story.append(Paragraph("RetinaAI", title_style))
    story.append(
        Paragraph(
            "Complete Patient Examination Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Research demonstration • Not for clinical use",
            normal_style
        )
    )

    # PATIENT INFORMATION
    story.append(
        Paragraph("1. Patient Information", heading_style)
    )

    patient_info = st.session_state.get("saved_patient_info", {})

    patient_data = [
        ["Field", "Details"],
        ["Patient ID", str(patient_info.get("Patient ID", ""))],
        ["Patient Name", str(patient_info.get("Patient Name", ""))],
        ["Age", str(patient_info.get("Age", ""))],
        ["Gender", str(patient_info.get("Gender", ""))],
        ["Contact", str(patient_info.get("Contact", ""))],
        ["Examination Date", str(patient_info.get("Examination Date", ""))],
        ["Doctor", str(patient_info.get("Doctor", ""))],
        ["Hospital / Clinic", str(patient_info.get("Hospital / Clinic", ""))]
    ]

    patient_table = Table(patient_data, colWidths=[150, 330])

    patient_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17263B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#AFC2D8")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F6F9")),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#17263B")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(patient_table)

    # VISION HEALTH QUESTIONNAIRE
    story.append(
        Paragraph("2. Vision Health Awareness", heading_style)
    )

    awareness = st.session_state.get(
        "awareness_responses", {}
    )

    awareness_data = [["Question", "Response"]]

    for question, answer in awareness.items():
        awareness_data.append([question, str(answer)])

    awareness_table = Table(
        awareness_data,
        colWidths=[200, 280]
    )

    awareness_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17263B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#AFC2D8")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F6F9")),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#17263B")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(awareness_table)

    # RETINAL IMAGE ANALYSIS
    story.append(
        Paragraph("3. Retinal Image Analysis", heading_style)
    )

    predicted_class = st.session_state.get(
        "dr_predicted_class"
    )

    score = st.session_state.get("dr_score")

    class_names_saved = st.session_state.get(
        "dr_class_names", class_names
    )

    if predicted_class is not None and score is not None:

        story.append(
            Paragraph(
                f"Predicted DR Stage: {class_names_saved[predicted_class]}",
                normal_style
            )
        )

        story.append(
            Paragraph(
                f"Highest Model Score: {score * 100:.2f}%",
                normal_style
            )
        )

        predictions = st.session_state.get("dr_predictions")

        if predictions is not None:

            score_data = [["DR Stage", "Model Output Score"]]

            for i, name in enumerate(class_names_saved):
                score_data.append([
                    name,
                    f"{float(predictions[i]) * 100:.2f}%"
                ])

            score_table = Table(
                score_data,
                colWidths=[240, 240]
            )

            score_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17263B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#AFC2D8")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F4F6F9")),
                ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#17263B")),
                ("PADDING", (0, 0), (-1, -1), 8)
            ]))

            story.append(Spacer(1, 10))
            story.append(score_table)

    # AI EXPLANATION
    explanation = st.session_state.get("dr_explanation")

    if explanation:

        story.append(
            Paragraph("4. AI-Generated Explanation", heading_style)
        )

        story.append(Paragraph(
            f"<b>AI Prediction:</b> {explanation['prediction']}",
            normal_style
        ))

        story.append(Spacer(1, 8))

        story.append(Paragraph(
            f"<b>Possible Underlying Cause:</b> {explanation['cause']}",
            normal_style
        ))

        story.append(Spacer(1, 8))

        story.append(Paragraph(
            f"<b>Retinal Damage:</b> {explanation['damage']}",
            normal_style
        ))

        story.append(Spacer(1, 8))

        story.append(Paragraph(
            f"<b>Common Retinal Findings:</b> {explanation['findings']}",
            normal_style
        ))

        story.append(Spacer(1, 8))

        story.append(Paragraph(
            f"<b>Grad-CAM Explanation:</b> {explanation['gradcam']}",
            normal_style
        ))


    # ORIGINAL RETINAL IMAGE
    image_bytes = st.session_state.get("retinal_image_bytes")

    if image_bytes:

        story.append(
            Paragraph("5. Uploaded Retinal Image", heading_style)
        )

        image_buffer = BytesIO(image_bytes)
        image_reader = ImageReader(image_buffer)
        image_width, image_height = image_reader.getSize()

        display_width = 300
        display_height = display_width * image_height / image_width

        story.append(
            PDFImage(
                image_buffer,
                width=display_width,
                height=display_height
            )
        )

    # GRAD-CAM IMAGE
    overlay = st.session_state.get("gradcam_overlay")

    if overlay is not None:

        story.append(
            Paragraph("6. Grad-CAM Visualization", heading_style)
        )

        success, encoded_image = cv2.imencode(".png", overlay)

        if success:

            overlay_buffer = BytesIO(encoded_image.tobytes())
            overlay_reader = ImageReader(overlay_buffer)
            overlay_width, overlay_height = overlay_reader.getSize()

            display_width = 300
            display_height = display_width * overlay_height / overlay_width

            story.append(
                PDFImage(
                    overlay_buffer,
                    width=display_width,
                    height=display_height
                )
            )

    # REPORT DISCLAIMER
    story.append(Spacer(1, 20))

    

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()



# ---------------- LOAD MODEL ----------------


# ---------------- SIDEBAR NAVIGATION ----------------

selected_page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Patient Information",
        "Vision Loss Awareness",
        "RetinaAI - DR Analysis"
        
    ]
)


# ---------------- PATIENT INFORMATION PAGE ----------------

if selected_page == "Patient Information":

    st.html("""
    <div style="
        background: linear-gradient(120deg, #050C18, #0B1424, #263B55);
        padding: 35px;
        border-radius: 20px;
        border: 1px solid #34465E;
        margin-bottom: 25px;
    ">
        <h1 style="color: #F4F6F9;">
            Patient Information
        </h1>
        <p style="color: #AFC2D8;">
            Enter patient details before retinal examination.
        </p>
    </div>
    """)

    st.markdown("### Personal Details")

    
    patient_id = st.text_input(
        "Patient ID",
        placeholder="Enter patient ID",
        key="patient_id"
    )

    patient_name = st.text_input(
        "Patient Full Name",
        placeholder="Enter patient's full name",
        key="patient_name"
    )

    col1, col2 = st.columns(2)

    with col1:
        patient_age = st.number_input(
            "Age",
            min_value=0,
            max_value=120,
            value=None,
            placeholder="Enter age",
            key="patient_age"
        )

    with col2:
        patient_gender = st.selectbox(
            "Gender",
            ["Select", "Female", "Male", "Other", "Prefer not to say"],
            key="patient_gender"
        )

    st.divider()

    st.markdown("### Contact Details")

    patient_contact = st.text_input(
        "Contact Number",
        placeholder="Enter contact number",
        key="patient_contact"
    )

    st.divider()

    st.markdown("### Examination Details")

    examination_date = st.date_input(
        "Date of Examination",
        key="examination_date"
    )

    doctor_name = st.text_input(
        "Doctor / Ophthalmologist Name",
        placeholder="Enter doctor's name",
        key="doctor_name"
    )

    hospital_name = st.text_input(
        "Hospital / Clinic Name",
        placeholder="Enter hospital or clinic name",
        key="hospital_name"
    )

    # Save patient details for the PDF report
    st.session_state["saved_patient_info"] = {
        "Patient ID": patient_id,
        "Patient Name": patient_name,
        "Age": patient_age,
        "Gender": patient_gender,
        "Contact": patient_contact,
        "Examination Date": examination_date,
        "Doctor": doctor_name,
        "Hospital / Clinic": hospital_name
    }



    st.divider()

    st.caption("RetinaAI • Patient Registration")

    st.stop()


# ---------------- VISION LOSS AWARENESS PAGE ----------------

if selected_page == "Vision Loss Awareness":



    
    st.divider()

    st.markdown("## 📝 Vision Health Awareness Questionnaire")

    st.divider()


    st.write(
        "Answer these questions to receive general eye-health "
        "awareness guidance."
    )

    age_group = st.selectbox(
                "1. What is your age group?",
                [
                  "Below 20",
                  "20–39",
                  "40–59",
                  "60 or above",
                  "Prefer not to say"
                ],
                key="awareness_age"
            )

    diabetes = st.radio(
        "2. Have you been diagnosed with diabetes?",
        ["Yes", "No", "Not sure"],
        key="awareness_diabetes"
    )

    if diabetes == "Yes":
        diabetes_duration = st.selectbox(
            "3. How long have you had diabetes?",
            [
                "Less than 1 year",
                "1–5 years",
                "6–10 years",
                "More than 10 years",
                "Not sure"
            ],
            key="awareness_duration"
        )
    else:
        diabetes_duration = "Not applicable"

    last_eye_exam = st.radio(
        "4. When was your last eye examination?",
        [
            "Within the last year",
            "1–2 years ago",
            "More than 2 years ago",
            "Never",
            "Not sure"
        ],
        key="awareness_eye_exam"
    )

    symptoms = st.multiselect(
        "5. Are you currently experiencing any of these symptoms?",
        [
            "Blurred vision",
            "Difficulty seeing at night",
            "Floaters (spots or moving shapes)",
            "Flashes of light",
            "Curtain-like shadow in vision",
            "Sudden loss of vision",
            "Distorted central vision",
            "No symptoms"
        ],
        key="awareness_symptoms"
    )

    

    eye_surgery = st.radio(
         "6. Have you undergone any eye surgery?",
         ["Yes", "No", "Not sure"],
    key="awareness_surgery"
    )
    
    # Save questionnaire responses for the PDF report
    st.session_state["awareness_responses"] = {
        "Age Group": age_group,
        "Diabetes": diabetes,
        "Diabetes Duration": diabetes_duration,
        "Last Eye Examination": last_eye_exam,
        "Symptoms": ", ".join(symptoms) if symptoms else "None selected",
        "Previous Eye Surgery": eye_surgery
    }

    st.stop()

    


@st.cache_resource
def load_model():
    return tf.keras.models.load_model(
        "models/diabetic_retinopathy_cnn_augmented.keras"
    )

model = load_model()

class_names = [
    "No DR",
    "Mild DR",
    "Moderate DR",
    "Severe DR",
    "Proliferative DR"
]



# ---------------- PREMIUM HEADER ----------------

st.html("""
<div style="
    background: linear-gradient(120deg, #050C18, #0B1424, #263B55);
    padding: 38px;
    border-radius: 22px;
    border: 1px solid #34465E;
    margin-bottom: 30px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
">
    <div style="
        color: #AFC2D8;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 2px;">
        INTELLIGENT RETINAL ANALYSIS
    </div>

    <h1 style="
        color: #F4F6F9;
        font-size: 38px;
        margin: 14px 0;">
        👁️ RetinaAI
    </h1>

    <h2 style="
        color: #DCE3EC;
        font-size: 24px;
        margin-bottom: 12px;">
        See Clearly. Understand Better.
    </h2>

    <p style="
        color: #AFC2D8;
        font-size: 15px;">
        AI-powered diabetic retinopathy classification
        with deep learning and explainable visual analysis.
    </p>

    <div style="
        margin-top: 24px;
        color: #8EA4BE;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;">
        DETECT &nbsp; • &nbsp; ANALYSE &nbsp; • &nbsp; EXPLAIN
    </div>
</div>
""")



# ---------------- PREMIUM UPLOAD SECTION ----------------

st.html("""
<div style="
    background: linear-gradient(135deg, #17263B, #0B1424);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #526780;
    margin-bottom: 20px;
">

    <h2 style="color: #F4F6F9;">
        Start Your Retinal Analysis
    </h2>

    <p style="color: #AFC2D8; font-size: 15px;">
        Upload your own retinal fundus image or explore
        RetinaAI using sample images.
    </p>

</div>
""")



st.markdown("**Upload Your Image**")
st.caption("Choose a retinal image from your device.")
uploaded_file = st.file_uploader(
    "Upload Your Image",
    type=["jpg", "jpeg", "png"],
    help="Upload a retinal fundus image in JPG, JPEG or PNG format.",
    key="retinal_upload"
)

# ---------------- SAMPLE IMAGE GALLERY ----------------

with st.container(border=True):

    st.markdown("**Try Demo Images**")

    st.caption(
        "Explore sample retinal images for demonstration."
    )

    show_samples = st.button(
    "Try Demo Images",
    use_container_width=True,
    type="primary"
)

st.caption(
    "Demo images are for testing and educational demonstration, "
    "not real patient records."
)

if show_samples:
    st.session_state["show_samples"] = True

if st.session_state.get("show_samples", False):

    st.markdown("**Select a sample retinal image**")

demo_folder = Path("demo_images")

demo_files = sorted(
    list(demo_folder.glob("*.jpg")) +
    list(demo_folder.glob("*.jpeg")) +
    list(demo_folder.glob("*.png"))
)

if "selected_demo" not in st.session_state:
    st.session_state["selected_demo"] = None

if demo_files and st.session_state.get("show_samples", False):

    columns = st.columns(3)

    for i, demo_file in enumerate(demo_files):

        with columns[i % 3]:

            

            if st.button(
                "Select Image",
                key=f"demo_{i}",
                use_container_width=True
            ):
                st.session_state["selected_demo"] = demo_file.name
                st.rerun()



selected_demo = st.session_state.get("selected_demo")

if uploaded_file is not None or selected_demo is not None:

    # Get image from sample gallery or file uploader
    if uploaded_file is not None:
        image_bytes = uploaded_file.getvalue()
        image_name = uploaded_file.name

    else:
        demo_path = demo_folder / selected_demo
        image_bytes = demo_path.read_bytes()
        image_name = selected_demo

    # Preserve original image for the PDF report
    st.session_state["retinal_image_bytes"] = image_bytes
    st.session_state["retinal_image_name"] = image_name



    original_image = cv2.imdecode(
        np.frombuffer(image_bytes, np.uint8),
        cv2.IMREAD_COLOR
    )

    if original_image is None:
        st.error("Unable to read this image. Please upload another image.")

    else:
        resized_image = cv2.resize(original_image, (224, 224))

        image = resized_image.astype(np.float32) / 255.0
        image = np.expand_dims(image, axis=0)

        predictions = model.predict(image, verbose=0)[0]
        predicted_class = int(np.argmax(predictions))
        score = float(predictions[predicted_class])

        # Save AI results for the final PDF report
        st.session_state["dr_predictions"] = predictions.copy()
        st.session_state["dr_predicted_class"] = predicted_class
        st.session_state["dr_score"] = score
        st.session_state["dr_class_names"] = class_names.copy()




        
        # ---------------- IMAGE AND RESULT ----------------

        left, right = st.columns([1.1, 1])

        with left:
            st.markdown("### Uploaded Retinal Image")

            st.markdown(
                '<div class="section-card">',
                unsafe_allow_html=True
            )

            st.image(
                cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB),
                use_container_width=True
            )

            st.caption(f"File: {image_name}")

            st.markdown("</div>", unsafe_allow_html=True)

        with right:
            st.markdown("### Analysis Result")

            st.html(f"""
                <div style="
                    background: linear-gradient(145deg, #17263B, #0B1424);
                    padding: 28px;
                    border-radius: 18px;
                    border: 1px solid #526780;
                    min-height: 220px;
                    box-shadow: 0 8px 24px rgba(0,0,0,0.2);
                ">
                    <p style="
                        color: #8EA4BE;
                        font-size: 14px;
                        margin-bottom: 8px;">
                        PREDICTED DR STAGE
                    </p>

                    <h2 style="
                        color: #F4F6F9;
                        font-size: 27px;
                        margin-top: 0;">
                        {class_names[predicted_class]}
                    </h2>

                    <div style="
                        border-top: 1px solid #34465E;
                        margin: 20px 0;">
                    </div>

                    <p style="
                        color: #8EA4BE;
                        font-size: 14px;">
                        HIGHEST MODEL SCORE
                    </p>

                    <h1 style="
                        color: #DCE3EC;
                        font-size: 38px;
                        margin: 5px 0;">
                        {score * 100:.2f}%
                    </h1>

                    <p style="
                        color: #AFC2D8;
                        font-size: 12px;">
                        Model output score • Not a calibrated probability
                    </p>
                </div>
            """)

            if score < 0.40:
                st.warning(
                    "Low model confidence. The predicted stage should be "
                    "treated cautiously and requires further evaluation."
                )
            else:
                st.info(
                    "This is a model-generated score, not a clinically "
                    "validated diagnostic probability."
                )


        
        # ---------------- CLASS SCORES ----------------

        st.divider()

        st.markdown("### Five-Class Prediction Scores")

        with st.expander("View all five class scores", expanded=True):

            st.markdown("""
            <div style="
                background: #17263B;
                padding: 18px;
                border-radius: 14px;
                border: 1px solid #526780;
                margin-bottom: 18px;
            ">
                <p style="
                    color: #AFC2D8;
                    font-size: 14px;
                    margin: 0;">
                    Breakdown of the model's output scores
                    across all five diabetic retinopathy stages.
                </p>
            </div>
            """, unsafe_allow_html=True)

            for i, name in enumerate(class_names):

                value = float(predictions[i])

                st.markdown(
                    f"""
                    <div style="
                        color: #DCE3EC;
                        font-weight: 600;
                        font-size: 15px;
                        margin-top: 12px;">
                        {name}
                        <span style="
                            float: right;
                            color: #AFC2D8;">
                            {value * 100:.2f}%
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.progress(value)

            st.caption(
                "These are the model's original output scores. "
                "They are not calibrated probabilities or diagnostic certainty."
            )


        
        # ---------------- GRAD-CAM ----------------

        st.divider()

        st.markdown("### Explainable AI | Grad-CAM")

        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #17263B, #0B1424);
            padding: 20px;
            border-radius: 16px;
            border: 1px solid #526780;
            margin-bottom: 18px;
        ">
            <h3 style="color: #F4F6F9; margin-top: 0;">
                Visual AI Explanation
            </h3>
            <p style="color: #AFC2D8; margin-bottom: 0;">
                Visualize the retinal image regions that contributed
                to the model's prediction using Grad-CAM.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Generate Grad-CAM Visualization"):

            with st.spinner("Generating heatmap..."):

                heatmap, gradcam_class = generate_gradcam(
                    model, image, "conv2d_3"
                )

                heatmap = cv2.resize(
                    heatmap,
                    (original_image.shape[1], original_image.shape[0])
                )

                heatmap = np.uint8(255 * heatmap)

                heatmap_color = cv2.applyColorMap(
                    heatmap, cv2.COLORMAP_JET
                )

                overlay = cv2.addWeighted(
                    original_image, 0.6, heatmap_color, 0.4, 0
                )

                # Save Grad-CAM result for the PDF report
                st.session_state["gradcam_overlay"] = overlay.copy()


            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### Original Retinal Image")

                st.image(
                    cv2.cvtColor(original_image, cv2.COLOR_BGR2RGB),
                    use_container_width=True
                )

            with col2:
                st.markdown("#### Grad-CAM Heatmap")

                st.image(
                    cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB),
                    use_container_width=True
                )

            st.markdown("""
            <div style="
                background: #17263B;
                padding: 18px;
                border-radius: 14px;
                border: 1px solid #526780;
                margin-top: 15px;
            ">
                <p style="color: #AFC2D8; margin: 0;">
                    Grad-CAM highlights image regions that influenced
                    the model's prediction. It is an explanatory
                    visualization, not proof that the prediction is correct.
                </p>
            </div>
            """, unsafe_allow_html=True)



        
        # ---------------- FINAL AI EXPLANATION ----------------

        st.divider()

        st.markdown("### 🧠 Retinal Damage & Cause Explanation")

        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #17263B, #0B1424);
            padding: 20px;
            border-radius: 16px;
            border: 1px solid #526780;
            margin-bottom: 18px;
        ">
            <h3 style="color: #F4F6F9; margin-top: 0;">
                AI-Generated Retinal Insights
            </h3>
            <p style="color: #AFC2D8; margin-bottom: 0;">
                Explore the predicted DR stage, possible causes,
                associated retinal changes and visual explanation.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Generate Final AI Explanation"):

            stage_explanations = {
                0: {
                    "damage": "The model predicts No DR. This means it classified the image into the no-detected-DR category. It does not guarantee that the retina is completely healthy.",
                    "findings": "No diabetic retinopathy changes are indicated by this model prediction."
                },
                1: {
                    "damage": "Mild diabetic retinopathy is commonly associated with tiny changes in retinal blood vessels.",
                    "findings": "Typical early changes include microaneurysms, which are small bulges in retinal blood vessels."
                },
                2: {
                    "damage": "Moderate diabetic retinopathy can involve increasing damage to small retinal blood vessels.",
                    "findings": "Commonly associated changes include microaneurysms, retinal hemorrhages, hard exudates and changes in blood flow."
                },
                3: {
                    "damage": "Severe diabetic retinopathy involves extensive abnormalities in retinal blood vessels.",
                    "findings": "Typical findings can include widespread retinal hemorrhages, venous beading and intraretinal microvascular abnormalities."
                },
                4: {
                    "damage": "Proliferative diabetic retinopathy is an advanced stage in which abnormal new blood vessels can grow on the retina.",
                    "findings": "These fragile vessels can bleed into the vitreous and may contribute to scar tissue formation and retinal detachment."
                }
            }

            
            explanation = stage_explanations[predicted_class]

            # Save complete AI explanation for the PDF report
            complete_explanation = {
                "prediction": class_names[predicted_class],
                "cause": (
                    "Diabetic retinopathy is associated with prolonged high blood "
                    "sugar levels. Over time, high blood sugar can damage the tiny "
                    "blood vessels that supply the retina. This may cause vessel "
                    "leakage, blockage and reduced oxygen supply to retinal tissue."
                ),
                "damage": explanation["damage"],
                "findings": explanation["findings"],
                "gradcam": (
                    "The Grad-CAM analysis highlights the retinal regions that "
                    "contributed most strongly to the AI model's classification. "
                    "These highlighted areas help visualize which image features "
                    "influenced the prediction."
                )
            }

            st.session_state["dr_explanation"] = complete_explanation.copy()



            st.markdown("#### 1. AI Prediction")
            st.write(
                f"The model classified this image as **{class_names[predicted_class]}**."
            )

            st.markdown("#### 2. Possible Underlying Cause")
            st.write(
                "Diabetic retinopathy is associated with prolonged high blood "
                "sugar levels. Over time, high blood sugar can damage the tiny "
                "blood vessels that supply the retina. This may cause vessel "
                "leakage, blockage and reduced oxygen supply to retinal tissue."
            )

            st.markdown("#### 3. Retinal Damage Associated With This Stage")
            st.write(explanation["damage"])

            st.markdown("#### 4. Common Retinal Changes")
            st.write(explanation["findings"])

            st.markdown("#### 5. What the Grad-CAM Shows")
            st.write(
                "The Grad-CAM analysis highlights the retinal regions "
                "that contributed most strongly to the AI model's "
                "classification. These highlighted areas help visualize "
                "which image features influenced the prediction. "
                "When viewed alongside the predicted DR stage and "
                "commonly associated retinal changes, this provides "
                "a visual explanation of the model's decision."
            )

            st.success(
                "RetinaAI has completed the retinal image analysis by combining "
                "deep learning classification and Grad-CAM visualization. "
                "Together, these provide an interpretable overview of the "
                "predicted DR stage and the image features influencing the result."
            )

            



else:
    st.html("""
    <div style="
        background: linear-gradient(135deg, #17263B, #0B1424);
        padding: 35px;
        border-radius: 20px;
        border: 1px solid #526780;
        text-align: center;
        margin-top: 25px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.2);
    ">

        <div style="font-size: 42px; margin-bottom: 15px;">
            👁️
        </div>

        <h2 style="color: #F4F6F9; font-size: 25px;">
            Ready to Begin?
        </h2>

        <p style="color: #AFC2D8; font-size: 15px;">
            Upload a retinal fundus image to start your
            AI-powered diabetic retinopathy analysis.
        </p>

        <p style="
            color: #8EA4BE;
            font-size: 13px;
            font-weight: bold;
            letter-spacing: 1px;">
            DETECT • ANALYSE • EXPLAIN
        </p>

    </div>
    """)



# ---------------- PREMIUM FOOTER ----------------

st.html("""
<div style="
    margin-top: 40px;
    padding: 25px;
    text-align: center;
    background: linear-gradient(135deg, #17263B, #0B1424);
    border: 1px solid #34465E;
    border-radius: 16px;
">

    <h3 style="
        color: #DCE3EC;
        font-size: 18px;
        margin-bottom: 8px;">
        👁️ RetinaAI
    </h3>

    <p style="
        color: #AFC2D8;
        font-size: 13px;
        margin-bottom: 8px;">
        Deep Learning Research Project
    </p>

    
</div>
""")


# ---------------- DOWNLOAD COMPLETE PDF REPORT ----------------

st.divider()

st.markdown("### 📄 Complete Patient Examination Report")

st.markdown("""
Prepare a single PDF containing patient information,
vision health responses and retinal AI analysis.
""")


patient_saved = bool(
    st.session_state.get("saved_patient_info", {}).get("Patient Name", "").strip()
)


awareness_saved = bool(
    st.session_state.get("awareness_responses")
)

prediction_saved = (
    st.session_state.get("dr_predicted_class") is not None
)

image_saved = (
    st.session_state.get("retinal_image_bytes") is not None
)




report_ready = (
    patient_saved
    and awareness_saved
    and prediction_saved
    and image_saved
)



if report_ready:

    pdf_data = create_patient_report()

    st.download_button(
        label="Download Complete Patient Report (PDF)",
        data=pdf_data,
        file_name="RetinaAI_Patient_Examination_Report.pdf",
        mime="application/pdf",
        use_container_width=True,
        key="final_patient_report_download"
    )

else:
    st.info(
        "Complete Patient Information, Vision Health Awareness "
        "and Retinal Image Analysis before downloading the report."
    )


