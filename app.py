
import streamlit as st
import pandas as pd
import calendar
import uuid
import html

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
from supabase import create_client

# ================================================
# BLOOM PLANNER — VERSION 3.0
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

PRIORITIES = ["Low", "Medium", "High", "Urgent"]

TYPES = [
    "Task", "Assignment", "Exam", "Class",
    "Meeting", "Work shift", "Appointment",
    "Event", "Workout"
]

REPEATS = ["None", "Daily", "Weekly", "Monthly"]

# ================================================
# DATABASE CONNECTION
# ================================================

try:
    db = create_client(
        st.secrets["supabase"]["url"],
        st.secrets["supabase"]["key"]
    )
except Exception:
    st.error(
        "Unable to initialize Supabase. "
        "Check your Streamlit Secrets."
    )
    st.stop()


def load_tasks():

    records = []
    offset = 0

    while True:

        response = (
            db.table("planner_tasks")
            .select("*")
            .order("id")
            .range(offset, offset + 499)
            .execute()
        )

        batch = response.data or []
        records.extend(batch)

        if len(batch) < 500:
            break

        offset += 500

    return sorted(
        records,
        key=lambda t: (
            t["date"],
            t.get("start_time") or ""
        )
    )


def load_name():

    response = (
        db.table("planner_settings")
        .select("planner_name")
        .eq("id", 1)
        .execute()
    )

    if response.data:
        return response.data[0]["planner_name"]

    return "Lovely"


def save_name(name):

    db.table("planner_settings").upsert({
        "id": 1,
        "planner_name": name,
        "updated_at": datetime.now(
            ZoneInfo("UTC")
        ).isoformat()
    }).execute()


def save_tasks(records):

    db.table("planner_tasks").upsert(
        records
    ).execute()


def remove_task(task_id):

    db.table("planner_tasks").delete().eq(
        "id", task_id
    ).execute()


def toggle_task(task):

    db.table("planner_tasks").update({
        "completed": not task["completed"]
    }).eq("id", task["id"]).execute()


# ================================================
# WEBSITE DESIGN
# ================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=DM+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background: #FFF9F3;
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
    font-size: 36px !important;
}

h2 {
    font-size: 27px !important;
}

h3 {
    font-size: 21px !important;
}

[data-testid="stHeader"] {
    background: #FFF9F3;
}

.block-container {
    padding-top: 5rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg, #F4DCE4, #FAEEF2
    );
    border-right: 1px solid #EBD8DF;
}

[data-testid="stSidebar"] label {
    color: #654F58 !important;
}

.brand {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 25px;
    font-weight: 600;
    color: #77545E;
    padding-top: 12px;
}

.hero {
    background: linear-gradient(
        120deg, #F4DCE4, #FAECE6, #E5EDD9
    );
    border-radius: 24px;
    padding: 30px;
    margin-bottom: 20px;
    border: 1px solid #EDDFE3;
}

.hero-title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 37px;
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
    letter-spacing: 2px;
    font-weight: 600;
    margin-bottom: 10px;
}

.stat-card {
    border-radius: 20px;
    padding: 20px;
    color: #77545E;
    min-height: 110px;
    border: 1px solid rgba(119,84,94,0.08);
}

.stat-label {
    font-size: 13px;
    font-weight: 600;
}

.stat-value {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 36px;
    margin-top: 8px;
}

.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] button {
    background: #F0D6E0;
    color: #654550;
    border: 1px solid #E5C5D2;
    border-radius: 12px;
    font-weight: 600;
    min-height: 42px;
}

.stButton > button:hover {
    background: #E7BDCD;
    color: #51343E;
}

[data-testid="stForm"] {
    background: #FFFFFF;
    border-radius: 20px;
    padding: 22px;
    border: 1px solid #EDDFE3;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    border-radius: 18px;
    padding: 16px;
    border: 1px solid #EDDFE3;
}

.task-title {
    font-size: 18px;
    font-weight: 600;
    color: #604C54;
    overflow-wrap: anywhere;
}

