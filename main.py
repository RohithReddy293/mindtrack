import os
from datetime import datetime

import pandas as pd
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

st.set_page_config(page_title="MindTrack – Mental Health Assessment", layout="wide", page_icon="🧠")

# ─────────────────────────────────────────────
# Custom CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────
OPTIONS = [
    ("Not at all today", 0),
    ("A little today", 1),
    ("Quite a bit today", 2),
    ("Extremely today", 3),
]

PHQ9_QUESTIONS = [
    "1. Little interest or pleasure in doing things",
    "2. Feeling down, depressed, or hopeless",
    "3. Trouble falling or staying asleep, or sleeping too much",
    "4. Feeling tired or having little energy",
    "5. Poor appetite or overeating",
    "6. Feeling bad about yourself — or that you are a failure or have let yourself or your family down",
    "7. Trouble concentrating on things, such as reading the newspaper or watching television",
    "8. Moving or speaking so slowly that other people could have noticed. Or the opposite — being so fidgety or restless",
    "9. Thoughts that you would be better off dead or of hurting yourself in some way",
]
GAD7_QUESTIONS = [
    "1. Feeling nervous, anxious, or on edge",
    "2. Not being able to stop or control worrying",
    "3. Worrying too much about different things",
    "4. Trouble relaxing",
    "5. Being so restless that it is hard to sit still",
    "6. Becoming easily annoyed or irritable",
    "7. Feeling afraid as if something awful might happen",
]
WHO5_QUESTIONS = [
    "1. I have felt cheerful and in good spirits",
    "2. I have felt calm and relaxed",
    "3. I have felt active and vigorous",
    "4. I woke up feeling fresh and rested",
    "5. My daily life has been filled with things that interest me",
]
WHO5_OPTIONS = [
    ("At no time", 0),
    ("Some of the time", 1),
    ("Less than half the time", 2),
    ("More than half the time", 3),
    ("Most of the time", 4),
    ("All of the time", 5),
]

FILE_NAME      = "phq9_results.csv"
GAD7_FILE      = "gad7_results.csv"
WHO5_FILE      = "who5_results.csv"
LIFESTYLE_FILE = "lifestyle_results.csv"

SEVERITY_COLORS = {
    "Minimal":            "#2ecc71",
    "Mild":               "#f1c40f",
    "Moderate":           "#e67e22",
    "Moderately Severe":  "#e74c3c",
    "Severe":             "#8e1c1c",
    "Low well-being":     "#e74c3c",
    "Moderate well-being":"#f1c40f",
    "Good well-being":    "#2ecc71",
}

# ─────────────────────────────────────────────
# Scoring helpers
# ─────────────────────────────────────────────
def severity_phq9(score):
    if score <= 4:    return "Minimal"
    elif score <= 9:  return "Mild"
    elif score <= 14: return "Moderate"
    elif score <= 19: return "Moderately Severe"
    else:             return "Severe"

def severity_gad7(score):
    if score <= 4:    return "Minimal"
    elif score <= 9:  return "Mild"
    elif score <= 14: return "Moderate"
    else:             return "Severe"

def score_who5(responses):
    return sum(responses)

def classify_who5(percent_score):
    if percent_score < 29:    return "Low well-being"
    elif percent_score <= 50: return "Moderate well-being"
    else:                     return "Good well-being"

def ensure_csv_columns(file_path, required_cols, default_values=None):
    if not os.path.exists(file_path):
        return
    df = pd.read_csv(file_path)
    default_values = default_values or {}
    missing = [c for c in required_cols if c not in df.columns]
    if not missing:
        return
    for col in missing:
        df[col] = default_values.get(col, "")
    ordered = required_cols + [c for c in df.columns if c not in required_cols]
    df[ordered].to_csv(file_path, index=False)

def save_to_csv(file_path, data, required_cols):
    ensure_csv_columns(file_path, required_cols)
    df_new = pd.DataFrame([data])
    if os.path.exists(file_path):
        df_new.to_csv(file_path, mode="a", header=False, index=False)
    else:
        df_new.to_csv(file_path, index=False)

