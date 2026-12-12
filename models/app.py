
import streamlit as st
import pandas as pd
import pickle
import os
import hashlib
import secrets
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from google import genai
load_dotenv(
    dotenv_path=os.path.join(
        os.path.dirname(__file__), "..", ".env"
    )
)


# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Virtual Teaching Assistant",
    page_icon="🎓",
    layout="wide"
)

os.makedirs("dataset", exist_ok=True)

USER_FILE = "dataset/users.csv"
HISTORY_FILE = "dataset/student_history.csv"
MODEL_FILE = "models/model.pkl"

# Local demo admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin@123"

# ---------------- PASSWORD SECURITY ----------------

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()

    return salt, hashed


def register_user(username, password):

    if os.path.exists(USER_FILE):
        users = pd.read_csv(USER_FILE)
    else:
        users = pd.DataFrame(
            columns=["Username", "Salt", "Password"]
        )

    if username.lower() in users["Username"].astype(str).str.lower().values:
        return False, "Username already exists."

    salt, password_hash = hash_password(password)

    new_user = pd.DataFrame([{
        "Username": username,
        "Salt": salt,
        "Password": password_hash
    }])

    users = pd.concat(
        [users, new_user],
        ignore_index=True
    )

    users.to_csv(USER_FILE, index=False)

    return True, "Registration successful!"


def login_user(username, password):

    if not os.path.exists(USER_FILE):
        return False

    users = pd.read_csv(USER_FILE)

    matched = users[
        users["Username"].astype(str).str.lower()
        == username.lower()
    ]

    if matched.empty:
        return False

    user = matched.iloc[0]

    _, entered_hash = hash_password(
        password,
        user["Salt"]
    )

    return secrets.compare_digest(
        entered_hash,
        user["Password"]
    )


# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = ""

if "username" not in st.session_state:
    st.session_state.username = ""


# ---------------- LOGIN PAGE ----------------

if not st.session_state.logged_in:

    st.title("🎓 AI Virtual Teaching Assistant")

    st.subheader("Welcome to Smart Learning Portal")

    login_tab, register_tab = st.tabs(
        ["🔐 Login", "📝 Student Registration"]
    )

    # LOGIN TAB
    with login_tab:

        role = st.selectbox(
            "Select Login Type",
            ["Student", "Admin"]
        )

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            submit = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if submit:

            if role == "Admin":

                if (
                    secrets.compare_digest(
                        username,
                        ADMIN_USERNAME
                    )
                    and secrets.compare_digest(
                        password,
                        ADMIN_PASSWORD
                    )
                ):

                    st.session_state.logged_in = True
                    st.session_state.role = "Admin"
                    st.session_state.username = username

                    st.rerun()

                else:
                    st.error("Invalid Admin credentials.")

            else:

                if login_user(username, password):

                    st.session_state.logged_in = True
                    st.session_state.role = "Student"
                    st.session_state.username = username

                    st.rerun()

                else:
                    st.error("Invalid Student credentials.")

    # REGISTRATION TAB
    with register_tab:

        st.subheader("Create Student Account")

        with st.form("register_form"):

            new_username = st.text_input(
                "Choose Username"
            )

            new_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register = st.form_submit_button(
                "Register",
                use_container_width=True
            )

        if register:

            if not new_username.strip():
                st.warning("Enter username.")

            elif len(new_password) < 8:
                st.warning(
                    "Password must have at least 8 characters."
                )

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            else:

                success, message = register_user(
                    new_username.strip(),
                    new_password
                )

                if success:
                    st.success(message)
                    st.info("Now login with your account.")

                else:
                    st.error(message)

    st.stop()


# ---------------- SIDEBAR ----------------

st.sidebar.title("🎓 Teaching Assistant")

st.sidebar.success(
    f"{st.session_state.role}: {st.session_state.username}"
)

if st.sidebar.button("Logout"):

    st.session_state.logged_in = False
    st.session_state.role = ""
    st.session_state.username = ""

    st.rerun()


# ---------------- ADMIN DASHBOARD ----------------

