# Telecom Customer Churn Dashboard

Interactive Plotly Dash dashboard for the SEN 381 project **Predicting Customer Churn for a Telecom Operator**.

## Run locally (Windows)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open the local address shown in the terminal (normally http://127.0.0.1:8050).

## Deploy

1. Upload the contents of this folder to a public GitHub repository.
2. In Render, create a new Web Service or Blueprint from that repository.
3. Use `pip install -r requirements.txt` as the build command and `gunicorn app:server` as the start command.
4. After deployment succeeds, paste your public Render URL into the final slide of the findings deck.

## Notes

- Dataset: IBM Telco Customer Churn (group-cleaned CSV).
- Dashboard is descriptive and interactive; it is not a trained machine-learning prediction service.
- Replace the group label and add group members to the PowerPoint before submitting.
