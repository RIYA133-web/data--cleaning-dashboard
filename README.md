# Data Cleaning & Analytics Dashboard

A full-stack Flask web application that lets users upload raw CSV datasets, 
automatically cleans them (removing duplicates and handling missing values), 
stores the results in a cloud MySQL database, and generates interactive 
visualizations — all without writing a single line of code.

## 🔗 Live Demo
[View Live App](https://data-cleaning-dashboard-e7w0.onrender.com)

> Note: This app uses a free-tier cloud database (Aiven) that may pause after 
> periods of inactivity. If the app shows an error, it may take a minute to 
> resume — please refresh after a short wait.

## 🛠️ Tech Stack
- **Backend:** Flask (Python)
- **Database:** MySQL (hosted on Aiven)
- **Data Processing:** Pandas
- **Visualization:** Plotly
- **Frontend:** Jinja2 Templates, Bootstrap 5
- **Deployment:** Render (Gunicorn)

## ✨ Features
- **CSV Upload** — upload any dataset via a simple web form
- **Automated Data Cleaning** — removes duplicate rows and rows with missing values using Pandas
- **Cleaning Summary** — shows before/after stats (row count, missing values, duplicates removed)
- **Cloud Database Storage** — dataset metadata stored in MySQL, cleaned files saved to disk
- **Interactive Dashboard** — view a preview of the cleaned data plus auto-generated histograms for numeric columns
- **Upload History** — browse, view, or delete all past uploads
- **Flash Messages** — instant feedback after every action

## 📁 Project Structure
```
data-cleaning-dashboard/
├── app.py                 # Main Flask app (routes, models, config)
├── init_db.py              # One-time script to create database tables
├── templates/
│   ├── base.html            # Shared layout (navbar, flash messages)
│   ├── upload.html          # CSV upload form
│   ├── dashboard.html       # Stats, data preview, charts
│   └── history.html         # List of all past uploads
├── requirements.txt
├── Procfile
└── .gitignore
```

## ⚙️ How It Works
1. User uploads a CSV file
2. Pandas removes duplicate rows and any junk "Unnamed" columns
3. Rows with missing values are dropped, and a before/after summary is calculated
4. The cleaned dataset is saved as a new CSV, and its metadata is stored in MySQL
5. The dashboard reads the cleaned file back to show a data preview and generate Plotly charts for every numeric column

## 🚀 Getting Started Locally
```bash
git clone https://github.com/RIYA133-web/data--cleaning-dashboard.git
cd data--cleaning-dashboard
pip install -r requirements.txt
```

Set your database password as an environment variable before running:
```bash
# Windows PowerShell
$env:DB_PASSWORD="your_mysql_password"

python app.py
```

Then visit `http://127.0.0.1:5000/upload-form` in your browser.

## Author
**Riya Rai**  
Data Science & AI Student  
[GitHub](https://github.com/RIYA133-web) · [LinkedIn](https://www.linkedin.com/in/riya-rai-ba41b7311)