if st.session_state.role == "Admin":

    st.title("📊 Admin Dashboard")

    if os.path.exists(USER_FILE):
        users = pd.read_csv(USER_FILE)
    else:
        users = pd.DataFrame()

    if os.path.exists(HISTORY_FILE):
        history = pd.read_csv(HISTORY_FILE)
    else:
        history = pd.DataFrame()

    # Statistics
    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Registered Students",
        len(users)
    )

    c2.metric(
        "Total Predictions",
        len(history)
    )

    if not history.empty and "Username" in history.columns:
        active = history["Username"].nunique()
    else:
        active = 0

    c3.metric(
        "Students Analyzed",
        active
    )

    st.divider()

    st.subheader("📚 All Student Records")

    if not history.empty:

        st.dataframe(
            history,
            use_container_width=True
        )

        st.subheader("📈 Performance Distribution")

        if "Prediction" in history.columns:

            st.bar_chart(
                history["Prediction"].value_counts(),
                height=300
            )

        st.download_button(
            "📥 Download All Student Reports",
            data=history.to_csv(index=False),
            file_name="all_student_records.csv",
            mime="text/csv"
        )

    else:
        st.info("No student records available.")


# ---------------- STUDENT DASHBOARD ----------------

elif st.session_state.role == "Student":

    st.title("🎓 AI Virtual Teaching Assistant")

    st.subheader(
        f"Welcome, {st.session_state.username}!"
    )

    st.write(
        "Predict your academic performance and get study guidance."
    )

    # Load model
    with open(MODEL_FILE, "rb") as file:
        model = pickle.load(file)

    st.divider()

    st.subheader("📝 Enter Academic Details")

    studytime = st.slider(
        "Weekly Study Time",
        1, 4, 2
    )

    absences = st.number_input(
        "Number of Absences",
        0, 100, 2
    )

    G1 = st.slider(
        "First Period Grade (G1)",
        0, 20, 10
    )

    G2 = st.slider(
        "Second Period Grade (G2)",
        0, 20, 12
    )

    if st.button(
        "🔍 Predict Performance",
        use_container_width=True
    ):

        input_data = pd.DataFrame([{
            "studytime": studytime,
            "absences": absences,
            "G1": G1,
            "G2": G2
        }])

        prediction = model.predict(input_data)[0]

        st.session_state.last_prediction = prediction

        st.success("Prediction completed!")

        st.subheader("Your Predicted Performance")

        st.header(prediction)

        # Recommendations
        st.subheader("📚 Personalized Recommendations")

        if prediction == "Weak":

            st.warning("More academic support is recommended.")
            st.write("Increase daily study time.")
            st.write("Practice basic concepts.")
            st.write("Attend classes regularly.")

        elif prediction == "Average":

            st.info("Keep improving your performance.")
            st.write("Follow a regular study timetable.")
            st.write("Practice more questions.")

        elif prediction == "Good":

            st.success("Good academic progress!")
            st.write("Continue your study routine.")
            st.write("Focus on difficult topics.")

        else:

            st.success("Excellent performance!")
            st.write("Keep up the good work.")
            st.write("Explore advanced learning topics.")

        # Save student history
        new_record = pd.DataFrame([{
            "Name": st.session_state.username,
            "Username": st.session_state.username,
            "Study_Time": studytime,
            "Absences": absences,
            "G1": G1,
            "G2": G2,
            "Prediction": prediction
        }])

        if os.path.exists(HISTORY_FILE):

            old_data = pd.read_csv(HISTORY_FILE)

            updated_data = pd.concat(
                [old_data, new_record],
                ignore_index=True
            )

        else:

            updated_data = new_record

        updated_data.to_csv(
            HISTORY_FILE,
            index=False
        )

        st.success("Your record has been saved!")

    # Academic Dashboard
    st.divider()

    st.title("📊 My Academic Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Study Time", f"{studytime}/4")
    col2.metric("Absences", absences)

    col3.metric(
        "Average Grade",
        round((G1 + G2) / 2, 2)
    )

    # Grade graph
    st.subheader("📈 Grade Analysis")

    fig, ax = plt.subplots()

    ax.bar(
        ["G1", "G2"],
        [G1, G2]
    )

    ax.set_ylim(0, 20)
    ax.set_ylabel("Marks")

    st.pyplot(fig)
    plt.close(fig)

    # Study tips
    st.subheader("📚 Study Improvement Tips")

    if studytime <= 2:
        st.info("Try to increase your weekly study time.")

    if absences > 5:
        st.warning("Attend classes regularly.")

    if G2 < G1:
        st.info("Revise topics where grades have decreased.")
    else:
        st.success("Keep maintaining your academic progress.")

