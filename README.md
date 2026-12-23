# EduPulse qn AI — AI-Powered Student Performance Prediction & Academic Analytics Platform

## Overview
**EduPulse qn AI** is a full-stack EdTech SaaS web application built with **Python, Streamlit, SQLite, Scikit-learn, and Plotly**. It combines real-time database analytics, machine learning regression models, an early warning student support system, and an integrated **qn AI** academic assistant.

## Folder Structure
```text
EduPulse_qnAI_Project/
├── app.py                     # Main Streamlit entry point & navigation
├── authentication.py          # Role-based Admin & Teacher login + permissions
├── database.py                # SQLite schema, CRUD operations & realistic dataset seeder
├── data_analysis.py           # KPI computation, department/semester/subject aggregations
├── prediction_model.py        # Random Forest, Linear Regression & Decision Tree + CV metrics
├── qn_ai.py                   # Controlled DB retrieval & intent engine + LLM API integration
├── dashboard.py               # Executive KPI cards & interactive Plotly charts
├── student_management.py      # CRUD forms, search/filters, student profile viewer, CSV import/export
├── reports.py                 # Downloadable Markdown & CSV early-warning reports
├── styles.css                 # Custom EdTech SaaS styling
├── requirements.txt           # Python dependencies
├── data/                      # Auto-generated SQLite database (edupulse_academic.db)
└── docs/
    └── ARCHITECTURE.md        # System architecture diagram & model evaluation notes
```

## Installation & Running in VS Code
1. Extract `EduPulse_qnAI_Project.zip` and open the folder in **VS Code**.
2. Open the integrated terminal (`Ctrl + ~`) and create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the application:
   ```bash
   streamlit run app.py
   ```

## Demo Login Credentials
- **Admin (All Departments):** `admin` / `admin123`
- **Teacher (Computer Science):** `teacher` / `teacher123`
- **Teacher (Electronics):** `ece_faculty` / `teacher123`
