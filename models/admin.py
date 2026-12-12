
import streamlit as st
import pandas as pd
import os
import secrets

st.set_page_config(
    page_title="Admin Portal",
    page_icon="🎓",
    layout="wide"
)

USER_FILE = "dataset/users.csv"
HISTORY_FILE = "dataset/student_history.csv"

# Admin credentials (local demo only)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin@123"

st.title("🎓 AI Virtual Teaching Assistant")

# Login state
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

# Admin Login
if not st.session_state.admin_logged_in:

    st.subheader("🔐 Admin Login")

    with st.form("admin_login"):

        username = st.text_input("Admin Username")
        password = st.text_input(
            "Admin Password",
            type="password"
        )

        submit = st.form_submit_button("Login")

    if submit:

        if (
            secrets.compare_digest(username, ADMIN_USERNAME)
            and secrets.compare_digest(password, ADMIN_PASSWORD)
        ):
            st.session_state.admin_logged_in = True
            st.rerun()

        else:
            st.error("Invalid Admin Username or Password.")

    st.stop()

# Admin Dashboard
st.success("Admin Login Successful!")

if st.sidebar.button("Logout"):
    st.session_state.admin_logged_in = False
    st.rerun()

st.title("📊 Admin Dashboard")

# Load student data
if os.path.exists(USER_FILE):
    users = pd.read_csv(USER_FILE)
else:
    users = pd.DataFrame()

# Load student history
if os.path.exists(HISTORY_FILE):
    history = pd.read_csv(HISTORY_FILE)
else:
    history = pd.DataFrame()

# Fix old and new records
if not history.empty:

    if "Name" not in history.columns:
        history["Name"] = ""

    if "Username" not in history.columns:
        history["Username"] = ""

    history["Name"] = history["Name"].fillna("")
    history["Username"] = history["Username"].fillna("")

    history["Name"] = history["Name"].replace("", pd.NA)
    history["Username"] = history["Username"].replace("", pd.NA)

    history["Name"] = history["Name"].fillna(
        history["Username"]
    )

    history["Username"] = history["Username"].fillna(
        history["Name"]
    )

# Statistics
st.divider()

c1, c2, c3 = st.columns(3)

c1.metric("Registered Students", len(users))
c2.metric("Total Predictions", len(history))

if not history.empty:
    active = history["Username"].nunique()
else:
    active = 0

c3.metric("Students Analyzed", active)

st.divider()

# Student Records
st.subheader("📚 All Student Records")

if not history.empty:

    st.dataframe(
        history,
        use_container_width=True
    )

    # Performance distribution
    st.subheader("📈 Performance Distribution")

    if "Prediction" in history.columns:

        chart_data = history["Prediction"].value_counts()

        st.bar_chart(
            chart_data,
            height=300
        )

    # Download report
    st.download_button(
        "📥 Download Student Report",
        data=history.to_csv(index=False),
        file_name="student_records.csv",
        mime="text/csv"
    )

else:

    st.info("No student records available.")

st.divider()

st.caption("AI Virtual Teaching Assistant | Admin Panel")