# ─────────────────────────────────────────────
# Chart helpers
# ─────────────────────────────────────────────
def rolling_trend_chart(df, score_col, title, color="#6c63ff", window=7):
    df = df.copy().sort_values("timestamp")
    df["rolling"] = df[score_col].rolling(window, min_periods=1).mean()
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.fill_between(df["timestamp"], df[score_col], alpha=0.15, color=color)
    ax.plot(df["timestamp"], df[score_col], color=color, alpha=0.4, linewidth=1, label="Daily")
    ax.plot(df["timestamp"], df["rolling"], color=color, linewidth=2.2, label=f"{window}-day avg")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.xticks(rotation=30, fontsize=8)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=8)
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#fafafa")
    fig.patch.set_facecolor("#fafafa")
    plt.tight_layout()
    return fig

def severity_donut(counts, title):
    colors = [SEVERITY_COLORS.get(k, "#aaa") for k in counts.index]
    fig, ax = plt.subplots(figsize=(4, 4))
    ax.pie(
        counts.values, labels=counts.index, autopct="%1.0f%%",
        colors=colors, startangle=90,
        wedgeprops=dict(width=0.5, edgecolor="white"),
        textprops={"fontsize": 9},
    )
    ax.set_title(title, fontsize=11, fontweight="bold")
    fig.patch.set_facecolor("#fafafa")
    plt.tight_layout()
    return fig

def scatter_chart(df, x_col, y_col, title, color="#6c63ff"):
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.scatter(df[x_col], df[y_col], alpha=0.5, color=color, s=40)
    if len(df) > 2:
        z = np.polyfit(df[x_col].astype(float), df[y_col].astype(float), 1)
        xs = np.linspace(df[x_col].min(), df[x_col].max(), 100)
        ax.plot(xs, np.poly1d(z)(xs), color="#e74c3c", linewidth=1.5, linestyle="--", label="Trend")
        ax.legend(fontsize=9)
    ax.set_xlabel(x_col.replace("_", " ").title(), fontsize=9)
    ax.set_ylabel(y_col.replace("_", " ").title(), fontsize=9)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#fafafa")
    fig.patch.set_facecolor("#fafafa")
    plt.tight_layout()
    return fig

def multi_trend_chart(dfs, score_cols, title, colors):
    fig, ax = plt.subplots(figsize=(10, 3.8))
    for label, df in dfs.items():
        col = score_cols[label]
        df = df.copy().sort_values("timestamp")
        series = df[col].rolling(7, min_periods=1).mean()
        mn, mx = series.min(), series.max()
        norm = (series - mn) / (mx - mn + 1e-9) * 100
        ax.plot(df["timestamp"], norm, label=label, color=colors[label], linewidth=2)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.xticks(rotation=30, fontsize=8)
    ax.set_ylabel("Normalised score (0–100)", fontsize=9)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#fafafa")
    fig.patch.set_facecolor("#fafafa")
    plt.tight_layout()
    return fig

# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────
st.sidebar.title("🧠 MindTrack")
st.sidebar.caption("Mental Health Self-Tracking")
st.sidebar.divider()
page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Home",
        "😔 Daily Depression Index",
        "😰 Daily Anxiety Index",
        "🌿 Daily Well-Being Index",
        "🏃 Daily Lifestyle Tracker",
        "📊 Dashboard",
    ],
)
st.sidebar.divider()
st.sidebar.caption("⚠️ This app is a self-tracking tool, not a clinical diagnosis. Always consult a healthcare professional.")

