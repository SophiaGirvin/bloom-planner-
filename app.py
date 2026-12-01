
import streamlit as st
import calendar
import uuid
import html
import json

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

# ==================================================
# 1. WEBSITE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Bloom Planner",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# 2. COLORS AND CATEGORIES
# ==================================================

CATEGORIES = {
    "School": "#F3D6E1",
    "Work": "#DCE8D5",
    "Sorority & Organizations": "#E5DCF4",
    "Personal": "#DCE8F3",
    "Wellness": "#F8E0D0"
}

ICONS = {
    "School": "📚",
    "Work": "💼",
    "Sorority & Organizations": "🎀",
    "Personal": "♡",
    "Wellness": "🌿"
}

PRIORITIES = ["Low", "Medium", "High", "Urgent"]

PRIORITY_COLORS = {
    "Low": "#819B79",
    "Medium": "#B79A55",
    "High": "#C58365",
    "Urgent": "#BF5268"
}

today = datetime.now(
    ZoneInfo("America/New_York")
).date()

# ==================================================
# 3. CUSTOM WEBSITE DESIGN
# ==================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=DM+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background-color: #FFF9F3;
}

html, body, [class*="stMarkdown"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', Georgia, serif !important;
    color: #77545E !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #F5DFE7,
        #F9ECEF
    );
    border-right: 1px solid #EBD8DF;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2 {
    color: #77545E !important;
}

[data-testid="stSidebar"] label {
    color: #654F58 !important;
    font-weight: 500;
}

[data-testid="stHeader"] {
    background-color: #FFF9F3;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.stButton > button {
    background-color: #F0D6E0;
    color: #654550;
    border: 1px solid #E5C5D2;
    border-radius: 12px;
    font-weight: 600;
    min-height: 40px;
}

.stButton > button:hover {
    background-color: #E7BDCD;
    color: #51343E;
    border-color: #D5A5B7;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #EEE3DE;
    padding: 20px;
    border-radius: 20px;
    box-shadow: 0 5px 18px rgba(91, 61, 72, 0.04);
}

[data-testid="stMetricValue"] {
    color: #77545E;
}

[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #EDDFE3;
    border-radius: 20px;
    padding: 24px;
}

.hero-card {
    background: linear-gradient(
        120deg,
        #F4DCE4,
        #FAECE6,
        #E5EDD9
    );
    border-radius: 26px;
    padding: 35px;
    margin-bottom: 25px;
    border: 1px solid #EDDFE3;
}

.hero-title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 38px;
    color: #77545E;
    font-weight: 600;
}

.hero-subtitle {
    color: #806B72;
    font-size: 16px;
    margin-top: 12px;
}

.task-card {
    background-color: white;
    padding: 18px;
    border-radius: 17px;
    margin-top: 8px;
    border: 1px solid #EFE4DF;
    box-shadow: 0 3px 12px rgba(90,60,70,0.03);
}

.task-title {
    font-size: 19px;
    font-weight: 600;
    color: #604C54;
}

.task-description {
    font-size: 13px;
    color: #85737A;
    margin-top: 7px;
    overflow-wrap: anywhere;
}

.category-pill {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 20px;
    font-size: 12px;
    color: #56464D;
    margin: 8px 4px 3px 0;
}

.quote-card {
    background-color: #F7E9EF;
    border-radius: 18px;
    padding: 22px;
    color: #896675;
    font-family: 'Playfair Display', Georgia, serif;
    font-style: italic;
    text-align: center;
    margin-top: 25px;
}

