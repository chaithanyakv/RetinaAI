# 👁️ RetinaAI – Intelligent Retinal Analysis

### See Clearly. Understand Better.

**RetinaAI** is an AI-powered diabetic retinopathy analysis project that uses deep learning to classify retinal fundus images into five stages of diabetic retinopathy and provide visual explanations through Grad-CAM.

🔗 **Live Application:** https://retinaai-chaithanya.streamlit.app/

## 🎯 Problem Statement

Diabetic retinopathy is a diabetes-related eye complication that can lead to vision impairment and blindness if not detected and managed appropriately.

RetinaAI explores how artificial intelligence and deep learning can support retinal image analysis through automated classification, explainable visual outputs and patient-oriented reporting.

## 💡 Project Objectives

- Develop an AI-based retinal image classification system.
- Identify five stages of diabetic retinopathy.
- Provide visual explanations using Grad-CAM.
- Support patient information management.
- Promote awareness of diabetic eye health.
- Generate downloadable patient examination reports.

## ✨ Key Features

### 1. Retinal Image Analysis
- Upload retinal fundus images for AI-based analysis.
- If you don't have a retinal image to upload, explore the application using the available sample retinal images.
- Classify retinal images into five diabetic retinopathy stages.
- Display prediction results and model output scores.

### 2. Explainable AI
- Generate Grad-CAM heatmaps to visualize important regions of retinal images.
- Provide visual explanations of the model's predictions.
- Display AI-generated analysis explanations.

### 3. Patient Management
- Collect and save patient information.
- Provide a vision health awareness questionnaire.
- Maintain patient examination information for report generation.

### 4. Reporting
- Generate a complete patient examination report in PDF format.
- Include patient information and vision health responses.
- Include retinal AI analysis results and relevant retinal images.

## 🧠 Diabetic Retinopathy Classification

The system classifies retinal images into five categories:

| Class | Stage 
| 0 | No DR 
| 1 | Mild DR 
| 2 | Moderate DR 
| 3 | Severe DR 
| 4 | Proliferative DR 

## ⚙️ Project Workflow

1. Upload a retinal fundus image or select a demo image to explore the project.
2. Preprocess the retinal image.
3. Perform AI-based inference using the trained deep learning model.
4. Generate the predicted DR classification.
5. Display model output scores.
6. Generate Grad-CAM visualizations.
7. Generate an AI-based explanation.
8. Prepare and download the patient examination PDF report.

## 🛠️ Technologies Used

- **Programming:** Python
- **Frontend:** Streamlit
- **Deep Learning:** TensorFlow and Keras
- **Image Processing:** OpenCV
- **Numerical Computing:** NumPy
- **Visualization:** Matplotlib
- **Explainable AI:** Grad-CAM
- **PDF Generation:** ReportLab

## 📂 Project Structure

```text
RetinaAI/
│
├── app.py
├── requirements.txt
│
├── demo_images/
│   └── Sample retinal images
│
├── models/
│   └── Trained model files
│
├── gradcam/
│   └── Grad-CAM implementation
│
└── README.md
```

## 📊 Dataset

The project uses the **APTOS 2019 Blindness Detection Dataset** for diabetic retinopathy classification.

The original training dataset is not included in this repository.

## 🚀 Run Locally

**1. Clone the repository**

```bash
git clone https://github.com/chaithanyakv/RetinaAI.git
```

**2. Navigate to the project directory**

```bash
cd RetinaAI
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Run the Streamlit application**

```bash
streamlit run app.py
```

## ⚠️ Limitations

- This project is a research and educational prototype.
- It has not been clinically validated or approved for medical use.
- Model performance and generalization require further evaluation across diverse datasets and imaging devices.
- AI-generated results should not replace professional ophthalmological examination.

## 🔮 Future Scope

- Improve classification performance and model generalization.
- Explore diabetic macular edema detection.
- Support additional retinal imaging formats.
- Introduce multilingual patient support.
- Improve accessibility features.
- Explore integration with electronic health records.

## 👩‍💻 Project Information

**Project:** RetinaAI – Intelligent Retinal Analysis

**Domain:** Artificial Intelligence, Deep Learning and Healthcare

**Developed as:** Data Science and Engineering Academic Project

---

⭐ Thank you for visiting RetinaAI!