# ─────────────────────────────────────────────
# HOME
# ─────────────────────────────────────────────
if page == "🏠 Home":
    st.title("🧠 MindTrack — Mental Health Self-Tracking")
    st.markdown("Welcome to **MindTrack**, a daily mental health and lifestyle tracking tool. Use the sidebar to navigate.")

    col1, col2, col3, col4 = st.columns(4)
    col1.info("**😔 PHQ-9**\nDaily Depression Index")
    col2.info("**😰 GAD-7**\nDaily Anxiety Index")
    col3.info("**🌿 WHO-5**\nDaily Well-Being Index")
    col4.info("**🏃 Lifestyle**\nSleep · Exercise · Mood")

    st.divider()
    st.markdown("""
### How to use
1. Fill in one or more daily assessments each day.
2. Visit the **Dashboard** to see your trends over time.
3. Use the insights to notice patterns and make positive changes.

> _Consistency is key — even a few entries per week gives meaningful data._
    """)

    st.divider()
    st.subheader("📈 Your Data At a Glance")
    files = {"PHQ-9 entries": FILE_NAME, "GAD-7 entries": GAD7_FILE,
             "WHO-5 entries": WHO5_FILE, "Lifestyle entries": LIFESTYLE_FILE}
    cols = st.columns(4)
    for i, (label, path) in enumerate(files.items()):
        count = len(pd.read_csv(path)) if os.path.exists(path) else 0
        cols[i].metric(label, count)

# ─────────────────────────────────────────────
# PAGE: PHQ-9
# ─────────────────────────────────────────────
elif page == "😔 Daily Depression Index":
    st.title("😔 Daily Depression Index (PHQ-9 based)")
    st.caption("Daily self-tracking tool — not a diagnosis. If you are in immediate danger, call emergency services.")

    with st.form("phq9_form"):
        responses = []
        for q in PHQ9_QUESTIONS:
            choice = st.radio(q, [o[0] for o in OPTIONS], horizontal=True)
            responses.append(dict(OPTIONS)[choice])
        submitted = st.form_submit_button("Submit Daily Depression Index", use_container_width=True)

    if submitted:
        total = sum(responses)
        sev   = severity_phq9(total)
        q9    = responses[8]

        st.markdown("## Results")
        c1, c2 = st.columns(2)
        c1.metric("PHQ-9 Total Score", total, help="Range: 0–27")
        c2.metric("Severity", sev)
        color = SEVERITY_COLORS.get(sev, "#aaa")
        st.markdown(f'<div style="height:8px;background:{color};border-radius:4px;margin-bottom:1rem"></div>', unsafe_allow_html=True)

        if q9 > 0:
            st.error("⚠️ Safety Notice: You indicated thoughts of self-harm. If you are in immediate danger, call **911**.")
            st.info("📞 US Crisis Support: Call or text **988** (Suicide & Crisis Lifeline).")
        else:
            st.success("✅ No self-harm indicator selected on Q9.")

        save_to_csv(FILE_NAME, {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "index_type": "Daily Depression Index (PHQ-9 based)",
            "total_score": total, "severity": sev,
        }, ["timestamp", "index_type", "total_score", "severity"])
        st.caption("✅ Saved. Go to Dashboard to see trends.")

# ─────────────────────────────────────────────
# PAGE: GAD-7
# ─────────────────────────────────────────────
elif page == "😰 Daily Anxiety Index":
    st.title("😰 Daily Anxiety Index (GAD-7 based)")
    st.caption("Daily self-tracking tool — not a diagnosis.")

    with st.form("gad7_form"):
        responses = []
        for q in GAD7_QUESTIONS:
            choice = st.radio(q, [o[0] for o in OPTIONS], horizontal=True)
            responses.append(dict(OPTIONS)[choice])
        submitted = st.form_submit_button("Submit Daily Anxiety Index", use_container_width=True)

    if submitted:
        total = sum(responses)
        sev   = severity_gad7(total)

        st.markdown("## Results")
        c1, c2 = st.columns(2)
        c1.metric("GAD-7 Total Score", total, help="Range: 0–21")
        c2.metric("Severity", sev)
        color = SEVERITY_COLORS.get(sev, "#aaa")
        st.markdown(f'<div style="height:8px;background:{color};border-radius:4px;margin-bottom:1rem"></div>', unsafe_allow_html=True)

        save_to_csv(GAD7_FILE, {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "index_type": "Daily Anxiety Index (GAD-7 based)",
            "total_score": total, "severity": sev,
        }, ["timestamp", "index_type", "total_score", "severity"])
        st.caption("✅ Saved. Go to Dashboard to see trends.")