.calendar-heading {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 25px;
    color: #77545E;
    text-align: center;
    padding: 6px;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# 4. SESSION DATA
# ==================================================

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "planner_name" not in st.session_state:
    st.session_state.planner_name = "Lovely"

if "calendar_month" not in st.session_state:
    st.session_state.calendar_month = today.month

if "calendar_year" not in st.session_state:
    st.session_state.calendar_year = today.year

if "selected_date" not in st.session_state:
    st.session_state.selected_date = today

if "editing_id" not in st.session_state:
    st.session_state.editing_id = None

if "show_editor" not in st.session_state:
    st.session_state.show_editor = False

if "form_version" not in st.session_state:
    st.session_state.form_version = 0

# ==================================================
# 5. HELPER FUNCTIONS
# ==================================================

def get_tasks():
    return sorted(
        st.session_state.tasks,
        key=lambda task: (
            task["date"],
            task["start"]
        )
    )


def find_task(task_id):
    for task in st.session_state.tasks:
        if task["id"] == task_id:
            return task

    return None


def format_time(value):
    if not value:
        return ""

    return time.fromisoformat(value).strftime(
        "%I:%M %p"
    ).lstrip("0")


def open_editor(task_id=None):
    st.session_state.editing_id = task_id
    st.session_state.show_editor = True
    st.session_state.form_version += 1


def close_editor():
    st.session_state.show_editor = False
    st.session_state.editing_id = None


def complete_task(task_id):
    task = find_task(task_id)

    if task:
        task["completed"] = not task["completed"]


def delete_task(task_id):
    st.session_state.tasks = [
        task for task in st.session_state.tasks
        if task["id"] != task_id
    ]


def change_month(amount):
    month = st.session_state.calendar_month + amount
    year = st.session_state.calendar_year

    if month > 12:
        month = 1
        year += 1

    elif month < 1:
        month = 12
        year -= 1

    st.session_state.calendar_month = month
    st.session_state.calendar_year = year

# ==================================================
# 6. SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown(
        "<h1>✿ Bloom Planner</h1>",
        unsafe_allow_html=True
    )

    st.caption("Your little corner of organization.")

    st.divider()

    st.markdown("**MY PLANNER**")

    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "📅 Calendar",
            "📚 School",
            "💼 Work",
            "🎀 Sorority & Organizations",
            "♡ Personal",
            "🌿 Wellness",
            "✓ To-Do List",
            "🔔 Reminders",
            "📊 Analytics",
            "⚙ Settings"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.button(
        "＋ New task",
        use_container_width=True,
        on_click=open_editor
    )

    st.markdown("""
    <div class="quote-card">
        A little progress each day
        adds up to lovely things.
        <br><br>♡
    </div>
    """, unsafe_allow_html=True)

    st.caption("Bloom Planner · Version 2.0")

# ==================================================
# 7. TASK CREATION AND EDITING
# ==================================================

if st.session_state.show_editor:

    existing = find_task(st.session_state.editing_id)

    st.subheader(
        "Edit your plan" if existing
        else "🌷 Create a new plan"
    )

    categories = list(CATEGORIES.keys())

    with st.form(
        "task_form_" + str(st.session_state.form_version)
    ):

        title = st.text_input(
            "Task or event name",
            value=existing["title"] if existing else "",
            placeholder="What do you need to do?"
        )

        col1, col2 = st.columns(2)

        with col1:

            category = st.selectbox(
                "Category",
                categories,
                index=categories.index(
                    existing["category"]
                ) if existing else 0
            )

            task_date = st.date_input(
                "Date",
                value=date.fromisoformat(
                    existing["date"]
                ) if existing
                else st.session_state.selected_date
            )

            start = st.time_input(
                "Start time",
                value=time.fromisoformat(
                    existing["start"]
                ) if existing else time(9, 0)
            )

        with col2:

            priority = st.selectbox(
                "Priority",
                PRIORITIES,
                index=PRIORITIES.index(
                    existing["priority"]
                ) if existing else 1
            )

            end = st.time_input(
                "End time",
                value=time.fromisoformat(
                    existing["end"]
                ) if existing else time(10, 0)
            )

            minutes = st.number_input(
                "Minutes spent",
                min_value=0,
                step=15,
                value=existing.get("minutes", 0)
                if existing else 0
            )

        notes = st.text_area(
            "Notes",
            value=existing["notes"] if existing else "",
            placeholder="Add assignment details, locations or reminders..."
        )

        save_col, cancel_col = st.columns(2)

        with save_col:
            submitted = st.form_submit_button(
                "♡ Save my plan",
                use_container_width=True
            )

        with cancel_col:
            cancelled = st.form_submit_button(
                "Cancel",
                use_container_width=True
            )

        if cancelled:
            close_editor()
            st.rerun()

        if submitted:

            if not title.strip():
                st.error("Please enter a task name.")

            elif end < start:
                st.error(
                    "End time must be after start time."
                )

            else:

                new_task = {
                    "id": existing["id"] if existing
                    else str(uuid.uuid4()),
                    "title": title.strip(),
                    "category": category,
                    "date": task_date.isoformat(),
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "priority": priority,
                    "notes": notes.strip(),
                    "minutes": int(minutes),
                    "completed": existing["completed"]
                    if existing else False
                }

                if existing:
                    st.session_state.tasks = [
                        new_task
                        if task["id"] == existing["id"]
                        else task
                        for task in st.session_state.tasks
                    ]
                else:
                    st.session_state.tasks.append(
                        new_task
                    )

                close_editor()
                st.rerun()

