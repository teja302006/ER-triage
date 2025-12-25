# Emergency Room Patient Triage Prediction (Web App)

This project demonstrates a probability-driven ER triage web application using Python (Flask), Bootstrap, and mathematical models (Bayes, Poisson, Exponential, Markov, linear algebra).

Quick start

1. Create a virtualenv and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend\requirements.txt
```

2. Run the app:

```powershell
python backend\app.py
```

3. Open http://127.0.0.1:5000 in your browser.

Project layout

- `backend/` — Flask app and math modules
- `frontend/` — HTML templates and static assets
- `data/` — SQLite database (created automatically)

View stored patient records

- After running the app, visit `http://127.0.0.1:5000/patients` to see previously registered patients.
- Click `Export CSV` on that page or visit `http://127.0.0.1:5000/export` to download all records as a CSV file.

Notes

- The system uses hand-crafted Bayesian priors and simple queueing/Markov examples for demonstration and academic purposes.
- Expand `probability_model.py` and `statistics.py` to integrate more advanced analyses and experiments.
