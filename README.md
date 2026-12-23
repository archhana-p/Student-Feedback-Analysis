# Student Feedback Analysis

A Python and SQLite application designed to collect, store, and analyze student feedback through role-based dashboards and automated performance summaries.

## Features
- **Feedback Collection & Management:** Structured handling of student and institutional feedback data.
- **Role-Based Dashboards:** Separate views and controls managed within the web application (`app.py`).
- **Automated Performance Analytics:** Dedicated analysis script (`feedback_analysis.py`) to process records and generate insights.
- **Lightweight Local Storage:** Powered by SQLite for fast setup and portability.

## Tech Stack
- **Language:** Python
- **Database:** SQLite
- **Data Handling:** Excel/CSV feedback processing

## Project Structure
```text
Student-Feedback-Analysis/
├── app.py                   # Main application with role-based dashboards
├── feedback_analysis.py     # Script for processing and analyzing feedback data
├── requirements.txt         # Python dependencies
├── .gitignore               # Excludes local databases and private datasets
└── README.md