.task-detail {
    font-size: 13px;
    color: #85737A;
    margin-top: 7px;
    overflow-wrap: anywhere;
}

.pill {
    display: inline-block;
    padding: 5px 11px;
    border-radius: 20px;
    font-size: 12px;
    color: #56464D;
    margin: 8px 5px 3px 0;
}

.quote {
    background: #F7E9EF;
    border-radius: 18px;
    padding: 22px;
    color: #896675;
    font-family: 'Playfair Display', Georgia, serif;
    font-style: italic;
    text-align: center;
}

.event-tag {
    padding: 5px 7px;
    border-radius: 6px;
    margin: 3px 0;
    font-size: 11px;
    color: #56464D;
    overflow-wrap: anywhere;
}

.empty-card {
    background: #F7ECEF;
    padding: 20px;
    border-radius: 15px;
    color: #896675;
}

.footer {
    text-align: center;
    color: #A58B95;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


def render(content):

    st.markdown(
        content.strip(),
        unsafe_allow_html=True
    )


def stat_card(label, value, color):

    render(
        f'<div class="stat-card" '
        f'style="background:{color}">'
        f'<div class="stat-label">{label}</div>'
        f'<div class="stat-value">{value}</div>'
        f'</div>'
    )


# ================================================
# LOAD SAVED INFORMATION
# ================================================

try:
    tasks = load_tasks()
    planner_name = load_name()

except Exception:

    st.error(
        "Bloom Planner could not read your database. "
        "Check your Supabase project, API key, "
        "table names and Streamlit Secrets."
    )

    st.stop()


# ================================================
# SESSION SETTINGS
# ================================================

defaults = {
    "selected_date": today,
    "month": today.month,
    "year": today.year,
    "editor_open": False,
    "editing_id": None,
    "form_version": 0,
    "default_category": "School",
    "message": ""
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


def open_editor(
    task_id=None,
    category="School",
    selected_day=None
):

    st.session_state.editor_open = True
    st.session_state.editing_id = task_id
    st.session_state.default_category = category
    st.session_state.form_version += 1

    if selected_day is not None:
        st.session_state.selected_date = selected_day


def close_editor():

    st.session_state.editor_open = False
    st.session_state.editing_id = None


def change_month(amount):

    month = st.session_state.month + amount
    year = st.session_state.year

    if month > 12:
        month = 1
        year += 1

    elif month < 1:
        month = 12
        year -= 1

    st.session_state.month = month
    st.session_state.year = year


def format_time(value):

    if not value:
        return ""

    return time.fromisoformat(value).strftime(
        "%I:%M %p"
    ).lstrip("0")


def next_month(day, amount):

    month_index = day.month - 1 + amount

    year = day.year + month_index // 12
    month = month_index % 12 + 1

    new_day = min(
        day.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, new_day)


def refresh(message):

    st.session_state.message = message
    st.rerun()


# ================================================
# SIDEBAR
# ================================================

with st.sidebar:

    render(
        '<div class="brand">'
        '✿ Bloom Planner'
        '</div>'
    )

    st.caption(
        "Your little corner of organization."
    )

    st.divider()

    st.markdown("**MY PLANNER**")

    page = st.radio(
        "Navigation",
        [
            "⌂ Home",
            "▦ Calendar",
            "School",
            "Work",
            "Sorority & Organizations",
            "Personal",
            "Wellness",
            "✓ To-Do List",
            "Reminders",
            "Analytics",
            "Settings"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    selected_category = (
        page if page in CATEGORIES else "School"
    )

    st.button(
        "＋ New plan",
        use_container_width=True,
        on_click=open_editor,
        args=(None, selected_category)
    )

    render(
        '<div class="quote">'
        'A little progress each day '
        'adds up to lovely things.'
        '<br><br>♡'
        '</div>'
    )

    st.success("Database connected")

    st.caption("Bloom Planner · Version 3.0")


if st.session_state.message:

    st.success(st.session_state.message)
    st.session_state.message = ""


# ================================================
# CREATE AND EDIT TASKS
# ================================================

if st.session_state.editor_open:

    existing = next(
        (
            task for task in tasks
            if task["id"]
            == st.session_state.editing_id
        ),
        None
    )

    st.header(
        "Edit your plan"
        if existing
        else "✿ Create a new plan"
    )

    names = list(CATEGORIES.keys())

    with st.form(
        "editor_" +
        str(st.session_state.form_version)
    ):

        title = st.text_input(
            "Name of your plan",
            value=existing["title"]
            if existing else "",
            placeholder="What are we planning?"
        )

        left, right = st.columns(2)

        with left:

            category = st.selectbox(
                "Category",
                names,
                index=names.index(
                    existing["category"]
                    if existing
                    else st.session_state.default_category
                )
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
                    existing["start_time"]
                ) if existing
                and existing.get("start_time")
                else time(9, 0)
            )

            course = st.text_input(
                "Course / Subject (optional)",
                value=existing.get("course") or ""
                if existing else ""
            )

        with right:

            priority = st.selectbox(
                "Priority",
                PRIORITIES,
                index=PRIORITIES.index(
                    existing["priority"]
                    if existing else "Medium"
                )
            )

            end = st.time_input(
                "End time",
                value=time.fromisoformat(
                    existing["end_time"]
                ) if existing
                and existing.get("end_time")
                else time(10, 0)
            )

            task_type = st.selectbox(
                "Type of plan",
                TYPES,
                index=TYPES.index(
                    existing.get("type", "Task")
                ) if existing
                and existing.get("type") in TYPES
                else 0
            )

            minutes = st.number_input(
                "Minutes spent",
                min_value=0,
                step=15,
                value=int(
                    existing.get("minutes") or 0
                ) if existing else 0
            )

        notes = st.text_area(
            "Notes",
            value=existing.get("notes") or ""
            if existing else ""
        )

        if not existing:

            recurrence = st.selectbox(
                "Repeat",
                REPEATS
            )

            occurrences = st.number_input(
                "Number of occurrences, including first",
                min_value=1,
                max_value=100,
                value=4
            )

        else:

            recurrence = (
                existing.get("recurrence") or "None"
            )

            occurrences = 1

            st.caption(
                "Editing this occurrence only."
            )

        allow_overlap = st.checkbox(
            "Allow overlapping commitments"
        )

        a, b = st.columns(2)

        submitted = a.form_submit_button(
            "♡ Save my plan",
            use_container_width=True
        )

        cancelled = b.form_submit_button(
            "Cancel",
            use_container_width=True
        )

        if cancelled:

            close_editor()
            st.rerun()

        if submitted:

            if not title.strip():

                st.error("Enter a name for your plan.")

            elif end <= start:

                st.error(
                    "End time must be after start time."
                )

            else:

                count = (
                    int(occurrences)
                    if recurrence != "None"
                    and not existing
                    else 1
                )

                records = []

                for i in range(count):

                    day = task_date

                    if recurrence == "Daily":

                        day += timedelta(days=i)

                    elif recurrence == "Weekly":

                        day += timedelta(weeks=i)

                    elif recurrence == "Monthly":

                        day = next_month(task_date, i)

                    record = {
                        "id": existing["id"]
                        if existing
                        else str(uuid.uuid4()),

                        "title": title.strip(),
                        "category": category,
                        "date": day.isoformat(),
                        "start_time": start.isoformat(),
                        "end_time": end.isoformat(),
                        "priority": priority,
                        "course": course.strip(),
                        "type": task_type,
                        "notes": notes.strip(),
                        "minutes": int(minutes),
                        "recurrence": recurrence,

                        "completed": existing["completed"]
                        if existing else False
                    }

                    records.append(record)

                conflicts = []

                for record in records:

                    for other in tasks:

                        if (
                            other["id"] == record["id"]
                            or other["completed"]
                            or other["date"] != record["date"]
                            or not other.get("start_time")
                            or not other.get("end_time")
                        ):

                            continue

                        if (
                            time.fromisoformat(
                                record["start_time"]
                            )
                            < time.fromisoformat(
                                other["end_time"]
                            )
                            and time.fromisoformat(
                                record["end_time"]
                            )
                            > time.fromisoformat(
                                other["start_time"]
                            )
                        ):

                            conflicts.append(
                                other["title"]
                            )

                if conflicts and not allow_overlap:

                    st.warning(
                        "Schedule conflict with: "
                        + ", ".join(
                            sorted(set(conflicts))
                        )
                    )

                else:

                    try:

                        save_tasks(records)
                        close_editor()

                        refresh(
                            f"{len(records)} plan(s) "
                            "saved permanently. ♡"
                        )

                    except Exception:

                        st.error(
                            "Could not save your plan. "
                            "Your database may be unavailable."
                        )


# ================================================
# DISPLAY TASKS
# ================================================

def display_tasks(records, prefix):

    if not records:

        render(
            '<div class="empty-card">'
            'Nothing planned here yet. ♡'
            '</div>'
        )

        return

    for task in records:

        task_id = task["id"]
        title = html.escape(task["title"])

        if task["completed"]:

            title = f"<s>{title}</s>"

        category = task["category"]

        color = CATEGORIES.get(
            category, "#EFE7E4"
        )

        notes = html.escape(
            task.get("notes") or ""
        ).replace("\n", "<br>")

        course = html.escape(
            task.get("course") or ""
        )

        kind = html.escape(
            task.get("type") or "Task"
        )

        priority = html.escape(
            task.get("priority") or "Medium"
        )

        day = date.fromisoformat(task["date"])

        overdue = (
            day < today
            and not task["completed"]
        )

        time_label = (
            format_time(task.get("start_time"))
            + " – "
            + format_time(task.get("end_time"))
        )

        with st.container(border=True):

            render(
                f'<div class="task-title">'
                f'{title}</div>'

                f'<span class="pill" '
                f'style="background:{color}">'
                f'{html.escape(category)}</span>'

                f'<span class="pill" '
                f'style="background:#FFF1EB">'
                f'{priority} priority'
                f'{" · Overdue" if overdue else ""}'
                f'</span>'

                f'<div class="task-detail">'
                f'{kind} · '
                f'{day.strftime("%b %d, %Y")}'
                f' · {time_label}</div>'

                f'<div class="task-detail">'
                f'{course}</div>'

                f'<div class="task-detail">'
                f'{notes}</div>'
            )

            a, b, c = st.columns(3)

            if a.button(
                "Undo" if task["completed"]
                else "✓ Complete",
                key=prefix + "_done_" + task_id,
                use_container_width=True
            ):

                try:
                    toggle_task(task)
                    refresh("Plan updated.")
                except Exception:
                    st.error("Unable to update plan.")

            b.button(
                "Edit",
                key=prefix + "_edit_" + task_id,
                on_click=open_editor,
                args=(task_id,),
                use_container_width=True
            )

            if c.button(
                "Delete",
                key=prefix + "_delete_" + task_id,
                use_container_width=True
            ):

                st.session_state[
                    "confirm_" + task_id
                ] = True

            if st.session_state.get(
                "confirm_" + task_id, False
            ):

                st.warning("Delete this plan?")

                yes, no = st.columns(2)

                if yes.button(
                    "Confirm delete",
                    key=prefix + "_yes_" + task_id
                ):

                    try:

                        remove_task(task_id)

                        st.session_state.pop(
                            "confirm_" + task_id,
                            None
                        )

                        refresh("Plan deleted.")

                    except Exception:

                        st.error(
                            "Unable to delete plan."
                        )

                if no.button(
                    "Cancel",
                    key=prefix + "_no_" + task_id
                ):

                    st.session_state.pop(
                        "confirm_" + task_id,
                        None
                    )

                    st.rerun()


def filter_tasks(records, prefix):

    a, b = st.columns([2, 1])

    search = a.text_input(
        "Search",
        placeholder="Search your plans...",
        key=prefix + "_search"
    )

    priority = b.selectbox(
        "Priority",
        ["All"] + PRIORITIES,
        key=prefix + "_priority"
    )

    result = records

    if search:

        query = search.lower()

        result = [
            task for task in result
            if query in task["title"].lower()
            or query in (
                task.get("notes") or ""
            ).lower()
            or query in (
                task.get("course") or ""
            ).lower()
        ]

    if priority != "All":

        result = [
            task for task in result
            if task["priority"] == priority
        ]

    return result


# ================================================
# DASHBOARD CALCULATIONS
# ================================================

today_tasks = [
    task for task in tasks
    if task["date"] == today.isoformat()
]

completed_today = [
    task for task in today_tasks
    if task["completed"]
]

upcoming = [
    task for task in tasks
    if today < date.fromisoformat(task["date"])
    <= today + timedelta(days=7)
    and not task["completed"]
]

overdue = [
    task for task in tasks
    if date.fromisoformat(task["date"]) < today
    and not task["completed"]
]


# ================================================
# HOME
# ================================================

if page == "⌂ Home":

    safe_name = html.escape(planner_name)

    render(
        '<div class="hero">'
        '<div class="eyebrow">'
        'YOUR PERSONAL PLANNER</div>'

        f'<div class="hero-title">'
        f'Hello, {safe_name}! ✿</div>'

        f'<div class="hero-subtitle">'
        f'{today.strftime("%A, %B %d, %Y")}'
        f'</div>'

        '<div class="hero-subtitle">'
        'Organize your life. '
        'Grow at your own pace.'
        '</div></div>'
    )

    cards = st.columns(4)

    for column, label, value, color in zip(
        cards,
        ["Today", "Upcoming", "Completed", "Overdue"],
        [
            len(today_tasks),
            len(upcoming),
            len(completed_today),
            len(overdue)
        ],
        [
            "#F3D6E1",
            "#DCE8D5",
            "#E5DCF4",
            "#F8E0D0"
        ]
    ):

        with column:

            stat_card(label, value, color)

    st.write("")

    left, right = st.columns([2, 1])

    with left:

        st.header("Today's agenda")

        st.button(
            "+ Add to today's schedule",
            on_click=open_editor,
            args=(None, "School", today)
        )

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

        for task in upcoming[:5]:

            remaining = (
                date.fromisoformat(task["date"])
                - today
            ).days

            st.write(task["title"])

            st.caption(
                f"{task['category']} · "
                f"{remaining} day(s) away"
            )

        if not upcoming:

            st.caption(
                "Your next few days look clear."
            )

        st.divider()

        st.header("Your week")

        monday = today - timedelta(
            days=today.weekday()
        )

        week_data = []

        for offset in range(7):

            day = monday + timedelta(days=offset)

            week_data.append({
                "Day": day.strftime("%a"),
                "Plans": sum(
                    task["date"] == day.isoformat()
                    for task in tasks
                )
            })

        df = pd.DataFrame(week_data)

        df["Day"] = pd.Categorical(
            df["Day"],
            categories=[
                "Mon", "Tue", "Wed", "Thu",
                "Fri", "Sat", "Sun"
            ],
            ordered=True
        )

        st.bar_chart(
            df,
            x="Day",
            y="Plans",
            color="#C995A9"
        )


# ================================================
# CALENDAR
# ================================================

elif page == "▦ Calendar":

    st.title("Your calendar")

    st.caption(
        "Make room for everything that matters."
    )

    view = st.radio(
        "View",
        ["Month", "Week", "Day"],
        horizontal=True
    )

    if view == "Month":

        year = st.session_state.year
        month = st.session_state.month

        a, b, c = st.columns([1, 5, 1])

        a.button(
            "←",
            on_click=change_month,
            args=(-1,)
        )

        b.subheader(
            f"{calendar.month_name[month]} {year}"
        )

        c.button(
            "→",
            on_click=change_month,
            args=(1,)
        )

        for column, label in zip(
            st.columns(7),
            ["Mon", "Tue", "Wed", "Thu",
             "Fri", "Sat", "Sun"]
        ):

            column.markdown("**" + label + "**")

        for week in calendar.monthcalendar(
            year, month
        ):

            columns = st.columns(7)

            for column, day in zip(columns, week):

                with column:

                    if not day:

                        st.write("")
                        continue

                    current = date(year, month, day)

                    plans = [
                        task for task in tasks
                        if task["date"]
                        == current.isoformat()
                    ]

                    label = str(day)

                    if current == today:
                        label += " ♡"

                    if (
                        current
                        == st.session_state.selected_date
                    ):
                        label += " •"

                    with st.container(border=True):

                        if st.button(
                            label,
                            key=f"date_{year}_{month}_{day}",
                            use_container_width=True
                        ):

                            st.session_state.selected_date = (
                                current
                            )

                            st.rerun()

                        for task in plans[:3]:

                            color = CATEGORIES.get(
                                task["category"],
                                "#EEE7E3"
                            )

                            render(
                                f'<div class="event-tag" '
                                f'style="background:{color}">'
                                f'{html.escape(task["title"])}'
                                f'</div>'
                            )

                        if len(plans) > 3:

                            st.caption(
                                f"+{len(plans)-3} more"
                            )

        selected = st.session_state.selected_date

        st.divider()

        st.header(
            selected.strftime("%A, %B %d")
        )

        st.button(
            "+ Add plan for this date",
            on_click=open_editor,
            args=(None, "School", selected)
        )

        display_tasks(
            [
                task for task in tasks
                if task["date"] == selected.isoformat()
            ],
            "month"
        )

    else:

        selected = st.date_input(
            "Choose a date",
            value=st.session_state.selected_date
        )

        st.session_state.selected_date = selected

        if view == "Week":

            first = selected - timedelta(
                days=selected.weekday()
            )

            days = [
                first + timedelta(days=i)
                for i in range(7)
            ]

        else:

            days = [selected]

        for day in days:

            st.subheader(
                day.strftime("%A, %B %d")
            )

            st.button(
                "+ Add plan",
                key="add_" + day.isoformat(),
                on_click=open_editor,
                args=(None, "School", day)
            )

            display_tasks(
                [
                    task for task in tasks
                    if task["date"] == day.isoformat()
                ],
                "day_" + day.isoformat()
            )


# ================================================
# CATEGORY PAGES
# ================================================

elif page in CATEGORIES:

    st.title("✿ " + page)

    category_tasks = [
        task for task in tasks
        if task["category"] == page
    ]

    completed = sum(
        task["completed"]
        for task in category_tasks
    )

    a, b, c = st.columns(3)

    a.metric("Total plans", len(category_tasks))

    b.metric(
        "Remaining",
        len(category_tasks) - completed
    )

    c.metric("Completed", completed)

    st.button(
        "+ Add to " + page,
        on_click=open_editor,
        args=(None, page)
    )

    if page == "School":

        tabs = st.tabs([
            "All plans",
            "Assignments",
            "Exams",
            "Classes"
        ])

        with tabs[0]:

            display_tasks(
                filter_tasks(
                    category_tasks, "school"
                ),
                "school"
            )

        for tab, kind in zip(
            tabs[1:],
            ["Assignment", "Exam", "Class"]
        ):

            with tab:

                selected_tasks = [
                    task for task in category_tasks
                    if task.get("type") == kind
                ]

                if kind == "Exam":

                    for task in selected_tasks:

                        days = (
                            date.fromisoformat(
                                task["date"]
                            ) - today
                        ).days

                        if days >= 0:

                            st.caption(
                                f'{task["title"]}: '
                                f'{days} days remaining'
                            )

                display_tasks(
                    selected_tasks, kind
                )

    else:

        display_tasks(
            filter_tasks(
                category_tasks, "category"
            ),
            "category"
        )


# ================================================
# TO-DO LIST
# ================================================

elif page == "✓ To-Do List":

    st.title("Your to-do list")

    status = st.radio(
        "Show",
        ["Incomplete", "Completed", "All"],
        horizontal=True
    )

    visible = tasks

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

    display_tasks(
        filter_tasks(visible, "todo"),
        "todo"
    )


# ================================================
# REMINDERS
# ================================================

elif page == "Reminders":

    st.title("Reminders & deadlines")

    st.header("Overdue")

    display_tasks(overdue, "overdue")

    st.header("Due today")

    display_tasks(
        [
            task for task in today_tasks
            if not task["completed"]
        ],
        "due_today"
    )

    st.header("Next seven days")

    display_tasks(upcoming, "upcoming")

    st.caption(
        "These reminders appear inside Bloom Planner. "
        "Push and email notifications are not enabled."
    )


# ================================================
# ANALYTICS
# ================================================

elif page == "Analytics":

    st.title("Your life in numbers")

    completed = sum(
        task["completed"] for task in tasks
    )

    minutes = sum(
        task.get("minutes") or 0
        for task in tasks
    )

    rate = (
        completed / len(tasks)
        if tasks else 0
    )

    a, b, c = st.columns(3)

    a.metric("Total plans", len(tasks))
    b.metric("Completion", f"{rate:.0%}")
    c.metric("Hours tracked", round(minutes / 60, 1))

    st.header("Plans by category")

    for category, color in CATEGORIES.items():

        count = sum(
            task["category"] == category
            for task in tasks
        )

        percent = (
            100 * count / len(tasks)
            if tasks else 0
        )

        render(
            f'<div style="margin:15px 0">'
            f'<b>{html.escape(category)}</b>'
            f' · {count} plans'
            f'<div style="background:#EEE6E5;'
            f'height:15px;border-radius:20px;'
            f'margin-top:8px;overflow:hidden">'
            f'<div style="background:{color};'
            f'width:{percent}%;height:15px">'
            f'</div></div></div>'
        )

    st.header("Time spent by category")

    data = [
        {
            "Category": category,
            "Hours": round(
                sum(
                    task.get("minutes") or 0
                    for task in tasks
                    if task["category"] == category
                ) / 60,
                2
            )
        }
        for category in CATEGORIES
    ]

    st.bar_chart(
        pd.DataFrame(data),
        x="Category",
        y="Hours",
        color="#B5C7A8"
    )


# ================================================
# SETTINGS
# ================================================

elif page == "Settings":

    st.title("Make it yours")

    st.header("Personalization")

    name = st.text_input(
        "What should Bloom call you?",
        value=planner_name
    )

    if st.button("Save preferences"):

        try:

            save_name(name.strip() or "Lovely")

            refresh("Preferences saved permanently.")

        except Exception:

            st.error(
                "Unable to save preferences."
            )

    st.divider()

    st.header("Category colors")

    for category, color in CATEGORIES.items():

        render(
            f'<div style="padding:14px;'
            f'background:{color};'
            f'border-radius:12px;'
            f'margin:8px 0">'
            f'{html.escape(category)}</div>'
        )

    st.divider()

    st.header("Database")

    st.success(
        "Your planner is connected to Supabase."
    )

    st.write(
        f"Saved plans: {len(tasks)}"
    )

    if st.button("Refresh saved information"):

        st.rerun()

    st.header("Download your information")

    export_df = pd.DataFrame(tasks)

    st.download_button(
        "Download planner CSV",
        data=export_df.to_csv(index=False),
        file_name="bloom_planner_backup.csv",
        mime="text/csv"
    )

    st.caption(
        "This version exports saved tasks as CSV. "
        "Backup importing is not implemented yet."
    )


# ================================================
# FOOTER
# ================================================

st.divider()

render(
    '<div class="footer">'
    '✿ Bloom Planner · '
    'Made for a beautifully organized life ♡'
    '</div>'
)
