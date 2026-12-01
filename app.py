
import streamlit as st
from datetime import date

st.set_page_config(
    page_title="Bloom Planner",
    page_icon="🌸",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #FFF8EF;
}
h1, h2, h3 {
    color: #77545E;
}
[data-testid="stSidebar"] {
    background-color: #F4DCE4;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🌸 Bloom Planner")

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Calendar",
        "School",
        "Work",
        "Sorority & Organizations",
        "Personal",
        "Wellness",
        "To-Do List",
        "Reminders",
        "Analytics",
        "Settings"
    ]
)

st.title("🌸 Bloom Planner")
st.write("Organize your life. Grow at your own pace.")
st.write(date.today().strftime("%A, %B %d, %Y"))

st.divider()
st.header(page)

col1, col2, col3 = st.columns(3)

col1.metric("Today's Schedule", 0)
col2.metric("Upcoming Deadlines", 0)
col3.metric("Completed Tasks", 0)

st.success("Welcome to your new personal planner!")

