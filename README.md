# 🧠 MindTrack — Mental Health Self-Tracking App

A daily mental health and lifestyle tracking web app built with **Python + Streamlit**, based on validated clinical tools (PHQ-9, GAD-7, WHO-5).

> ⚠️ **Disclaimer:** This app is a self-tracking tool only and is not intended as a clinical diagnosis. Always consult a qualified healthcare professional.

---

## 🚀 Live Demo

> _Coming soon — deploying to Streamlit Community Cloud_

---

## ✨ Features

| Module | Description |
|---|---|
| 😔 **PHQ-9** | Daily Depression Index based on the Patient Health Questionnaire |
| 😰 **GAD-7** | Daily Anxiety Index based on the Generalized Anxiety Disorder scale |
| 🌿 **WHO-5** | Daily Well-Being Index based on the WHO-5 Well-Being Index |
| 🏃 **Lifestyle Tracker** | Track sleep, exercise, hydration, mood, screen time, and more |
| 📊 **Dashboard** | Trend charts, severity donut charts, scatter correlations, and a combined normalised view |

### Dashboard Highlights
- 7-day rolling average overlays on all trend charts
- Severity colour-coded donut charts
- Sleep vs Mood and Screen Time vs Mood scatter plots with trend lines
- Combined normalised view comparing all 4 metrics on one chart
- Personalised daily lifestyle tips

---

## 🛠️ Tech Stack

- **Python 3.11+**
- **Streamlit** — UI framework
- **Pandas** — data handling
- **Matplotlib** — custom charts
- **NumPy** — data generation and calculations
- **CSV files** — lightweight local data storage (Phase 1)

---

## 📦 Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/mindtrack.git
cd mindtrack

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run main.py
```

The app will open at **http://localhost:8501**

---

## 📁 Project Structure

```
mindtrack/
├── main.py                  # Main Streamlit app
├── requirements.txt         # Python dependencies
├── phq9_results.csv         # PHQ-9 data (auto-created)
├── gad7_results.csv         # GAD-7 data (auto-created)
├── who5_results.csv         # WHO-5 data (auto-created)
├── lifestyle_results.csv    # Lifestyle data (auto-created)
└── README.md
```

---

## 🗺️ Roadmap

- [x] Phase 1 — Core assessments (PHQ-9, GAD-7, WHO-5) + Lifestyle Tracker
- [x] Phase 1.5 — Rich dashboard with rolling averages, donut charts, correlation scatter plots
- [ ] Phase 2 — Member login (SQLite + streamlit-authenticator)
- [ ] Phase 3 — Provider login (read-only patient view)
- [ ] Phase 4 — Organisation dashboard (aggregate anonymous analytics)
- [ ] Phase 5 — Deploy to Streamlit Cloud / cloud database

---

## 📸 Screenshots

> _Add screenshots here after first run_

---

## 👤 Author

**Rohit** — built as a portfolio project to demonstrate full-stack data + health tech skills.

- LinkedIn: [your-linkedin]
- GitHub: [your-github]

---

## 📄 License

MIT License — free to use and modify with attribution.
