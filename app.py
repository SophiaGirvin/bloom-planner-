
import streamlit as st
import calendar
import uuid
import html
import json
import pandas as pd

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

# ================================================
# 1. WEBSITE CONFIGURATION
# ================================================

st.set_page_config(
    page_title="Bloom Planner",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

today = datetime.now(
    ZoneInfo("America/New_York")
).date()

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

# ================================================
# 2. WEBSITE DESIGN
# ================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=DM+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background-color: #FFF9F3;
    color: #56464D;
}

html, body, [class*="stMarkdown"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', Georgia, serif !important;
    color: #77545E !important;
}

h1 {
    font-size: 38px !important;
}

h2 {
    font-size: 28px !important;
}

h3 {
    font-size: 22px !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F4DCE4, #FAEEF2);
    border-right: 1px solid #EBD8DF;
    min-width: 250px;
}

[data-testid="stSidebar"] label {
    color: #654F58 !important;
}

[data-testid="stHeader"] {
    background-color: #FFF9F3;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] button {
    background-color: #F0D6E0;
    color: #654550;
    border: 1px solid #E5C5D2;
    border-radius: 12px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button:hover {
    background-color: #E7BDCD;
    color: #51343E;
    border-color: #D5A5B7;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #EEE3DE;
    padding: 16px;
    border-radius: 20px;
    box-shadow: 0 5px 18px rgba(91,61,72,0.04);
}

[data-testid="stMetricValue"] {
    color: #77545E;
    font-size: 36px;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    font-size: 13px !important;
    white-space: normal !important;
    overflow-wrap: break-word;
}

[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #EDDFE3;
    border-radius: 20px;
    padding: 24px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 18px;
}

.hero-card {
    background: linear-gradient(
        120deg,
        #F4DCE4,
        #FAECE6,
        #E5EDD9
    );
    border-radius: 24px;
    padding: 32px;
    margin-bottom: 20px;
    border: 1px solid #EDDFE3;
}

.hero-title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 36px;
    color: #77545E;
    font-weight: 600;
}

.hero-subtitle {
    color: #806B72;
    font-size: 15px;
    margin-top: 10px;
}

.eyebrow {
    color: #947782;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.task-title {
    font-size: 18px;
    font-weight: 600;
    color: #604C54;
    overflow-wrap: anywhere;
}

.task-description {
    font-size: 13px;
    color: #85737A;
    margin-top: 8px;
    overflow-wrap: anywhere;
}

.category-pill {
    display: inline-block;
    padding: 5px 12px;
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
    margin-top: 20px;
}

.calendar-heading {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 25px;
    color: #77545E;
    text-align: center;
}

.event-tag {
    border-radius: 6px;
    padding: 4px 6px;
    margin: 3px 0;
    font-size: 11px;
    color: #56464D;
    overflow-wrap: anywhere;
}