# ─────────────────────────────────────────────
# PAGE: WHO-5
# ─────────────────────────────────────────────
elif page == "🌿 Daily Well-Being Index":
    st.title("🌿 Daily Well-Being Index (WHO-5 based)")
    st.caption("Daily self-tracking tool — not a diagnosis.")
    st.info("ℹ️ A WHO-5 score below 50% may indicate a need for further professional screening.")

    with st.form("who5_form"):
        responses = []
        for q in WHO5_QUESTIONS:
            choice = st.radio(q, [o[0] for o in WHO5_OPTIONS], horizontal=True)
            responses.append(dict(WHO5_OPTIONS)[choice])
        submitted = st.form_submit_button("Submit Daily Well-Being Index", use_container_width=True)

    if submitted:
        raw_total = score_who5(responses)
        percent   = raw_total * 4
        status    = classify_who5(percent)

        st.markdown("## Results")
        c1, c2 = st.columns(2)
        c1.metric("WHO-5 Score (%)", percent, help="Range: 0–100%")
        c2.metric("Interpretation", status)
        if percent <= 50:
            st.warning("⚠️ Your score is below 50%. Consider speaking with a healthcare professional.")

        save_to_csv(WHO5_FILE, {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "index_type": "Daily Well-Being Index (WHO-5 based)",
            "raw_score": raw_total, "percent_score": percent, "interpretation": status,
        }, ["timestamp", "index_type", "raw_score", "percent_score", "interpretation"])
        st.caption("✅ Saved. Go to Dashboard to see trends.")

