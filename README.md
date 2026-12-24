# 👁️ RetinaAI – Intelligent Retinal Analysis

**See Clearly. Understand Better.**

RetinaAI is an AI-powered diabetic retinopathy analysis project designed to classify retinal fundus images into five stages of diabetic retinopathy and provide visual explanations using Grad-CAM.

## 🎯 Project Overview

Diabetic retinopathy is an eye complication associated with diabetes that can lead to vision loss if not detected and managed appropriately.

RetinaAI explores how deep learning can support retinal image analysis by providing automated classification and visual explanations.

## ✨ Key Features

- Upload retinal fundus images.
- AI-based classification into five DR stages.
- Display model output scores.
- Grad-CAM heatmap visualization.
- Patient information form.
- Vision loss awareness section.
- Downloadable PDF report.

## 🧠 DR Classification

1. No DR
2. Mild DR
3. Moderate DR
4. Severe DR
5. Proliferative DR

## 🛠️ Technologies Used

- Python
- Streamlit
- TensorFlow / Keras
- NumPy
- OpenCV
- Matplotlib
- Grad-CAM
- ReportLab

## ⚙️ Project Workflow

1. Upload a retinal fundus image.
2. Preprocess the image.
3. Pass it to the trained CNN model.
4. Generate a DR classification.
5. Display model output scores.
6. Generate a Grad-CAM visualization.
7. Provide an AI-generated explanation and downloadable report.

## 📊 Dataset

The model was trained using the APTOS 2019 Blindness Detection dataset.

The training dataset is not included in this repository.

## 🚀 Run Locally

Clone the repository:

```bash
git clone https://github.com/chaithanyakv/RetinaAI.git
cd RetinaAI
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## ⚠️ Limitations

This project is an educational and research prototype. Its predictions and visual explanations are not clinically validated and must not be used as a substitute for professional eye examination or medical diagnosis.

## 🔮 Future Scope

- Improve model performance and generalization.
- Validate using diverse retinal datasets.
- Explore additional retinal conditions.
- Improve accessibility and multilingual support.
- Further develop clinical workflow integration.

---

**Developed as an AI and Data Science engineering project.**