# ==================================================
# 8. TASK CARD DESIGN
# ==================================================

def display_tasks(tasks, prefix="task"):

    if not tasks:
        st.info("Nothing planned here yet. ♡")
        return

    for task in tasks:

        task_id = task["id"]

        category = html.escape(task["category"])
        title = html.escape(task["title"])
        notes = html.escape(task["notes"]).replace(
            "\n", "<br>"
        )

        color = CATEGORIES.get(
            task["category"], "#F1EAE4"
        )

        priority_color = PRIORITY_COLORS.get(
            task["priority"], "#85737A"
        )

        task_day = date.fromisoformat(task["date"])

        date_text = task_day.strftime("%b %d, %Y")

        time_text = (
            format_time(task["start"])
            + " – "
            + format_time(task["end"])
        )

        if task["completed"]:
            title = f"<s>{title}</s>"

        overdue = (
            task_day < today
            and not task["completed"]
        )

        overdue_text = (
            " · Overdue" if overdue else ""
        )

        with st.container(border=True):

            st.markdown(f"""
            <div class="task-title">
                {title}
            </div>

            <span class="category-pill"
                  style="background:{color}">
                {category}
            </span>

            <span class="category-pill"
                  style="background:#FFF4EF;
                         color:{priority_color}">
                {task["priority"]} priority
                {overdue_text}
            </span>

            <div class="task-description">
                📅 {date_text} · {time_text}
            </div>

            <div class="task-description">
                {notes}
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.button(
                    "Undo" if task["completed"]
                    else "✓ Complete",
                    key=prefix + "_done_" + task_id,
                    on_click=complete_task,
                    args=(task_id,),
                    use_container_width=True
                )

            with col2:
                st.button(
                    "Edit",
                    key=prefix + "_edit_" + task_id,
                    on_click=open_editor,
                    args=(task_id,),
                    use_container_width=True
                )

            with col3:
                st.button(
                    "Delete",
                    key=prefix + "_delete_" + task_id,
                    on_click=delete_task,
                    args=(task_id,),
                    use_container_width=True
                )

# ==================================================
# 9. SEARCH AND FILTERING
# ==================================================

def filter_tasks(tasks, prefix):

    col1, col2 = st.columns([2, 1])

    with col1:

        search = st.text_input(
            "Search",
            placeholder="Search your plans...",
            key=prefix + "_search"
        )

    with col2:

        priority = st.selectbox(
            "Priority",
            ["All"] + PRIORITIES,
            key=prefix + "_priority"
        )

    result = tasks

    if search:

        result = [
            task for task in result
            if search.lower() in task["title"].lower()
            or search.lower() in task["notes"].lower()
        ]

    if priority != "All":

        result = [
            task for task in result
            if task["priority"] == priority
        ]

    return result

# ==================================================
# 10. MAIN DASHBOARD
# ==================================================

tasks = get_tasks()

today_tasks = [
    task for task in tasks
    if task["date"] == today.isoformat()
]

upcoming_tasks = [
    task for task in tasks
    if today < date.fromisoformat(task["date"])
    <= today + timedelta(days=7)
    and not task["completed"]
]

completed_today = [
    task for task in today_tasks
    if task["completed"]
]

overdue_tasks = [
    task for task in tasks
    if date.fromisoformat(task["date"]) < today
    and not task["completed"]
]

if page == "🏠 Home":

    safe_name = html.escape(
        st.session_state.planner_name
    )

    st.markdown(f"""
    <div class="hero-card">

        <div class="hero-title">
            Hello, {safe_name}! ✿
        </div>

        <div class="hero-subtitle">
            {today.strftime("%A, %B %d, %Y")}
        </div>

        <div class="hero-subtitle">
            Organize your life.
            Grow at your own pace.
        </div>

    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Today's plans",
        len(today_tasks)
    )

    col2.metric(
        "Upcoming deadlines",
        len(upcoming_tasks)
    )

    col3.metric(
        "Completed today",
        len(completed_today)
    )

    col4.metric(
        "Overdue",
        len(overdue_tasks)
    )

    st.write("")

    left, right = st.columns([2, 1])

    with left:

        st.header("Today's agenda")

        visible_tasks = filter_tasks(
            today_tasks, "home"
        )

        display_tasks(
            visible_tasks, "home"
        )

    with right:

        st.header("Daily progress")

        progress = (
            len(completed_today) / len(today_tasks)
            if today_tasks else 0
        )

        st.progress(progress)

        st.caption(
            f"{len(completed_today)} of "
            f"{len(today_tasks)} plans completed"
        )

        st.divider()

        st.header("Coming up")

        for task in upcoming_tasks[:5]:

            days = (
                date.fromisoformat(task["date"]) - today
            ).days

            st.write("**" + task["title"] + "**")
            st.caption(
                f"{task['category']} · In {days} day(s)"
            )

        if not upcoming_tasks:
            st.caption("Your next few days look clear.")

        st.divider()

        st.header("Your week")

        monday = today - timedelta(
            days=today.weekday()
        )

        weekly_counts = {}

        for offset in range(7):

            day = monday + timedelta(days=offset)

            weekly_counts[day.strftime("%a")] = sum(
                1 for task in tasks
                if task["date"] == day.isoformat()
            )

        st.bar_chart(
            {"Plans": list(weekly_counts.values())},
            color="#C995A9"
        )

        st.caption("Monday → Sunday")