# ---------------- AI STUDY PLANNER ----------------

 
    st.divider()

    st.title("📚 AI Personalized Study Planner")

    st.write("Your study plan is generated using your academic details.")

    # Calculate daily study hours
    if studytime == 1:
        daily_hours = 1
    elif studytime == 2:
        daily_hours = 2
    elif studytime == 3:
        daily_hours = 3
    else:
        daily_hours = 4

    # Performance-based recommendations
    if G2 < 10:
        focus_subject = "Basic Concepts"
        priority = "High"
    elif G2 < 13:
        focus_subject = "Practice and Revision"
        priority = "Medium"
    else:
        focus_subject = "Advanced Learning"
        priority = "Regular"

    st.subheader("🎯 Your Learning Goals")

    col1, col2, col3 = st.columns(3)

    col1.metric("Daily Study Target", f"{daily_hours} Hours")
    col2.metric("Learning Priority", priority)
    col3.metric("Focus Area", focus_subject)

    st.subheader("🗓️ Daily Study Timetable")

    planner = pd.DataFrame({
        "Time": [
            "6:00 AM - 7:00 AM",
            "4:00 PM - 5:00 PM",
            "5:00 PM - 6:00 PM",
            "7:00 PM - 8:00 PM"
        ],
        "Activity": [
            "Previous Topic Revision",
            "Learn New Concepts",
            "Practice Questions",
            "Self Assessment"
        ],
        "Duration": ["1 Hour", "1 Hour", "1 Hour", "1 Hour"]
    })

    planner = planner.head(daily_hours)

    st.dataframe(planner, use_container_width=True, hide_index=True)

    st.subheader("📖 Personalized Study Suggestions")

    if G2 < 10:
        st.warning("Your current grade needs improvement.")
        st.write("1. Revise fundamental concepts.")
        st.write("2. Solve easy practice questions.")
        st.write("3. Ask teachers for additional guidance.")

    elif G2 < 13:
        st.info("You are making progress. Keep practising.")
        st.write("1. Revise important chapters.")
        st.write("2. Solve previous exam questions.")
        st.write("3. Take weekly practice tests.")

    else:
        st.success("Good academic progress!")
        st.write("1. Explore advanced topics.")
        st.write("2. Solve challenging questions.")
        st.write("3. Help peers with difficult concepts.")

    if absences > 5:
        st.warning("Improve class attendance and complete missed lessons.")

    st.download_button(
        "📥 Download My Study Plan",
        data=planner.to_csv(index=False),
        file_name="my_study_plan.csv",
        mime="text/csv"
    )

    # ---------------- AI DOUBT SOLVER ----------------

    # ---------------- AI DOUBT SOLVER ----------------

    st.divider()
    st.title("🤖 AI Doubt Solver")
    st.write("Ask any question related to your studies.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_question = st.text_input(
        "Type your study question here:",
        key="doubt_question"
    )

    if st.button("Ask AI"):
        if user_question.strip():
            try:
                client = genai.Client(
                    api_key=os.getenv("GEMINI_API_KEY")
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=(
                        "You are a helpful AI teaching assistant. "
                        "Explain answers in simple language for students. "
                        + user_question
                    )
                )

                answer = response.text

                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_question
                })

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

                st.rerun()

            except Exception as e:
                st.error(f"Chatbot Error: {e}")
        else:
            st.warning("Please type a question first.")

    for message in st.session_state.chat_history:
        if message["role"] == "assistant":
            st.write("🤖 **AI Answer:**")
            st.write(message["content"])



    # Personal History
    st.divider()

    st.title("📖 My Progress History")

    if os.path.exists(HISTORY_FILE):

        all_history = pd.read_csv(HISTORY_FILE)

        if "Username" in all_history.columns:

            my_history = all_history[
                all_history["Username"]
                == st.session_state.username
            ]

        else:
            my_history = pd.DataFrame()

        if not my_history.empty:

            st.dataframe(
                my_history,
                use_container_width=True
            )

            st.metric(
                "My Total Predictions",
                len(my_history)
            )

            st.download_button(
                "📥 Download My Report",
                data=my_history.to_csv(index=False),
                file_name="my_progress_report.csv",
                mime="text/csv"
            )

        else:
            st.info("No prediction history available yet.")

    else:
        st.info("No student history available.")