# ─────────────────────────────────────────────
# PAGE: Lifestyle Tracker
# ─────────────────────────────────────────────
elif page == "🏃 Daily Lifestyle Tracker":
    st.title("🏃 Daily Lifestyle Tracker")
    st.caption("Track daily habits closely linked to mental health outcomes.")

    with st.form("lifestyle_form"):
        st.subheader("😴 Sleep")
        sleep_hours   = st.slider("Hours slept last night", 0.0, 12.0, 7.0, 0.5)
        sleep_quality = st.radio("Sleep quality", ["Poor", "Fair", "Good", "Excellent"], horizontal=True)

        st.divider()
        st.subheader("🏋️ Physical Activity")
        exercise_done    = st.radio("Did you exercise today?", ["No", "Yes"], horizontal=True)
        exercise_minutes = 0
        if exercise_done == "Yes":
            exercise_minutes = st.slider("Exercise duration (minutes)", 5, 180, 30, 5)
        exercise_type = st.selectbox("Type of activity",
            ["None","Walking","Running","Gym / Weights","Yoga / Stretching","Cycling","Sports","Other"])

        st.divider()
        st.subheader("💧 Hydration & Nutrition")
        water_glasses = st.slider("Glasses of water today", 0, 20, 8)
        meals_today   = st.slider("Proper meals today", 0, 5, 3)
        diet_quality  = st.radio("Diet quality today",
            ["Very unhealthy","Somewhat unhealthy","Neutral","Fairly healthy","Very healthy"], horizontal=True)

        st.divider()
        st.subheader("📱 Screen & Outdoor Time")
        screen_hours    = st.slider("Non-work screen time (hours)", 0.0, 16.0, 3.0, 0.5)
        outdoor_minutes = st.slider("Time spent outdoors (minutes)", 0, 300, 30, 5)

        st.divider()
        st.subheader("🤝 Social Interaction")
        social_interaction = st.radio("Meaningful social interaction today",
            ["None","A little","Moderate","A lot"], horizontal=True)

        st.divider()
        st.subheader("😊 Overall Mood & Notes")
        mood_score = st.slider("Overall mood today (1 = very low, 10 = excellent)", 1, 10, 5)
        daily_note = st.text_area("Optional note", max_chars=500,
                                  placeholder="e.g., stressful meeting, skipped lunch...")

        submitted = st.form_submit_button("💾 Save Today's Lifestyle Entry", use_container_width=True)

    if submitted:
        st.markdown("## Today's Summary")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("😴 Sleep",    f"{sleep_hours}h")
        c2.metric("🏋️ Exercise", f"{exercise_minutes} min")
        c3.metric("💧 Water",    f"{water_glasses} glasses")
        c4.metric("😊 Mood",     f"{mood_score}/10")

        tips = []
        if sleep_hours < 6:          tips.append("⚠️ Less than 6h sleep. Aim for 7–9h for better mental health.")
        if exercise_done == "No":    tips.append("💡 No exercise today — even a 10-minute walk can lift mood.")
        if water_glasses < 6:        tips.append("💧 Try to drink at least 6–8 glasses of water daily.")
        if screen_hours > 6:         tips.append("📱 High screen time. Try a digital wind-down before bed.")
        if social_interaction=="None":tips.append("🤝 No social interaction. Connecting with someone helps mood.")
        if outdoor_minutes < 15:     tips.append("☀️ Less than 15 min outdoors. Sunlight regulates mood and sleep.")

        if tips:
            st.subheader("💬 Personalised Tips")
            for tip in tips:
                st.info(tip)
        else:
            st.success("🎉 Great job! Your lifestyle habits look well-balanced today.")

        data = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "sleep_hours": sleep_hours, "sleep_quality": sleep_quality,
            "exercise_done": exercise_done, "exercise_minutes": exercise_minutes,
            "exercise_type": exercise_type, "water_glasses": water_glasses,
            "meals_today": meals_today, "diet_quality": diet_quality,
            "screen_hours": screen_hours, "social_interaction": social_interaction,
            "outdoor_minutes": outdoor_minutes, "mood_score": mood_score, "daily_note": daily_note,
        }
        save_to_csv(LIFESTYLE_FILE, data, list(data.keys()))
        st.caption("✅ Saved. Visit Dashboard → Lifestyle tab to see trends.")