# ==================================================
# 11. INTERACTIVE CALENDAR
# ==================================================

elif page == "📅 Calendar":

    st.title("Your calendar")

    view = st.radio(
        "Calendar view",
        ["Month", "Week", "Day"],
        horizontal=True
    )

    if view == "Month":

        year = st.session_state.calendar_year
        month = st.session_state.calendar_month

        previous, heading, following = st.columns(
            [1, 5, 1]
        )

        with previous:
            st.button(
                "←",
                key="previous_month",
                on_click=change_month,
                args=(-1,)
            )

        with heading:
            st.markdown(
                f'<div class="calendar-heading">'
                f'{calendar.month_name[month]} {year}'
                f'</div>',
                unsafe_allow_html=True
            )

        with following:
            st.button(
                "→",
                key="next_month",
                on_click=change_month,
                args=(1,)
            )

        weekdays = [
            "Mon", "Tue", "Wed", "Thu",
            "Fri", "Sat", "Sun"
        ]

        cols = st.columns(7)

        for col, day_name in zip(cols, weekdays):
            col.markdown("**" + day_name + "**")

        month_grid = calendar.monthcalendar(
            year, month
        )

        for week in month_grid:

            cols = st.columns(7)

            for col, day in zip(cols, week):

                with col:

                    if day == 0:
                        st.write("")

                    else:

                        current = date(year, month, day)

                        count = sum(
                            1 for task in tasks
                            if task["date"]
                            == current.isoformat()
                        )

                        label = str(day)

                        if current == today:
                            label += " ♡"

                        if count:
                            label += f" · {count}"

                        if st.button(
                            label,
                            key=f"cal_{year}_{month}_{day}",
                            use_container_width=True
                        ):
                            st.session_state.selected_date = (
                                current
                            )
                            st.rerun()

        st.caption(
            "A number beside a date shows its task count."
        )

        selected = st.session_state.selected_date

        st.subheader(
            selected.strftime("%A, %B %d, %Y")
        )

        selected_tasks = [
            task for task in tasks
            if task["date"] == selected.isoformat()
        ]

        st.button(
            "+ Add plan for this date",
            on_click=open_editor,
            key="calendar_add"
        )

        display_tasks(
            selected_tasks, "monthly"
        )

    elif view == "Week":

        selected = st.date_input(
            "Choose a date",
            value=st.session_state.selected_date
        )

        monday = selected - timedelta(
            days=selected.weekday()
        )

        for offset in range(7):

            current = monday + timedelta(days=offset)

            st.subheader(
                current.strftime("%A, %B %d")
            )

            day_tasks = [
                task for task in tasks
                if task["date"] == current.isoformat()
            ]

            display_tasks(
                day_tasks, "week_" + str(offset)
            )

    else:

        selected = st.date_input(
            "Choose a day",
            value=st.session_state.selected_date
        )

        st.session_state.selected_date = selected

        day_tasks = [
            task for task in tasks
            if task["date"] == selected.isoformat()
        ]

        display_tasks(day_tasks, "daily")

# ==================================================
# 12. INDIVIDUAL CATEGORY PAGES
# ==================================================

elif page.split(" ", 1)[1] in CATEGORIES:

    category = page.split(" ", 1)[1]

    st.title(
        ICONS[category] + " " + category
    )

    st.caption(
        "Keep this part of your life beautifully organized."
    )

    category_tasks = [
        task for task in tasks
        if task["category"] == category
    ]

    finished = [
        task for task in category_tasks
        if task["completed"]
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total plans",
        len(category_tasks)
    )

    col2.metric(
        "Remaining",
        len(category_tasks) - len(finished)
    )

    col3.metric(
        "Completed",
        len(finished)
    )

    filtered = filter_tasks(
        category_tasks, "category"
    )

    display_tasks(
        filtered, "category"
    )

