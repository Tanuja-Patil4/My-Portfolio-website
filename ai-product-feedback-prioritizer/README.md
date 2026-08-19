# AI Product Feedback Prioritizer

An AI product analytics portfolio project that helps Product Managers turn unstructured customer feedback into clear, prioritised product insights.

## Problem statement

Customer feedback arrives through many channels and is often unstructured, repetitive, and difficult to analyse at scale. This makes it harder for product teams to recognise recurring problems, understand customer sentiment, and decide which improvements deserve attention first.

## Business objective

Create a lightweight analytics application that transforms customer feedback into actionable product insights. The project aims to support more evidence-based prioritisation by highlighting common issues, sentiment patterns, feedback categories, and recommended product actions.

## Target user

The primary user is a Product Manager or Product Analyst who needs a quick, structured view of customer feedback to inform product discovery, roadmap discussions, and improvement decisions.

## Proposed solution

The application loads a customer-feedback dataset, applies transparent keyword rules to classify feedback and assess sentiment, then estimates priority using sentiment, issue frequency, and customer-segment impact. Findings are presented in an interactive Streamlit dashboard. This simple approach is easy to understand and can later be extended with an LLM for richer analysis.

## Technology stack

- **Python** — application and analysis logic
- **Streamlit** — interactive web interface
- **Pandas** — feedback data preparation and analysis
- **Plotly** — interactive charts and visualisations
- **OpenAI API** — optional future enhancement for richer feedback analysis
- **Git and GitHub** — version control and portfolio publishing

## Current features

- Load and display the supplied fictional feedback dataset
- Rule-based sentiment analysis: positive, neutral, or negative
- Feedback categorisation: Bug, Feature Request, UX, Performance, or Other
- Priority scoring based on sentiment, category frequency, and business impact
- KPI cards, filters, and interactive Plotly charts
- A prioritised feedback backlog for product-management review
- Data-driven product insights and recommended next actions

## Project structure

```text
ai-product-feedback-prioritizer/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── customer_feedback.csv
├── src/
├── screenshots/
├── .gitignore
└── .env.example
```

## Getting started

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Run the dashboard with `python -m streamlit run app.py`.

## Data note

`data/customer_feedback.csv` contains fictional sample records created solely for demonstration and development. It does not represent a real company or real customers.