# ─────────────────────────────────────────────
# PAGE: Dashboard
# ─────────────────────────────────────────────
else:
    st.title("📊 Dashboard")
    st.caption("Your personal mental health trends over time.")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["😔 Depression", "😰 Anxiety", "🌿 Well-Being", "🏃 Lifestyle", "🔍 Combined View"]
    )

    # ── PHQ-9 ────────────────────────────────
    with tab1:
        st.subheader("PHQ-9 — Depression Tracker")
        if not os.path.exists(FILE_NAME):
            st.warning("No PHQ-9 data yet.")
        else:
            df = pd.read_csv(FILE_NAME)
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
            df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
            latest = df.iloc[-1]
            prev   = df.iloc[-2] if len(df) > 1 else latest
            delta  = int(latest["total_score"]) - int(prev["total_score"])

            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Total Submissions", len(df))
            c2.metric("Latest Score", int(latest["total_score"]), delta=f"{delta:+d}", delta_color="inverse")
            c3.metric("Severity", str(latest["severity"]))
            c4.metric("7-day Average", round(df["total_score"].tail(7).mean(), 1))
            st.divider()

            st.pyplot(rolling_trend_chart(df, "total_score", "PHQ-9 Score Trend (with 7-day average)", "#e74c3c"))
            st.divider()

            col_a, col_b = st.columns([1, 2])
            with col_a:
                st.pyplot(severity_donut(df["severity"].value_counts(), "Severity Distribution"))
            with col_b:
                st.subheader("Recent Records")
                st.dataframe(df.tail(10)[["timestamp","total_score","severity"]], use_container_width=True)

    # ── GAD-7 ────────────────────────────────
    with tab2:
        st.subheader("GAD-7 — Anxiety Tracker")
        if not os.path.exists(GAD7_FILE):
            st.warning("No GAD-7 data yet.")
        else:
            df = pd.read_csv(GAD7_FILE)
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
            df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
            latest = df.iloc[-1]
            prev   = df.iloc[-2] if len(df) > 1 else latest
            delta  = int(latest["total_score"]) - int(prev["total_score"])

            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Total Submissions", len(df))
            c2.metric("Latest Score", int(latest["total_score"]), delta=f"{delta:+d}", delta_color="inverse")
            c3.metric("Severity", str(latest["severity"]))
            c4.metric("7-day Average", round(df["total_score"].tail(7).mean(), 1))
            st.divider()

            st.pyplot(rolling_trend_chart(df, "total_score", "GAD-7 Score Trend (with 7-day average)", "#e67e22"))
            st.divider()

            col_a, col_b = st.columns([1, 2])
            with col_a:
                st.pyplot(severity_donut(df["severity"].value_counts(), "Severity Distribution"))
            with col_b:
                st.subheader("Recent Records")
                st.dataframe(df.tail(10)[["timestamp","total_score","severity"]], use_container_width=True)

    # ── WHO-5 ────────────────────────────────
    with tab3:
        st.subheader("WHO-5 — Well-Being Tracker")
        if not os.path.exists(WHO5_FILE):
            st.warning("No well-being data yet.")
        else:
            df = pd.read_csv(WHO5_FILE)
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
            df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
            latest = df.iloc[-1]
            prev   = df.iloc[-2] if len(df) > 1 else latest
            delta  = int(latest["percent_score"]) - int(prev["percent_score"])

            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Total Entries", len(df))
            c2.metric("Latest Score (%)", int(latest["percent_score"]), delta=f"{delta:+d}")
            c3.metric("Interpretation", str(latest["interpretation"]))
            c4.metric("7-day Average", round(df["percent_score"].tail(7).mean(), 1))
            st.divider()

            st.pyplot(rolling_trend_chart(df, "percent_score", "WHO-5 Well-Being Trend (with 7-day average)", "#2ecc71"))
            st.divider()

            col_a, col_b = st.columns([1, 2])
            with col_a:
                st.pyplot(severity_donut(df["interpretation"].value_counts(), "Well-Being Distribution"))
            with col_b:
                st.subheader("Recent Records")
                st.dataframe(df.tail(10)[["timestamp","percent_score","interpretation"]], use_container_width=True)

    # ── Lifestyle ────────────────────────────
    with tab4:
        st.subheader("Lifestyle Tracker Dashboard")
        if not os.path.exists(LIFESTYLE_FILE):
            st.warning("No lifestyle data yet.")
        else:
            df = pd.read_csv(LIFESTYLE_FILE)
            df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
            df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
            latest = df.iloc[-1]

            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Total Entries", len(df))
            c2.metric("Latest Mood", f"{int(latest['mood_score'])}/10")
            c3.metric("Latest Sleep", f"{latest['sleep_hours']}h")
            c4.metric("Avg Water (7d)", f"{round(df['water_glasses'].tail(7).mean(),1)} glasses")
            st.divider()

            st.pyplot(rolling_trend_chart(df, "mood_score", "Mood Score Trend", "#9b59b6"))
            st.pyplot(rolling_trend_chart(df, "sleep_hours", "Sleep Hours Trend", "#3498db"))
            st.divider()

            st.subheader("Correlations")
            col_a, col_b = st.columns(2)
            with col_a:
                st.pyplot(scatter_chart(df, "sleep_hours", "mood_score", "Sleep Hours vs Mood", "#3498db"))
            with col_b:
                st.pyplot(scatter_chart(df, "screen_hours", "mood_score", "Screen Time vs Mood", "#e74c3c"))

            st.divider()
            col_c, col_d = st.columns(2)
            with col_c:
                st.subheader("Sleep Quality Distribution")
                st.bar_chart(df["sleep_quality"].value_counts())
            with col_d:
                st.subheader("Social Interaction Distribution")
                st.bar_chart(df["social_interaction"].value_counts())

            st.divider()
            st.subheader("Recent Lifestyle Records")
            display_cols = ["timestamp","mood_score","sleep_hours","sleep_quality",
                            "exercise_minutes","water_glasses","screen_hours",
                            "social_interaction","outdoor_minutes","diet_quality"]
            avail = [c for c in display_cols if c in df.columns]
            st.dataframe(df[avail].tail(15), use_container_width=True)

    # ── Combined View ─────────────────────────
    with tab5:
        st.subheader("🔍 Combined Trend View")
        st.caption("All scores normalised to 0–100 so they can be compared on the same chart.")

        if not all(os.path.exists(f) for f in [FILE_NAME, GAD7_FILE, WHO5_FILE, LIFESTYLE_FILE]):
            st.warning("Submit all 4 trackers at least once to see the combined view.")
        else:
            phq_df  = pd.read_csv(FILE_NAME);      phq_df["timestamp"]  = pd.to_datetime(phq_df["timestamp"],  errors="coerce")
            gad_df  = pd.read_csv(GAD7_FILE);      gad_df["timestamp"]  = pd.to_datetime(gad_df["timestamp"],  errors="coerce")
            who_df  = pd.read_csv(WHO5_FILE);       who_df["timestamp"]  = pd.to_datetime(who_df["timestamp"],  errors="coerce")
            life_df = pd.read_csv(LIFESTYLE_FILE); life_df["timestamp"] = pd.to_datetime(life_df["timestamp"], errors="coerce")

            dfs    = {"Depression (PHQ-9)": phq_df.dropna(subset=["timestamp"]),
                      "Anxiety (GAD-7)":    gad_df.dropna(subset=["timestamp"]),
                      "Well-Being (WHO-5)": who_df.dropna(subset=["timestamp"]),
                      "Mood (Lifestyle)":   life_df.dropna(subset=["timestamp"])}
            cols   = {"Depression (PHQ-9)": "total_score",
                      "Anxiety (GAD-7)":    "total_score",
                      "Well-Being (WHO-5)": "percent_score",
                      "Mood (Lifestyle)":   "mood_score"}
            colors = {"Depression (PHQ-9)": "#e74c3c",
                      "Anxiety (GAD-7)":    "#e67e22",
                      "Well-Being (WHO-5)": "#2ecc71",
                      "Mood (Lifestyle)":   "#9b59b6"}

            st.pyplot(multi_trend_chart(dfs, cols, "All Metrics — 7-day Rolling Average (Normalised)", colors))

            st.divider()
            st.subheader("Latest Snapshot")
            snap_cols = st.columns(4)
            snap_data = [
                ("😔 Depression", phq_df.sort_values("timestamp").iloc[-1]["severity"],
                 int(phq_df.sort_values("timestamp").iloc[-1]["total_score"]), "/27"),
                ("😰 Anxiety",    gad_df.sort_values("timestamp").iloc[-1]["severity"],
                 int(gad_df.sort_values("timestamp").iloc[-1]["total_score"]), "/21"),
                ("🌿 Well-Being", who_df.sort_values("timestamp").iloc[-1]["interpretation"],
                 int(who_df.sort_values("timestamp").iloc[-1]["percent_score"]), "%"),
                ("😊 Mood", "—",
                 int(life_df.sort_values("timestamp").iloc[-1]["mood_score"]), "/10"),
            ]
            for i, (label, sev, score, unit) in enumerate(snap_data):
                with snap_cols[i]:
                    st.metric(label, f"{score}{unit}")
                    if sev != "—":
                        color = SEVERITY_COLORS.get(sev, "#aaa")
                        st.markdown(
                            f'<div style="background:{color};border-radius:4px;padding:3px 8px;'
                            f'color:white;font-size:0.8rem;display:inline-block">{sev}</div>',
                            unsafe_allow_html=True)
