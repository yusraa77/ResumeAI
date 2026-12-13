# ResumeAI – AI-Powered Resume Analyzer

**Your Career, Smarter.**

ResumeAI is a Python-based web application designed to help job seekers evaluate their resumes against specific job descriptions. It extracts skills from uploaded PDF resumes, identifies matching and missing skills, calculates a job match percentage, and provides recommendations to improve the resume.

## 🚀 Features

- **Resume Upload:** Upload your resume in PDF format.
- **Skill Extraction:** Automatically identify skills mentioned in the resume.
- **Job Description Analysis:** Extract required skills from a job description.
- **Resume Matching:** Compare resume skills with job requirements.
- **Match Score:** Calculate the percentage of matching skills.
- **Skill Gap Analysis:** Display matched and missing skills.
- **Improvement Recommendations:** Provide suggestions to help improve your skill profile.
- **Data Visualization:** Display analysis results using charts.
- **PDF Report:** Generate and download a PDF report containing the analysis results.

## 🛠️ Technologies Used

- **Python** – Main programming language.
- **Streamlit** – Web application framework.
- **pdfplumber** – Extract text from PDF resumes.
- **Matplotlib** – Data visualization.
- **ReportLab** – Generate downloadable PDF reports.
- **JSON** – Store the skills database and skill aliases.

## 📂 Project Structure

```text
ResumeAI/
│
├── app.py
├── skills_config.json
├── requirements.txt
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/yusraa77/ResumeAI.git
```

### 2. Navigate to the project directory

```bash
cd ResumeAI
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📊 How It Works

1. Upload your resume as a PDF file.
2. Paste the job description into the text area.
3. Click **Analyze Resume**.
4. Review your match percentage and extracted skills.
5. Explore matched skills, missing skills, and improvement recommendations.
6. Download your analysis report as a PDF.

## 🎯 Project Goal

The goal of ResumeAI is to make resume evaluation easier and help job seekers understand how their skills align with job opportunities. It provides a clear overview of skill gaps and actionable recommendations for career improvement.

## 🖥️ Application Screenshots

### 1. ResumeAI Home
![ResumeAI Home](01-resumeai-home.png)

### 2. Resume Upload & Job Description
![Resume Upload](02-resume-upload-and-job-description.png)

### 3. Resume Analysis Results
![Analysis Results](03-resume-analysis-results.png)

### 4. Skills Analytics Dashboard
![Skills Analytics](04-skills-analytics-dashboard.png)

### 5. Analysis Summary & PDF Report
![PDF Report](05-analysis-summary-and-pdf-download.png)

## 👩‍💻 Developer

**Yusraa Alahmari**

Computer Science Student | Artificial Intelligence

---

*ResumeAI – Your Career, Smarter.*
