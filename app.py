import sqlite3
import hashlib
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from streamlit_mic_recorder import mic_recorder

# ------------------------------------------------------------
# Page setup must be the first Streamlit command.
# ------------------------------------------------------------
st.set_page_config(
    page_title="InterviewMate | AI Interview Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# Load project modules safely so import problems appear on page.
# ------------------------------------------------------------
try:
    from modules.ai_interviewer import (
        start_interview,
        continue_interview,
        get_ai_response,
        transcribe_audio,
    )
    from modules.evaluator import evaluate_interview
    from modules.database import create_database, save_interview, get_interviews

    MODULE_ERROR = None
except Exception as exc:
    MODULE_ERROR = str(exc)

# ------------------------------------------------------------
# Database and session state
# ------------------------------------------------------------
if MODULE_ERROR is None:
    try:
        create_database()
        DATABASE_ERROR = None
    except Exception as exc:
        DATABASE_ERROR = str(exc)
else:
    DATABASE_ERROR = None

DEFAULTS = {
    "messages": [],
    "active": False,
    "candidate_name": "",
    "category": "",
    "difficulty": "Intermediate",
    "total_questions": 5,
    "answered_questions": 0,
    "report": None,
    "report_saved": False,
    "resume_analysis": None,
    "default_difficulty": "Intermediate",
    "default_question_count": 5,
    "navigation": "🏠 Dashboard",
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------
def get_history():
    """Return interview history in the format used by database.py."""
    try:
        return get_interviews()
    except Exception:
        return []


def make_transcript():
    return "\n\n".join(
        f"{item['role'].upper()}: {item['content']}"
        for item in st.session_state.messages
    )


def save_report():
    """Evaluate and save the current interview exactly once."""
    transcript = make_transcript()
    report = evaluate_interview(
        transcript,
        st.session_state.category,
        st.session_state.difficulty,
    )

    if not isinstance(report, str) or report.startswith("AI Service Error:"):
        st.error(str(report))
        return False

    st.session_state.report = report

    if not st.session_state.report_saved:
        save_interview(
            st.session_state.candidate_name,
            st.session_state.category,
            st.session_state.difficulty,
            transcript,
            report,
        )
        st.session_state.report_saved = True

    return True


def clear_interview():
    st.session_state.messages = []
    st.session_state.active = False
    st.session_state.candidate_name = ""
    st.session_state.category = ""
    st.session_state.answered_questions = 0
    st.session_state.report = None
    st.session_state.report_saved = False


def get_latest_report():
    try:
        connection = sqlite3.connect("interview_history.db")
        row = connection.execute(
            "SELECT report, category, date FROM interviews "
            "ORDER BY id DESC LIMIT 1"
        ).fetchone()
        connection.close()
        return row
    except Exception:
        return None


# ------------------------------------------------------------
# Styling
# ------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: Inter, sans-serif; }
    .stApp { background: #F4F6FC; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827, #252B45);
    }
    [data-testid="stSidebar"] * { color: white; }
    .hero {
        padding: 34px; border-radius: 20px; color: white;
        background: linear-gradient(120deg, #172554, #4338CA, #6366F1);
        margin-bottom: 22px;
    }
    .hero h1 { color: white; font-size: 34px; font-weight: 800; }
    .hero p { color: #E0E7FF; font-size: 16px; }
    .feature-card {
        background: white; padding: 20px; border-radius: 16px;
        border: 1px solid #E5E7EB; min-height: 125px;
        margin-bottom: 14px;
    }
    .feature-card h3 { color: #312E81; font-size: 18px; }
    .feature-card p { color: #64748B; }
    div.stButton > button { border-radius: 10px; min-height: 42px; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# Visible diagnostics instead of a silent blank application.
# ------------------------------------------------------------
if MODULE_ERROR:
    st.title("🎯 InterviewMate")
    st.error("The project modules could not be imported.")
    st.code(MODULE_ERROR)
    st.info(
        "Check that the modules folder contains __init__.py, "
        "ai_interviewer.py, evaluator.py and database.py."
    )
    st.stop()

if DATABASE_ERROR:
    st.title("🎯 InterviewMate")
    st.error(f"Could not initialise the interview database: {DATABASE_ERROR}")
    st.stop()


# ------------------------------------------------------------
# Sidebar navigation
# ------------------------------------------------------------
PAGES = [
    "🏠 Dashboard",
    "🎤 Start Interview",
    "📄 Resume Analyzer",
    "📊 Performance Analytics",
    "📚 Learning Recommendations",
    "🕘 Interview History",
    "⚙️ Settings",
    "ℹ️ About",
]

with st.sidebar:
    st.markdown("# 🎯 InterviewMate")
    st.caption("YOUR AI INTERVIEW COMPANION")
    st.divider()

    selected_page = st.radio(
        "MAIN MENU",
        PAGES,
        key="navigation",
    )

    st.divider()
    st.markdown("### 💡 Quick Tips")
    st.write("🎯 Practise regularly")
    st.write("💬 Explain your answers clearly")
    st.write("🧠 Review topics you find difficult")
    st.write("📈 Learn from your feedback")
    st.divider()
    st.caption("Python · Streamlit · Groq AI")


# ------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------
if selected_page == "🏠 Dashboard":
    st.markdown(
        """
        <div class="hero">
            <h1>Welcome to InterviewMate 🚀</h1>
            <p>Your AI-powered interview preparation platform.
            Practise, review your answers and improve step by step.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = get_history()
    col1, col2, col3 = st.columns(3)
    col1.metric("🎤 Total Interviews", len(history))
    col2.metric("📚 Interview Categories", 10)
    col3.metric("⚡ Difficulty Levels", 3)

    st.subheader("Explore your preparation tools")
    cards = [
        ("🎤", "AI Mock Interview", "Practise one question at a time with an AI interviewer."),
        ("📄", "Resume Analyzer", "Upload a PDF or TXT resume for constructive feedback."),
        ("📊", "Performance Analytics", "Explore your interview activity and practice patterns."),
        ("🧠", "Smart Interviewer", "Receive relevant next questions based on your answers."),
        ("📚", "Learning Recommendations", "Review feedback and plan what to study next."),
        ("🕘", "Interview History", "View your saved interview sessions."),
    ]
    columns = st.columns(3)
    for index, (icon, title, description) in enumerate(cards):
        with columns[index % 3]:
            st.markdown(
                f'<div class="feature-card"><h3>{icon} {title}</h3>'
                f'<p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.info("Use the menu on the left to open any feature.")


# ------------------------------------------------------------
# Start interview
# ------------------------------------------------------------
elif selected_page == "🎤 Start Interview":
    st.title("🎤 AI Mock Interview")
    st.write("Your interviewer will ask one question at a time.")

    if not st.session_state.active:
        categories = {
            "🐍 Python Programming": "Python Programming",
            "☕ Java Programming": "Java Programming",
            "💻 C & C++ Programming": "C and C++ Programming",
            "🧩 Data Structures & Algorithms": "Data Structures and Algorithms",
            "🗄️ Database Management": "Database Management",
            "📊 Data Science": "Data Science",
            "🤖 Machine Learning": "Machine Learning",
            "🌐 Web Development": "Web Development",
            "🤝 HR Interview": "HR Interview",
            "⚙️ Technical Interview": "Technical Interview",
        }

        with st.container(border=True):
            st.subheader("👤 Candidate details")
            name = st.text_input("Full name", placeholder="Enter your name")
            category_label = st.selectbox("Interview category", list(categories.keys()))
            difficulty = st.selectbox(
                "Difficulty",
                ["Beginner", "Intermediate", "Advanced"],
                index=["Beginner", "Intermediate", "Advanced"].index(
                    st.session_state.default_difficulty
                ),
            )
            question_count = st.selectbox(
                "Number of questions",
                [5, 8, 10],
                index=[5, 8, 10].index(st.session_state.default_question_count),
            )

            st.info(
                "The selected number is the number of answers you will submit. "
                "The final report is generated after your last answer."
            )

            if st.button("🚀 Start My Interview", type="primary", use_container_width=True):
                if not name.strip():
                    st.warning("Please enter your name.")
                else:
                    category = categories[category_label]
                    with st.spinner("Preparing your interviewer..."):
                        opening = start_interview(
                            name.strip(), category, difficulty, question_count
                        )

                    if not isinstance(opening, str) or opening.startswith("AI Service Error:"):
                        st.error(str(opening))
                    else:
                        st.session_state.candidate_name = name.strip()
                        st.session_state.category = category
                        st.session_state.difficulty = difficulty
                        st.session_state.total_questions = question_count
                        st.session_state.answered_questions = 0
                        st.session_state.messages = [
                            {"role": "assistant", "content": opening}
                        ]
                        st.session_state.report = None
                        st.session_state.report_saved = False
                        st.session_state.last_audio_hash = None
                        st.session_state.active = True
                        st.rerun()

    else:
        total = st.session_state.total_questions
        answered = st.session_state.answered_questions

        st.subheader("👨‍💻 Interview room")
        info1, info2 = st.columns(2)
        info1.info(f"Candidate: {st.session_state.candidate_name}")
        info2.info(f"Category: {st.session_state.category}")

        st.progress(min(answered / total, 1.0))
        st.caption(f"Answers submitted: {answered} / {total}")

        for item in st.session_state.messages:
            with st.chat_message(item["role"]):
                st.markdown(item["content"])

        if st.session_state.report is None and answered < total:
            answer = st.chat_input("Type your answer here...")

            audio = mic_recorder(
                start_prompt="🎙️ Record Answer",
                stop_prompt="⏹️ Stop Recording",
                key="interview_mic",
                format="wav",
            )

            user_answer = None

            if answer and answer.strip():
                user_answer = answer.strip()

            elif audio and audio.get("bytes"):
                audio_bytes = audio["bytes"]
                audio_hash = hashlib.sha256(audio_bytes).hexdigest()

                if audio_hash != st.session_state.get("last_audio_hash"):
                    st.session_state.last_audio_hash = audio_hash
                    with st.spinner("Converting your speech to text..."):
                        user_answer = transcribe_audio(audio_bytes)

            if user_answer:
                if not isinstance(user_answer, str):
                    user_answer = str(user_answer)

                if user_answer.startswith("Audio Error:"):
                    st.error(user_answer)
                elif not user_answer.strip():
                    st.warning("No speech was detected. Please try recording again.")
                else:
                    st.session_state.messages.append(
                        {"role": "user", "content": user_answer.strip()}
                    )
                    st.session_state.answered_questions += 1
                    current_answer = st.session_state.answered_questions

                    if current_answer >= total:
                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": (
                                    "Thank you for completing the interview. "
                                    "Your answers have been submitted. "
                                    "I will now prepare your performance report."
                                ),
                            }
                        )
                        with st.spinner("📊 Preparing your final performance report..."):
                            try:
                                save_report()
                            except Exception as exc:
                                st.error(f"Could not generate the report: {exc}")
                        st.rerun()

                    else:
                        system_prompt = f"""
You are InterviewMate, a professional mock interviewer.
Candidate: {st.session_state.candidate_name}
Category: {st.session_state.category}
Difficulty: {st.session_state.difficulty}
The candidate has submitted answer {current_answer} of {total}.

Read the complete conversation. Briefly acknowledge the answer if appropriate,
then ask exactly ONE next interview question. It may be a relevant follow-up
or a new question from the selected category. Do not give the answer.
Do not ask multiple questions. Do not mention API limits or configured limits.
"""
                        conversation = [
                            {"role": "system", "content": system_prompt}
                        ] + st.session_state.messages

                        with st.spinner("🤖 Interviewer is reviewing your answer..."):
                            response = continue_interview(conversation)

                        if not isinstance(response, str) or response.startswith("AI Service Error:"):
                            st.error(str(response))
                            st.session_state.messages.pop()
                            st.session_state.answered_questions -= 1
                        else:
                            st.session_state.messages.append(
                                {"role": "assistant", "content": response}
                            )
                        st.rerun()

        if st.session_state.report is None:
            st.divider()
            left, right = st.columns(2)
            with left:
                if st.button("📊 End & Evaluate Now", type="primary", use_container_width=True):
                    if st.session_state.answered_questions == 0:
                        st.warning("Please submit at least one answer first.")
                    else:
                        with st.spinner("Generating your report..."):
                            try:
                                save_report()
                            except Exception as exc:
                                st.error(f"Could not generate the report: {exc}")
                        st.rerun()
            with right:
                if st.button("🔄 Cancel Interview", use_container_width=True):
                    clear_interview()
                    st.session_state.last_audio_hash = None
                    st.rerun()

    if st.session_state.report:
        st.divider()
        st.subheader("🏆 Interview performance report")
        st.markdown(st.session_state.report)
        st.download_button(
            "📥 Download report",
            data=st.session_state.report,
            file_name="InterviewMate_Report.md",
            mime="text/markdown",
            use_container_width=True,
        )
        if st.button("🏁 Finish interview"):
            clear_interview()
            st.session_state.last_audio_hash = None
            st.rerun()


# ------------------------------------------------------------
# Resume analyzer
# ------------------------------------------------------------
elif selected_page == "📄 Resume Analyzer":
    st.title("📄 AI Resume Analyzer")
    st.write("Upload a text-based PDF or TXT resume for feedback.")
    upload = st.file_uploader("Choose resume file", type=["pdf", "txt"])

    if upload is not None:
        try:
            if upload.name.lower().endswith(".pdf"):
                from pypdf import PdfReader
                reader = PdfReader(upload)
                extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
            else:
                extracted = upload.getvalue().decode("utf-8", errors="replace")

            if not extracted.strip():
                st.warning("No readable text was found in this file.")
            else:
                st.success("Resume text extracted.")
                with st.expander("Preview extracted text"):
                    st.text(extracted[:6000])

                if st.button("✨ Analyse resume", type="primary"):
                    prompt = f"""
Review this resume for a student or entry-level technology role.
Give constructive feedback with these headings:
1. Overall impression
2. Skills identified
3. Strong points
4. Missing or unclear information
5. Wording and formatting suggestions
6. Practical improvements
Do not invent qualifications or experience.

RESUME:
{extracted[:10000]}
"""
                    with st.spinner("Analysing resume..."):
                        result = get_ai_response([{"role": "user", "content": prompt}])
                    if result.startswith("AI Service Error:"):
                        st.error(result)
                    else:
                        st.session_state.resume_analysis = result

        except Exception as exc:
            st.error(f"Unable to read this file: {exc}")

    if st.session_state.resume_analysis:
        st.subheader("📝 Resume feedback")
        st.markdown(st.session_state.resume_analysis)
        st.download_button(
            "📥 Download feedback",
            data=st.session_state.resume_analysis,
            file_name="Resume_Feedback.md",
            mime="text/markdown",
        )


# ------------------------------------------------------------
# Performance analytics
# ------------------------------------------------------------
elif selected_page == "📊 Performance Analytics":

    st.title("📊 Performance Analytics")
    st.caption("Track your interview preparation and progress.")

    records = get_history()

    if not records:
        st.info("Complete an interview to view your analytics.")

    else:
        df = pd.DataFrame(
            records,
            columns=[
                "ID", "Candidate", "Category",
                "Difficulty", "Date"
            ]
        )

        # KPI CARDS
        st.markdown("### 📌 Overview")

        c1, c2, c3 = st.columns(3)

        c1.metric("🎤 Total Interviews", len(df))
        c2.metric("📚 Categories Practised", df["Category"].nunique())
        c3.metric("⚡ Difficulty Levels", df["Difficulty"].nunique())

        st.divider()

        # CATEGORY ANALYSIS
        st.subheader("📈 Category-wise Interview Activity")

        category_count = df["Category"].value_counts()

        fig1, ax1 = plt.subplots(figsize=(9, 3.5))

        category_count.sort_values().plot(
            kind="barh",
            ax=ax1,
            width=0.5
        )

        ax1.set_xlabel("Number of Interviews")
        ax1.set_ylabel("Interview Category")
        ax1.set_title("Interviews by Category")
        ax1.grid(axis="x", alpha=0.2)
        ax1.set_axisbelow(True)

        fig1.tight_layout()
        st.pyplot(fig1, use_container_width=True)
        plt.close(fig1)

        st.divider()

        # DIFFICULTY DISTRIBUTION
        st.subheader("🍩 Difficulty Distribution")

        col1, col2 = st.columns(2)

        with col1:

            difficulty_count = df["Difficulty"].value_counts()

            fig2, ax2 = plt.subplots(figsize=(5, 4))

            ax2.pie(
                difficulty_count,
                labels=difficulty_count.index,
                autopct="%1.1f%%",
                startangle=90,
                wedgeprops={"width": 0.4}
            )

            ax2.set_title("Interview Difficulty")
            st.pyplot(fig2, use_container_width=True)
            plt.close(fig2)

        with col2:

            st.markdown("#### Difficulty Summary")

            for level, count in difficulty_count.items():

                st.write(f"**{level}**")

                st.progress(
                    count / len(df)
                )

                st.caption(f"{count} interview(s)")

        st.divider()

        # DATE-WISE ACTIVITY
        st.subheader("📅 Interview Activity")

        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

        activity = (
            df.dropna(subset=["Date"])
            .groupby(df["Date"].dt.date)
            .size()
        )

        if not activity.empty:

            st.line_chart(
                activity,
                x_label="Date",
                y_label="Interviews",
                use_container_width=True
            )

        else:

            st.info("Date information is not available.")

        st.divider()

        # RECENT HISTORY
        st.subheader("🕘 Recent Interview History")

        st.dataframe(
            df[[
                "Candidate",
                "Category",
                "Difficulty",
                "Date"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.success("Your interview activity analytics are ready!")

# ------------------------------------------------------------
# Learning recommendations
# ------------------------------------------------------------
elif selected_page == "📚 Learning Recommendations":
    st.title("📚 Learning Recommendations")
    latest = get_latest_report()

    if latest and latest[0]:
        report, category, saved_date = latest
        st.success(f"Recommendations based on your latest {category} interview ({saved_date}).")
        st.markdown(report)
    else:
        st.info("Complete an interview to receive recommendations based on your report.")

    st.subheader("A simple practice routine")
    st.markdown(
        """
        1. Revise the fundamentals of your chosen subject.
        2. Practise explaining concepts in your own words.
        3. Solve a few problems related to the topic.
        4. Review your interview feedback.
        5. Repeat the interview after revising.
        """
    )


# ------------------------------------------------------------
# Interview history
# ------------------------------------------------------------
elif selected_page == "🕘 Interview History":
    st.title("🕘 Interview History")
    records = get_history()

    if records:
        frame = pd.DataFrame(
            records,
            columns=["ID", "Candidate", "Category", "Difficulty", "Date"],
        )
        visible = frame.drop(columns=["ID"])
        st.dataframe(visible, use_container_width=True, hide_index=True)
        st.download_button(
            "📥 Download history as CSV",
            data=visible.to_csv(index=False).encode("utf-8"),
            file_name="InterviewMate_History.csv",
            mime="text/csv",
        )
    else:
        st.info("No saved interviews yet.")


# ------------------------------------------------------------
# Settings
# ------------------------------------------------------------
elif selected_page == "⚙️ Settings":
    st.title("⚙️ Settings")
    st.write("Choose defaults for your next interview.")

    difficulty_options = ["Beginner", "Intermediate", "Advanced"]
    count_options = [5, 8, 10]

    chosen_difficulty = st.selectbox(
        "Default difficulty",
        difficulty_options,
        index=difficulty_options.index(st.session_state.default_difficulty),
        key="settings_default_difficulty",
    )
    chosen_count = st.selectbox(
        "Default number of questions",
        count_options,
        index=count_options.index(st.session_state.default_question_count),
        key="settings_default_count",
    )

    if st.button("💾 Save settings", type="primary"):
        st.session_state.default_difficulty = chosen_difficulty
        st.session_state.default_question_count = chosen_count
        st.success("Settings saved for this app session.")

    st.caption("These preferences last for the current Streamlit session.")


# ------------------------------------------------------------
# About
# ------------------------------------------------------------
elif selected_page == "ℹ️ About":
    st.title("ℹ️ About InterviewMate")
    st.markdown(
        """
        ### 🎯 InterviewMate
        An AI-powered mock interview practice platform.

        **Features**
        - AI mock interviews
        - Automatic interview evaluation
        - Downloadable performance reports
        - PDF/TXT resume feedback
        - Interview activity analytics
        - Interview history and learning guidance

        **Technologies**
        - Python and Streamlit
        - Groq API
        - SQLite
        - Pandas and PyPDF
        """
    )
