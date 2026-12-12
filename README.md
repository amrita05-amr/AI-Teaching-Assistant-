# AI Virtual Teaching Assistant 🎓

## 📌 About the Project

AI Virtual Teaching Assistant is a Python-based educational web application developed using Streamlit and Gemini AI. It helps students improve their learning experience through academic performance prediction, personalized study planning and AI-powered doubt solving.

## ✨ Features

1. Student Login
2. Admin Login
3. Student Performance Prediction
4. AI Personalized Study Planner
5. Student Progress History
6. AI Doubt Solver Chatbot

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Scikit-learn
- Random Forest Classifier
- Google Gemini API
- HTML/CSS (Streamlit UI)

## 📂 Project Structure

```text
AI_Virtual_Teaching_Assistant/
│
├── dataset/
│   └── student_data.csv
│
├── models/
│   ├── app.py
│   ├── admin.py
│   ├── train_model.py
│   ├── model.pkl
│   └── requirements.txt
│
├── .gitignore
└── README.md
```

## ⚙️ Installation

1. Clone the repository:

```bash
git clone https://github.com/amrita05-amr/AI-Teaching-Assistant-.git
```

2. Open the project folder:

```bash
cd AI-Teaching-Assistant-
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate it on Windows:

```bash
venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r models/requirements.txt
```

6. Create a `.env` file in the project root and add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

## ▶️ Run the Project

```bash
python -m streamlit run models/app.py
```

## 🎯 Objective

To provide students with an interactive learning platform that supports academic performance analysis, personalized study planning and AI-based doubt solving.

## 👩‍💻 Developed By

Amrita