# ==================================================
# 13. TO-DO LIST
# ==================================================

elif page == "✓ To-Do List":

    st.title("Your to-do list")

    st.caption("One small step at a time.")

    status = st.radio(
        "Show tasks",
        ["Incomplete", "Completed", "All"],
        horizontal=True
    )

    if status == "Incomplete":

        visible = [
            task for task in tasks
            if not task["completed"]
        ]

    elif status == "Completed":

        visible = [
            task for task in tasks
            if task["completed"]
        ]

    else:
        visible = tasks

    display_tasks(
        filter_tasks(visible, "todo"),
        "todo"
    )

# ==================================================
# 14. REMINDERS
# ==================================================

elif page == "🔔 Reminders":

    st.title("Reminders & deadlines")

    st.caption("Stay ahead of your upcoming commitments.")

    st.header("Overdue")

    if overdue_tasks:
        st.warning(
            f"You have {len(overdue_tasks)} overdue plan(s)."
        )

    display_tasks(
        overdue_tasks, "overdue"
    )

    st.header("Due today")

    due_today = [
        task for task in today_tasks
        if not task["completed"]
    ]

    display_tasks(
        due_today, "due_today"
    )

    st.header("Next seven days")

    display_tasks(
        upcoming_tasks, "upcoming"
    )

# ==================================================
# 15. PRODUCTIVITY ANALYTICS
# ==================================================

elif page == "📊 Analytics":

    st.title("Your life in numbers")

    st.caption(
        "Understand where your time and energy go."
    )

    completed = [
        task for task in tasks
        if task["completed"]
    ]

    total_minutes = sum(
        task.get("minutes", 0)
        for task in tasks
    )

    rate = (
        len(completed) / len(tasks)
        if tasks else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total plans", len(tasks)
    )

    col2.metric(
        "Completion rate", f"{rate:.0%}"
    )

    col3.metric(
        "Hours tracked",
        round(total_minutes / 60, 1)
    )

    st.header("Plans by category")

    for category, color in CATEGORIES.items():

        count = sum(
            1 for task in tasks
            if task["category"] == category
        )

        percentage = (
            count / len(tasks) if tasks else 0
        )

        safe_category = html.escape(category)

        st.markdown(f"""
        <div style="margin:14px 0">
            <b>{safe_category}</b> · {count} plans
            <div style="
                background:#EEE6E5;
                height:16px;
                border-radius:20px;
                margin-top:8px;
                overflow:hidden;">
                <div style="
                    background:{color};
                    width:{percentage * 100}%;
                    height:16px;
                    border-radius:20px;">
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.header("Time spent by category")

    time_data = []

    for category in CATEGORIES:

        minutes = sum(
            task.get("minutes", 0)
            for task in tasks
            if task["category"] == category
        )

        time_data.append({
            "Category": category,
            "Hours": round(minutes / 60, 2)
        })

    st.bar_chart(
        time_data,
        x="Category",
        y="Hours",
        color="#B5C7A8"
    )

# ==================================================
# 16. SETTINGS AND DATA BACKUP
# ==================================================

elif page == "⚙ Settings":

    st.title("Make it yours")

    st.subheader("Personalization")

    name = st.text_input(
        "What should Bloom call you?",
        value=st.session_state.planner_name
    )

    if st.button("Save preferences"):

        st.session_state.planner_name = (
            name.strip() or "Lovely"
        )

        st.success("Your preferences have been updated.")

    st.divider()

    st.subheader("Your category colors")

    for category, color in CATEGORIES.items():

        st.markdown(f"""
        <div style="
            padding:14px;
            margin:8px 0;
            background:{color};
            border-radius:12px;
            color:#56464D;">
            {html.escape(category)}
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.subheader("Download your planner")

    backup = {
        "name": st.session_state.planner_name,
        "tasks": st.session_state.tasks
    }

    st.download_button(
        "Download planner backup",
        data=json.dumps(
            backup,
            indent=2,
            ensure_ascii=False
        ),
        file_name="bloom_planner_backup.json",
        mime="application/json"
    )

    st.info(
        "This version stores tasks in your current session. "
        "Download a backup before closing the website."
    )

# ==================================================
# 17. FOOTER
# ==================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#A58B95;
    font-size:13px;
    padding:15px;">
    ✿ Bloom Planner · Made for a beautifully organized life ♡
</div>
""", unsafe_allow_html=True)