.footer {
    text-align: center;
    color: #A58B95;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)

# ================================================
# 3. SESSION DATA
# ================================================

defaults = {
    "tasks": [],
    "planner_name": "Lovely",
    "calendar_month": today.month,
    "calendar_year": today.year,
    "selected_date": today,
    "editing_id": None,
    "show_editor": False,
    "form_version": 0,
    "courses": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ================================================
# 4. HELPER FUNCTIONS
# ================================================

def render_html(content):
    st.markdown(
        content.strip(),
        unsafe_allow_html=True
    )


def get_tasks():
    return sorted(
        st.session_state.tasks,
        key=lambda task: (
            task["date"],
            task["start"]
        )
    )


def find_task(task_id):
    return next(
        (
            task for task in st.session_state.tasks
            if task["id"] == task_id
        ),
        None
    )


def format_time(value):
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


def find_conflicts(new_task):
    conflicts = []

    for task in st.session_state.tasks:

        if task["id"] == new_task["id"]:
            continue

        if task["completed"]:
            continue

        if task["date"] != new_task["date"]:
            continue

        if (
            new_task["start"] < task["end"]
            and new_task["end"] > task["start"]
        ):
            conflicts.append(task["title"])

    return conflicts


def category_badge(category):

    color = CATEGORIES.get(category, "#F1EAE4")

    return (
        f'<span class="category-pill" '
        f'style="background:{color}">'
        f'{html.escape(category)}</span>'
    )


def validate_backup(data):

    if not isinstance(data, dict):
        raise ValueError("Invalid backup format.")

    tasks = data.get("tasks")

    if not isinstance(tasks, list):
        raise ValueError("No valid task list found.")

    clean_tasks = []
    used_ids = set()

    for task in tasks:

        if not isinstance(task, dict):
            raise ValueError("Invalid task.")

        title = task.get("title")
        category = task.get("category")
        priority = task.get("priority")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("A task is missing its title.")

        if category not in CATEGORIES:
            raise ValueError("Unknown task category.")

        if priority not in PRIORITIES:
            raise ValueError("Invalid task priority.")

        task_date = date.fromisoformat(task["date"])
        start = time.fromisoformat(task["start"])
        end = time.fromisoformat(task["end"])

        if end <= start:
            raise ValueError("Invalid task time range.")

        task_id = str(task.get("id") or uuid.uuid4())

        if task_id in used_ids:
            task_id = str(uuid.uuid4())

        used_ids.add(task_id)

        clean_tasks.append({
            "id": task_id,
            "title": title.strip(),
            "category": category,
            "date": task_date.isoformat(),
            "start": start.isoformat(),
            "end": end.isoformat(),
            "priority": priority,
            "notes": str(task.get("notes", "")),
            "course": str(task.get("course", "")),
            "type": str(task.get("type", "Task")),
            "minutes": max(0, int(task.get("minutes", 0))),
            "completed": task.get("completed") is True
        })

    name = data.get("name", "Lovely")

    if not isinstance(name, str):
        name = "Lovely"

    courses = data.get("courses", [])

    if not isinstance(courses, list):
        courses = []

    courses = [
        course for course in courses
        if isinstance(course, str) and course.strip()
    ]

    return clean_tasks, name, courses

# ================================================
# 5. SIDEBAR
# ================================================

with st.sidebar:

    render_html(
        '<h1 style="font-size:28px!important">'
        '✿ Bloom Planner</h1>'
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

    render_html(
        '<div class="quote-card">'
        'A little progress each day adds up '
        'to lovely things.<br><br>♡'
        '</div>'
    )

    st.caption("Bloom Planner · Version 2.1")

# ================================================
# 6. CREATE AND EDIT TASKS
# ================================================

if st.session_state.show_editor:

    existing = find_task(
        st.session_state.editing_id
    )

    st.subheader(
        "Edit your plan"
        if existing
        else "🌷 Create a new plan"
    )

    categories = list(CATEGORIES.keys())

    with st.form(
        "task_form_" +
        str(st.session_state.form_version)
    ):

        title = st.text_input(
            "Task or event name",
            value=existing["title"]
            if existing else "",
            placeholder="What are we planning?"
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

            course = st.text_input(
                "Course / Subject (optional)",
                value=existing.get("course", "")
                if existing else "",
                placeholder="Example: Calculus I"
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

            task_types = [
                "Task",
                "Assignment",
                "Exam",
                "Class",
                "Meeting",
                "Work shift",
                "Appointment",
                "Event",
                "Workout"
            ]

            existing_type = (
                existing.get("type", "Task")
                if existing else "Task"
            )

            task_type = st.selectbox(
                "Type of plan",
                task_types,
                index=task_types.index(existing_type)
                if existing_type in task_types else 0
            )

            minutes = st.number_input(
                "Minutes spent",
                min_value=0,
                step=15,
                value=int(
                    existing.get("minutes", 0)
                ) if existing else 0
            )

        notes = st.text_area(
            "Notes",
            value=existing["notes"]
            if existing else "",
            placeholder=(
                "Assignment details, locations, "
                "meeting notes..."
            )
        )

        allow_overlap = st.checkbox(
            "Allow overlapping commitments"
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

            elif end <= start:
                st.error(
                    "End time must be after start time."
                )

            else:

                new_task = {
                    "id": existing["id"]
                    if existing
                    else str(uuid.uuid4()),

                    "title": title.strip(),
                    "category": category,
                    "date": task_date.isoformat(),
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "priority": priority,
                    "notes": notes.strip(),
                    "course": course.strip(),
                    "type": task_type,
                    "minutes": int(minutes),

                    "completed": existing["completed"]
                    if existing else False
                }

                conflicts = find_conflicts(new_task)

                if conflicts and not allow_overlap:

                    st.warning(
                        "Schedule conflict with: "
                        + ", ".join(conflicts)
                        + ". Change the time or allow "
                        "overlapping commitments."
                    )

                else:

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

# ================================================
# 7. DISPLAY TASKS
# ================================================

def display_tasks(tasks, prefix="task"):

    if not tasks:

        render_html(
            '<div style="background:#F7ECEF;'
            'padding:20px;border-radius:15px;'
            'color:#896675;">'
            'Nothing planned here yet. ♡'
            '</div>'
        )

        return

    for task in tasks:

        task_id = task["id"]
        title = html.escape(task["title"])
        notes = html.escape(
            task.get("notes", "")
        ).replace("\n", "<br>")

        course = html.escape(
            task.get("course", "")
        )

        task_type = html.escape(
            task.get("type", "Task")
        )

        task_day = date.fromisoformat(task["date"])

        overdue = (
            task_day < today
            and not task["completed"]
        )

        if task["completed"]:
            title = f"<s>{title}</s>"

        priority_colors = {
            "Low": "#819B79",
            "Medium": "#9C813F",
            "High": "#C58365",
            "Urgent": "#BF5268"
        }

        priority_color = priority_colors[
            task["priority"]
        ]

        overdue_text = (
            " · OVERDUE" if overdue else ""
        )

        with st.container(border=True):

            render_html(
                f'<div class="task-title">{title}</div>'
                + category_badge(task["category"])
                + f'<span class="category-pill" '
                f'style="background:#FFF4EF;'
                f'color:{priority_color};">'
                f'{task["priority"]} priority'
                f'{overdue_text}</span>'
                f'<div class="task-description">'
                f'{task_type} · '
                f'{task_day.strftime("%b %d, %Y")}'
                f' · {format_time(task["start"])}'
                f' – {format_time(task["end"])}'
                f'</div>'
                f'<div class="task-description">'
                f'{course}</div>'
                f'<div class="task-description">'
                f'{notes}</div>'
            )

            col1, col2, col3 = st.columns(3)

            col1.button(
                "Undo" if task["completed"]
                else "✓ Complete",
                key=prefix + "_done_" + task_id,
                on_click=complete_task,
                args=(task_id,),
                use_container_width=True
            )

            col2.button(
                "Edit",
                key=prefix + "_edit_" + task_id,
                on_click=open_editor,
                args=(task_id,),
                use_container_width=True
            )

            col3.button(
                "Delete",
                key=prefix + "_delete_" + task_id,
                on_click=delete_task,
                args=(task_id,),
                use_container_width=True
            )

# ================================================
# 8. SEARCH AND FILTERS
# ================================================

def filter_tasks(tasks, prefix):

    col1, col2 = st.columns([2, 1])

    search = col1.text_input(
        "Search",
        placeholder="Search your plans...",
        key=prefix + "_search"
    )

    priority = col2.selectbox(
        "Priority",
        ["All"] + PRIORITIES,
        key=prefix + "_priority"
    )

    result = tasks

    if search:

        query = search.lower()

        result = [
            task for task in result
            if query in task["title"].lower()
            or query in task.get("notes", "").lower()
            or query in task.get("course", "").lower()
        ]

    if priority != "All":

        result = [
            task for task in result
            if task["priority"] == priority
        ]

    return result

# ================================================
# 9. CALCULATE DASHBOARD STATISTICS
# ================================================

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

# ================================================
# 10. HOME DASHBOARD
# ================================================

if page == "🏠 Home":

    safe_name = html.escape(
        st.session_state.planner_name
    )

    render_html(
        f'<div class="hero-card">'
        f'<div class="eyebrow">'
        f'YOUR PERSONAL PLANNER</div>'
        f'<div class="hero-title">'
        f'Hello, {safe_name}! ✿</div>'
        f'<div class="hero-subtitle">'
        f'{today.strftime("%A, %B %d, %Y")}'
        f'</div>'
        f'<div class="hero-subtitle">'
        f'Organize your life. Grow at your own pace.'
        f'</div></div>'
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Today",
        len(today_tasks)
    )

    col2.metric(
        "Upcoming",
        len(upcoming_tasks)
    )

    col3.metric(
        "Completed",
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

        display_tasks(
            filter_tasks(today_tasks, "home"),
            "home"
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
                date.fromisoformat(task["date"])
                - today
            ).days

            st.write(task["title"])

            st.caption(
                f"{task['category']} · "
                f"In {days} day(s)"
            )

        if not upcoming_tasks:
            st.caption("Your next few days look clear.")

        st.divider()

        st.header("Your week")

        monday = today - timedelta(
            days=today.weekday()
        )

        weekly_data = []

        for offset in range(7):

            day = monday + timedelta(days=offset)

            weekly_data.append({
                "Day": day.strftime("%a"),
                "Plans": sum(
                    1 for task in tasks
                    if task["date"] == day.isoformat()
                )
            })

        weekly_df = pd.DataFrame(weekly_data)

        weekly_df["Day"] = pd.Categorical(
            weekly_df["Day"],
            categories=[
                "Mon", "Tue", "Wed", "Thu",
                "Fri", "Sat", "Sun"
            ],
            ordered=True
        )

        st.bar_chart(
            weekly_df,
            x="Day",
            y="Plans",
            color="#C995A9"
        )

# ================================================
# 11. CALENDAR
# ================================================

elif page == "📅 Calendar":

    st.title("Your calendar")

    st.caption(
        "Make room for everything that matters."
    )

    view = st.radio(
        "Calendar view",
        ["Month", "Week", "Day"],
        horizontal=True
    )

    if view == "Month":

        year = st.session_state.calendar_year
        month = st.session_state.calendar_month

        prev, heading, nxt = st.columns([1, 5, 1])

        prev.button(
            "←",
            key="previous_month",
            on_click=change_month,
            args=(-1,)
        )

        with heading:

            render_html(
                f'<div class="calendar-heading">'
                f'{calendar.month_name[month]} {year}'
                f'</div>'
            )

        nxt.button(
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

        for week in calendar.monthcalendar(year, month):

            cols = st.columns(7)

            for col, day in zip(cols, week):

                with col:

                    if day == 0:

                        st.write("")

                    else:

                        current = date(year, month, day)

                        day_tasks = [
                            task for task in tasks
                            if task["date"]
                            == current.isoformat()
                        ]

                        label = str(day)

                        if current == today:
                            label += " ♡"

                        if current == st.session_state.selected_date:
                            label += " •"

                        with st.container(border=True):

                            if st.button(
                                label,
                                key=f"cal_{year}_{month}_{day}",
                                use_container_width=True
                            ):
                                st.session_state.selected_date = current
                                st.rerun()

                            for task in day_tasks[:3]:

                                color = CATEGORIES[
                                    task["category"]
                                ]

                                safe_title = html.escape(
                                    task["title"]
                                )

                                render_html(
                                    f'<div class="event-tag" '
                                    f'style="background:{color}">'
                                    f'{safe_title}</div>'
                                )

                            if len(day_tasks) > 3:

                                st.caption(
                                    f"+{len(day_tasks)-3} more"
                                )

        selected = st.session_state.selected_date

        st.divider()

        st.subheader(
            selected.strftime("%A, %B %d, %Y")
        )

        st.button(
            "+ Add plan for this date",
            on_click=open_editor,
            key="calendar_add"
        )

        display_tasks(
            [
                task for task in tasks
                if task["date"] == selected.isoformat()
            ],
            "monthly"
        )

    elif view == "Week":

        selected = st.date_input(
            "Choose a week",
            value=st.session_state.selected_date
        )

        st.session_state.selected_date = selected

        monday = selected - timedelta(
            days=selected.weekday()
        )

        for offset in range(7):

            current = monday + timedelta(days=offset)

            st.subheader(
                current.strftime("%A, %B %d")
            )

            display_tasks(
                [
                    task for task in tasks
                    if task["date"] == current.isoformat()
                ],
                "week_" + str(offset)
            )

    else:

        selected = st.date_input(
            "Choose a day",
            value=st.session_state.selected_date
        )

        st.session_state.selected_date = selected

        st.button(
            "+ Add plan",
            on_click=open_editor,
            key="daily_add"
        )

        display_tasks(
            [
                task for task in tasks
                if task["date"] == selected.isoformat()
            ],
            "daily"
        )

# ================================================
# 12. CATEGORY PAGES
# ================================================

elif page.split(" ", 1)[1] in CATEGORIES:

    category = page.split(" ", 1)[1]

    st.title(ICONS[category] + " " + category)

    st.caption(
        "Keep this part of your life "
        "beautifully organized."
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

    if category == "School":

        st.subheader("Academic planner")

        tab1, tab2, tab3, tab4 = st.tabs([
            "All plans",
            "Assignments",
            "Exams",
            "Classes"
        ])

        with tab1:

            display_tasks(
                filter_tasks(
                    category_tasks,
                    "school"
                ),
                "school"
            )

        with tab2:

            display_tasks(
                [
                    task for task in category_tasks
                    if task.get("type") == "Assignment"
                ],
                "assignments"
            )

        with tab3:

            exams = [
                task for task in category_tasks
                if task.get("type") == "Exam"
                and not task["completed"]
            ]

            for exam in exams:

                days = (
                    date.fromisoformat(exam["date"])
                    - today
                ).days

                if days >= 0:
                    st.caption(
                        f'{exam["title"]}: '
                        f'{days} day(s) remaining'
                    )

            display_tasks(exams, "exams")

        with tab4:

            display_tasks(
                [
                    task for task in category_tasks
                    if task.get("type") == "Class"
                ],
                "classes"
            )

    else:

        display_tasks(
            filter_tasks(
                category_tasks,
                "category"
            ),
            "category"
        )

# ================================================
# 13. TO-DO LIST
# ================================================

elif page == "✓ To-Do List":

    st.title("Your to-do list")

    st.caption("One small step at a time. ♡")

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

# ================================================
# 14. REMINDERS
# ================================================

elif page == "🔔 Reminders":

    st.title("Reminders & deadlines")

    st.caption(
        "Stay ahead of your upcoming commitments."
    )

    st.header("Overdue")

    if overdue_tasks:

        st.warning(
            f"You have {len(overdue_tasks)} "
            "overdue plan(s)."
        )

    display_tasks(
        overdue_tasks,
        "overdue"
    )

    st.header("Due today")

    display_tasks(
        [
            task for task in today_tasks
            if not task["completed"]
        ],
        "due_today"
    )

    st.header("Next seven days")

    display_tasks(
        upcoming_tasks,
        "upcoming"
    )

    st.caption(
        "Reminders are displayed inside your planner. "
        "External notifications are not enabled yet."
    )

# ================================================
# 15. ANALYTICS
# ================================================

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

    col1.metric("Total plans", len(tasks))
    col2.metric("Completion", f"{rate:.0%}")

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

        render_html(
            f'<div style="margin:14px 0;">'
            f'<b>{safe_category}</b> · {count} plans'
            f'<div style="background:#EEE6E5;'
            f'height:16px;border-radius:20px;'
            f'margin-top:8px;overflow:hidden;">'
            f'<div style="background:{color};'
            f'width:{percentage*100}%;'
            f'height:16px;border-radius:20px;">'
            f'</div></div></div>'
        )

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
        pd.DataFrame(time_data),
        x="Category",
        y="Hours",
        color="#B5C7A8"
    )

# ================================================
# 16. SETTINGS AND BACKUPS
# ================================================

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

        st.success(
            "Your preferences have been updated."
        )

    st.divider()

    st.subheader("Your category colors")

    for category, color in CATEGORIES.items():

        render_html(
            f'<div style="padding:14px;'
            f'margin:8px 0;background:{color};'
            f'border-radius:12px;color:#56464D;">'
            f'{html.escape(category)}</div>'
        )

    st.divider()

    st.subheader("Download your planner")

    backup = {
        "name": st.session_state.planner_name,
        "tasks": st.session_state.tasks,
        "courses": st.session_state.courses
    }

    st.download_button(
        "↓ Download planner backup",
        data=json.dumps(
            backup,
            indent=2,
            ensure_ascii=False
        ),
        file_name="bloom_planner_backup.json",
        mime="application/json"
    )

    st.subheader("Restore your planner")

    uploaded = st.file_uploader(
        "Upload your saved Bloom Planner backup",
        type=["json"]
    )

    confirm_restore = st.checkbox(
        "Replace my current tasks with this backup"
    )

    if st.button(
        "Restore backup",
        disabled=(
            uploaded is None
            or not confirm_restore
        )
    ):

        try:

            data = json.loads(
                uploaded.getvalue().decode("utf-8")
            )

            restored_tasks, restored_name, restored_courses = (
                validate_backup(data)
            )

            st.session_state.tasks = restored_tasks
            st.session_state.planner_name = restored_name
            st.session_state.courses = restored_courses

            st.success("Your planner has been restored.")

        except Exception as error:

            st.error(
                "Unable to restore this backup: "
                + str(error)
            )

    st.info(
        "Your plans are currently stored in your "
        "active session. Download a backup before "
        "refreshing or closing the website."
    )

# ================================================
# 17. FOOTER
# ================================================

st.divider()

render_html(
    '<div class="footer">'
    '✿ Bloom Planner · '
    'Made for a beautifully organized life ♡'
    '</div>'
)
