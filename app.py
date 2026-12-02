import calendar
import html
import uuid
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
from supabase import create_client

st.set_page_config(page_title="Bloom Planner", page_icon="🌸", layout="wide")
TZ = ZoneInfo("America/New_York")
now = datetime.now(TZ)
today = now.date()
COLORS = {"School":"#F3D6E1", "Work":"#DCE8D5", "Sorority & Organizations":"#E5DCF4", "Personal":"#DCE8F3", "Wellness":"#F8E0D0"}
PRIORITIES = ["Low", "Medium", "High", "Urgent"]
TYPES = ["Task", "Assignment", "Exam", "Class", "Meeting", "Work shift", "Appointment", "Event", "Workout"]
REPEATS = ["None", "Daily", "Weekly", "Monthly"]
PAGES = ["Home", "Calendar", *COLORS, "Academic Center", "To-Do List", "Reminders", "Analytics", "Settings"]

# Single-user application: keep Streamlit sharing private. Credentials never enter source code.
try:
    db = create_client(st.secrets["supabase"]["url"], st.secrets["supabase"]["key"])
except Exception:
    st.error("Database connection could not initialize. Check Streamlit Secrets.")
    st.stop()

def read_table(name):
    rows = []
    while True:
        batch = db.table(name).select("*").order("id").range(len(rows), len(rows)+499).execute().data or []
        rows.extend(batch)
        if len(batch) < 500:
            return rows

try:
    tasks = sorted(read_table("planner_tasks"), key=lambda t: (t["date"], t.get("start_time") or ""))
    settings = read_table("planner_settings")
    courses = sorted(read_table("planner_courses"), key=lambda c: c["name"].lower())
    grades = read_table("planner_grades")
    grading_groups = read_table("planner_grade_categories")
except Exception:
    st.error("Cannot load planner tables. Check Supabase availability and run the Version 4 upgrade SQL first.")
    st.stop()

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Playfair+Display:wght@400;600;700&display=swap');
.stApp {background:#FFF9F3;color:#56464D;}
[data-testid="stSidebar"] {background:linear-gradient(#F4DCE4,#FAEEF2);border-right:1px solid #EBD8DF;}
[data-testid="stHeader"] {background:#FFF9F3;}
.block-container {padding-top:5rem;max-width:1500px;padding-bottom:3rem;}
h1,h2,h3,.brand,.hero-title {font-family:'Playfair Display',Georgia,serif!important;color:#77545E!important;}
h2 {font-size:26px!important;} h3 {font-size:21px!important;}
.brand {font-size:25px;font-weight:600;}
.hero {background:linear-gradient(120deg,#F4DCE4,#FAECE6,#E5EDD9);padding:30px;border-radius:24px;margin-bottom:16px;}
.hero-title {font-size:36px;font-weight:600;}
.eyebrow {font-size:11px;letter-spacing:2px;font-weight:600;color:#947782;}
.sub {font-size:14px;color:#806B72;margin-top:9px;overflow-wrap:anywhere;}
.stat {padding:18px;border-radius:18px;color:#77545E;min-height:100px;}
.stat b {font-size:13px;} .stat strong {display:block;font-family:Georgia,serif;font-size:32px;margin-top:8px;}
.stButton button,.stDownloadButton button,[data-testid="stFormSubmitButton"] button {background:#F0D6E0;color:#654550;border:1px solid #E5C5D2;border-radius:12px;font-weight:600;}
[data-testid="stForm"] {background:#FFFFFF;border:1px solid #EDDFE3;border-radius:20px;padding:20px;}
.pill {display:inline-block;padding:5px 10px;border-radius:16px;font-size:12px;color:#56464D;margin:5px 5px 3px 0;}
.tasktitle {font-size:18px;color:#604C54;font-weight:600;overflow-wrap:anywhere;}
.event {padding:5px 7px;border-radius:7px;margin:3px 0;font-size:12px;color:#56464D;overflow-wrap:anywhere;}
.empty {background:#F7ECEF;padding:16px;border-radius:14px;color:#896675;}
.weekwrap {overflow-x:auto;}
.weekgrid {display:grid;grid-template-columns:65px repeat(7,minmax(105px,1fr));min-width:800px;border:1px solid #E9DDE1;border-radius:12px;overflow:hidden;background:#fff;}
.weekcell {min-height:48px;border-bottom:1px solid #EEE5E2;border-right:1px solid #EEE5E2;padding:5px;font-size:11px;color:#65525A;}
.weekhead {background:#F4DCE4;font-weight:600;}
.weekline {height:48px;border-bottom:1px solid #EEE5E2;box-sizing:border-box;}
.timeevent {position:absolute;border-radius:7px;padding:5px;box-sizing:border-box;overflow:hidden;font-size:11px;color:#56464D;border:1px solid #ffffff;}
.monthslots {height:112px;overflow:hidden;}
</style>''', unsafe_allow_html=True)

def esc(value):
    return html.escape(str(value or ""))

def render(value):
    st.markdown(value, unsafe_allow_html=True)

def refresh(message):
    st.session_state.flash = message
    st.rerun()

def day_of(task):
    return date.fromisoformat(task["date"])

def fmt(value):
    return time.fromisoformat(value).strftime("%I:%M %p").lstrip("0") if value else ""

def timing(task):
    if task.get("all_day") or not task.get("start_time"):
        return "All day"
    return fmt(task["start_time"]) + (" – " + fmt(task["end_time"]) if task.get("end_time") else "")

def task_start(task):
    return datetime.combine(day_of(task), time.fromisoformat(task.get("start_time") or "09:00"), TZ)

def reminder_time(task):
    value = task.get("reminder_at")
    if not value:
        return None
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt.replace(tzinfo=TZ) if dt.tzinfo is None else dt.astimezone(TZ)

def add_month(d, n):
    y, m = divmod(d.year * 12 + d.month - 1 + n, 12)
    return date(y, m+1, min(d.day, calendar.monthrange(y, m+1)[1]))

for k,v in {"page":"Home", "selected":today, "month":today.replace(day=1), "editor":False,"edit_id":None,"edit_category":"School","editor_version":0,"flash":""}.items():
    if k not in st.session_state:
        st.session_state[k] = v

def open_editor(task_id=None, category="School", day=None):
    st.session_state.editor = True
    st.session_state.edit_id = task_id
    st.session_state.edit_category = category
    st.session_state.editor_version += 1
    if day is not None:
        st.session_state.selected = day

def close_editor():
    st.session_state.editor = False
    st.session_state.edit_id = None

def move_month(n):
    st.session_state.month = add_month(st.session_state.month,n)

def select_day(d):
    st.session_state.selected = d
    st.session_state.month = d.replace(day=1)
    for k in ("calendar_date_Week","calendar_date_Day"):
        st.session_state.pop(k,None)

def move_week(n):
    select_day(st.session_state.selected+timedelta(weeks=n))

def write_rows(table, rows):
    db.table(table).upsert(rows).execute()

with st.sidebar:
    render('<div class="brand">✿ Bloom Planner</div>')
    st.caption("Your little corner of organization.")
    st.divider()
    page = st.radio("MY PLANNER", PAGES, key="page")
    st.button("＋ New plan", on_click=open_editor, args=(None,page if page in COLORS else "School",today), use_container_width=True)
    st.divider()
    render('<div class="hero" style="padding:18px;text-align:center;font-style:italic;color:#896675">A little progress each day adds up to lovely things. ♡</div>')
    st.caption("Database connected · Version 4.1")

if st.session_state.flash:
    st.success(st.session_state.flash)
    st.session_state.flash = ""

# Task editor. All-day commitments do not block timed events; timed overlaps are checked.
if st.session_state.editor:
    old = next((t for t in tasks if t["id"] == st.session_state.edit_id),None)
    if st.session_state.edit_id and old is None:
        close_editor()
        refresh("That plan no longer exists.")
    base = old or {}
    st.header("Edit your plan" if old else "✿ Create a new plan")
    with st.form("editor_"+str(st.session_state.editor_version)):
        title = st.text_input("Name of your plan",value=base.get("title") or "",max_chars=200)
        a,b = st.columns(2)
        names = list(COLORS)
        cat = base.get("category",st.session_state.edit_category)
        category = a.selectbox("Category",names,index=names.index(cat) if cat in names else 0)
        day = a.date_input("Date",value=day_of(old) if old else st.session_state.selected)
        all_day = a.checkbox("All-day plan",value=bool(base.get("all_day")))
        start = a.time_input("Start time (ignored for all-day plans)",value=time.fromisoformat(base.get("start_time") or "09:00"))
        end = a.time_input("End time (ignored for all-day plans)",value=time.fromisoformat(base.get("end_time") or "10:00"))
        priority = b.selectbox("Priority",PRIORITIES,index=PRIORITIES.index(base.get("priority")) if base.get("priority") in PRIORITIES else 1)
        kind = b.selectbox("Type",TYPES,index=TYPES.index(base.get("type")) if base.get("type") in TYPES else 0)
        course_names = list(dict.fromkeys([""]+[c["name"] for c in courses]+[base.get("course") or ""]))
        selected_course = b.selectbox("Saved course (optional)",course_names,index=course_names.index(base.get("course") or ""))
        course_text = b.text_input("Or type a course name",value="")
        minutes = b.number_input("Minutes spent",min_value=0,max_value=100000,step=15,value=int(base.get("minutes") or 0))
        notes = st.text_area("Notes",value=base.get("notes") or "",max_chars=10000)
        previous_reminder = reminder_time(old) if old else None
        enabled = st.checkbox("Set a reminder",value=previous_reminder is not None)
        default_lead = max(0,int((task_start(old)-previous_reminder).total_seconds()//60)) if previous_reminder else 30
        lead = st.number_input("Minutes before start (all-day reminder uses 9 AM)",min_value=0,max_value=525600,value=min(default_lead,525600),step=15)
        if old:
            repeat = base.get("recurrence") or "None"
            count = 1
            st.caption("Editing one occurrence only.")
        else:
            repeat = st.selectbox("Repeat",REPEATS)
            count = st.number_input("Occurrences including the first",min_value=1,max_value=100,value=4)
        overlap = st.checkbox("Allow overlapping timed commitments")
        a,b = st.columns(2)
        save = a.form_submit_button("♡ Save my plan")
        cancel = b.form_submit_button("Cancel")
    if cancel:
        close_editor(); st.rerun()
    if save:
        if not title.strip() or (not all_day and end<=start):
            st.error("Enter a title and make sure the end time is after the start time.")
        else:
            records=[]
            for i in range(int(count) if repeat!="None" and not old else 1):
                d=day+timedelta(days=i) if repeat=="Daily" else day+timedelta(weeks=i) if repeat=="Weekly" else add_month(day,i) if repeat=="Monthly" else day
                start_dt=datetime.combine(d,time(9) if all_day else start,TZ)
                records.append(dict(id=old["id"] if old else str(uuid.uuid4()), title=title.strip(),category=category,date=d.isoformat(),all_day=all_day,start_time=None if all_day else start.isoformat(),end_time=None if all_day else end.isoformat(),priority=priority,type=kind,course=course_text.strip() or selected_course,notes=notes,minutes=int(minutes),completed=bool(base.get("completed")),recurrence=repeat,reminder_at=(start_dt-timedelta(minutes=int(lead))).isoformat() if enabled else None))
            conflicts=set()
            for r in records:
                if r["all_day"]: continue
                for t in tasks:
                    if t["id"]==r["id"] or t.get("completed") or t.get("all_day") or t["date"]!=r["date"] or not t.get("start_time") or not t.get("end_time"): continue
                    if start<time.fromisoformat(t["end_time"]) and end>time.fromisoformat(t["start_time"]): conflicts.add(t["title"])
            if conflicts and not overlap:
                st.warning("Overlaps with: "+", ".join(sorted(conflicts))+". Change the time or allow overlap.")
            else:
                try:
                    write_rows("planner_tasks",records)
                except Exception:
                    st.error("Could not save. Your existing data has not been deliberately removed.")
                else:
                    close_editor(); refresh(f"{len(records)} plan(s) saved. ♡")

def show_tasks(records,prefix):
    if not records:
        render('<div class="empty">Nothing planned here yet. ♡</div>'); return
    for t in records:
        key=prefix+t["id"]
        title=esc(t["title"])
        if t.get("completed"): title=f"<s>{title}</s>"
        color=COLORS.get(t["category"],"#EEE5E2")
        overdue=day_of(t)<today and not t.get("completed")
        with st.container(border=True):
            render(f'<div class="tasktitle">{title}</div><span class="pill" style="background:{color}">{esc(t["category"])}</span><span class="pill" style="background:#FFF1EB">{esc(t.get("priority"))}{" · Overdue" if overdue else ""}</span><div class="sub">{esc(t.get("type"))} · {day_of(t):%b %d, %Y} · {esc(timing(t))}</div><div class="sub">{esc(t.get("course"))}</div><div class="sub">{esc(t.get("notes")).replace(chr(10),"<br>")}</div>')
            a,b,c=st.columns(3)
            if a.button("Undo" if t.get("completed") else "✓ Complete",key=key+"done"):
                try: db.table("planner_tasks").update({"completed":not bool(t.get("completed"))}).eq("id",t["id"]).execute()
                except Exception: st.error("Could not update task.")
                else: refresh("Plan updated.")
            b.button("Edit",key=key+"edit",on_click=open_editor,args=(t["id"],t["category"],day_of(t)))
            if c.button("Delete",key=key+"delete"): st.session_state["delete_id"]=t["id"]
            if st.session_state.get("delete_id")==t["id"]:
                st.warning("Delete this occurrence permanently?")
                a,b=st.columns(2)
                if a.button("Confirm delete",key=key+"confirm"):
                    try: db.table("planner_tasks").delete().eq("id",t["id"]).execute()
                    except Exception: st.error("Could not delete task.")
                    else: st.session_state.pop("delete_id",None); refresh("Plan deleted.")
                if b.button("Cancel",key=key+"cancel"):
                    st.session_state.pop("delete_id",None); st.rerun()

def filtered(records,prefix):
    a,b=st.columns([2,1]); q=a.text_input("Search",key=prefix+"q").lower(); p=b.selectbox("Priority",["All"]+PRIORITIES,key=prefix+"p")
    return [t for t in records if (p=="All" or t.get("priority")==p) and q in " ".join(str(t.get(k) or "") for k in ["title","notes","course"]).lower()]

def for_day(d): return [t for t in tasks if day_of(t)==d]
def stat(label,value,color): render(f'<div class="stat" style="background:{color}"><b>{esc(label)}</b><strong>{esc(value)}</strong></div>')

def week_grid(first):
    days=[first+timedelta(days=i) for i in range(7)]
    def tag(t):
        return f'<div class="event" style="background:{COLORS.get(t["category"],"#EEE5E2")}">{esc(t["title"])}</div>'
    def minute(v):
        x=time.fromisoformat(v); return x.hour*60+x.minute+x.second/60
    def timed(d):
        return [t for t in for_day(d) if not t.get("all_day") and t.get("start_time") and t.get("end_time") and minute(t["end_time"])>minute(t["start_time"])]
    events=[t for d in days for t in timed(d)]
    lo=min([7]+[int(minute(t["start_time"])//60) for t in events]); hi=max([20]+[min(24,int((minute(t["end_time"])+59.999)//60)) for t in events])
    cells=['<div class="weekcell weekhead">Time</div>']+[f'<div class="weekcell weekhead" style="background:{"#E5EDD9" if d==today else "#F4DCE4"}">{d:%a %m/%d}</div>' for d in days]
    cells.append('<div class="weekcell">All day</div>')
    for d in days: cells.append('<div class="weekcell">'+''.join(tag(t) for t in for_day(d) if t.get("all_day") or not t.get("start_time"))+'</div>')
    cells.append('<div>'+''.join(f'<div class="weekline" style="padding:5px;font-size:11px">{h%12 or 12} {"AM" if h<12 else "PM"}</div>' for h in range(lo,hi))+'</div>')
    for d in days:
        plans=sorted(timed(d),key=lambda t:minute(t["start_time"]))
        lanes=[]; blocks=[]
        # Assign overlapping events to separate lanes, resetting after each group.
        group=[]; group_end=-1
        def flush(group):
            if not group: return []
            width=100/(1+max(x[1] for x in group))
            return [(t,lane,width) for t,lane in group]
        for t in plans:
            start=minute(t["start_time"]); end=minute(t["end_time"])
            if start>=group_end:
                blocks.extend(flush(group)); group=[]; lanes=[]; group_end=-1
            lane=next((i for i,v in enumerate(lanes) if v<=start),len(lanes))
            if lane==len(lanes): lanes.append(end)
            else: lanes[lane]=end
            group.append((t,lane)); group_end=max(group_end,end)
        blocks.extend(flush(group))
        content='<div style="position:relative;border-right:1px solid #EEE5E2;">'+('<div class="weekline"></div>'*(hi-lo))
        for t,lane,width in blocks:
            top=(minute(t["start_time"])-lo*60)*.8; height=(minute(t["end_time"])-minute(t["start_time"]))* .8
            content+=f'<div class="timeevent" title="{esc(t["title"]+" · "+timing(t))}" style="top:{top}px;height:{height}px;left:{lane*width}%;width:{width}%;background:{COLORS.get(t["category"],"#EEE5E2")}"><b>{esc(t["title"])}</b><br>{esc(timing(t))}</div>'
        cells.append(content+'</div>')
    render('<div class="weekwrap"><div class="weekgrid">'+''.join(cells)+'</div></div>')

# iCalendar export. UTC timed events; DATE values for all-day events.
def ics_escape(s): return str(s or "").replace("\\","\\\\").replace("\r\n","\\n").replace("\n","\\n").replace("\r","\\n").replace(";","\\;").replace(",","\\,")
def utcstamp(dt): return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
def fold(line):
    parts=[]; current=""; limit=75
    for ch in line:
        if len((current+ch).encode("utf-8"))>limit:
            parts.append(current); current=" "+ch
        else: current+=ch
    return "\r\n".join(parts+[current])
def calendar_export(records):
    lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Bloom Planner//EN","CALSCALE:GREGORIAN"]
    for t in records:
        lines.extend(["BEGIN:VEVENT","UID:"+t["id"]+"@bloom-planner","DTSTAMP:"+utcstamp(now),"SUMMARY:"+ics_escape(t["title"]),"DESCRIPTION:"+ics_escape(t.get("notes")),"CATEGORIES:"+ics_escape(t["category"])])
        if t.get("all_day") or not t.get("start_time"):
            lines.extend(["DTSTART;VALUE=DATE:"+day_of(t).strftime("%Y%m%d"),"DTEND;VALUE=DATE:"+(day_of(t)+timedelta(days=1)).strftime("%Y%m%d")])
        else:
            start_dt=task_start(t); end_dt=datetime.combine(day_of(t),time.fromisoformat(t["end_time"]),TZ) if t.get("end_time") else start_dt+timedelta(hours=1)
            lines.extend(["DTSTART:"+utcstamp(start_dt),"DTEND:"+utcstamp(end_dt)])
        rem=reminder_time(t)
        if rem: lines.extend(["BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:"+ics_escape(t["title"]),"TRIGGER;VALUE=DATE-TIME:"+utcstamp(rem),"END:VALARM"])
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(x) for x in lines)+"\r\n"

pending=[t for t in tasks if not t.get("completed")]
upcoming=[t for t in pending if today<day_of(t)<=today+timedelta(days=7)]
overdue=[t for t in pending if day_of(t)<today]
active_reminders=[t for t in pending if reminder_time(t) and reminder_time(t)<=now and day_of(t)>=today]
if active_reminders: st.warning(f"{len(active_reminders)} scheduled reminder(s) are due. See Reminders.")

if page=="Home":
    name=settings[0].get("planner_name") if settings else "Lovely"
    render(f'<div class="hero"><div class="eyebrow">YOUR PERSONAL PLANNER</div><div class="hero-title">Hello, {esc(name or "Lovely")}! ✿</div><div class="sub">{today:%A, %B %d, %Y}</div><div class="sub">Organize your life. Grow at your own pace.</div></div>')
    todays=for_day(today); completed=sum(bool(t.get("completed")) for t in todays)
    for col,label,value,color in zip(st.columns(4),["Today","Upcoming","Completed","Overdue"],[len(todays),len(upcoming),completed,len(overdue)],list(COLORS.values())[:3]+[COLORS["Wellness"]]):
        with col: stat(label,value,color)
    a,b=st.columns([2,1])
    with a:
        st.header("Today's agenda"); st.button("+ Add to today",on_click=open_editor,args=(None,"School",today)); show_tasks(filtered(todays,"home"),"home")
    with b:
        st.header("Daily progress"); st.progress(completed/len(todays) if todays else 0); st.caption(f"{completed} of {len(todays)} plans completed")
        st.header("Coming up")
        for t in upcoming[:5]: st.write(t["title"]); st.caption(f"{day_of(t):%b %d} · {t['category']}")
        if not upcoming: st.caption("Your next few days look clear.")
    st.header("Your week"); week_grid(today-timedelta(days=today.weekday()))
elif page=="Calendar":
    st.title("Your calendar")
    view=st.radio("View",["Month","Week","Day"],horizontal=True)
    st.button("Today",on_click=select_day,args=(today,))
    render(''.join(f'<span class="pill" style="background:{v}">{esc(k)}</span>' for k,v in COLORS.items()))
    if view=="Month":
        m=st.session_state.month; a,b,c=st.columns([1,5,1]); a.button("←",on_click=move_month,args=(-1,)); b.subheader(m.strftime("%B %Y")); c.button("→",on_click=move_month,args=(1,))
        for col,label in zip(st.columns(7),["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]): col.caption(label)
        for week in calendar.monthcalendar(m.year,m.month):
            for col,n in zip(st.columns(7),week):
                if not n: continue
                d=date(m.year,m.month,n)
                with col:
                    with st.container(border=True):
                        st.button(str(n)+(" ♡" if d==today else "")+(" •" if d==st.session_state.selected else ""),key="cal"+d.isoformat(),on_click=select_day,args=(d,),use_container_width=True)
                        slots=''.join(f'<div class="event" style="background:{COLORS.get(t["category"],"#EEE5E2")};white-space:nowrap;overflow:hidden;text-overflow:ellipsis" title="{esc(t["title"])}">{esc("All day" if t.get("all_day") else fmt(t.get("start_time")))} {esc(t["title"])}</div>' for t in for_day(d)[:3])
                        if len(for_day(d))>3: slots+=f'<small>+{len(for_day(d))-3} more</small>'
                        render('<div class="monthslots">'+slots+'</div>')
        selected=st.session_state.selected
    else:
        if view=="Week":
            a,b=st.columns(2); a.button("Previous week",on_click=move_week,args=(-1,)); b.button("Next week",on_click=move_week,args=(1,))
        selected=st.date_input("Choose a date",value=st.session_state.selected,key="calendar_date_"+view)
        st.session_state.selected=selected
        if view=="Week": week_grid(selected-timedelta(days=selected.weekday()))
    st.subheader(selected.strftime("%A, %B %d, %Y")); st.button("+ Add to this date",on_click=open_editor,args=(None,"School",selected)); show_tasks(for_day(selected),"calendar")
    st.download_button("Export calendar (.ics)",calendar_export(pending),"bloom_calendar.ics","text/calendar")
elif page in COLORS:
    st.title("✿ "+page); records=[t for t in tasks if t["category"]==page]; a,b,c=st.columns(3); a.metric("Plans",len(records)); b.metric("Remaining",sum(not t.get("completed") for t in records)); c.metric("Completed",sum(bool(t.get("completed")) for t in records)); st.button("+ Add plan",on_click=open_editor,args=(None,page,today))
    if page=="School":
        tabs=st.tabs(["All","Assignments","Exams","Classes"])
        for tab,kind in zip(tabs,[None,"Assignment","Exam","Class"]):
            with tab: show_tasks(filtered([t for t in records if kind is None or t.get("type")==kind],str(kind)),"school"+str(kind))
    else: show_tasks(filtered(records,"category"),"category")
elif page=="Academic Center":
    st.title("Academic center")
    t1,t2,t3,t4=st.tabs(["Courses & grades","GPA calculator","Upcoming deadlines","Final exam calculator"])
    with t1:
        with st.expander("+ Add a course"):
            with st.form("course_new"):
                name=st.text_input("Course name",max_chars=150); credits=st.number_input("Credits",min_value=0.5,max_value=30.0,value=3.0,step=0.5); instructor=st.text_input("Instructor (optional)"); submitted=st.form_submit_button("Save course")
            if submitted:
                if not name.strip(): st.error("Enter a course name.")
                else:
                    try: db.table("planner_courses").insert(dict(name=name.strip(),credits=credits,instructor=instructor)).execute()
                    except Exception: st.error("Could not save course. Check for a duplicate name.")
                    else: refresh("Course saved.")
        if not courses: st.info("Add your first course to start tracking grades.")
        else:
            course=st.selectbox("Course",courses,format_func=lambda c:c["name"]); cid=course["id"]; records=[g for g in grades if g["course_id"]==cid]
            st.caption(f"{course['credits']} credits · {course.get('instructor') or 'No instructor added'}")
            with st.form("course_edit_"+cid):
                credits=st.number_input("Course credits",0.5,30.0,float(course["credits"]),0.5); instructor=st.text_input("Instructor",value=course.get("instructor") or ""); update=st.form_submit_button("Update course details")
            if update:
                try: db.table("planner_courses").update(dict(credits=credits,instructor=instructor)).eq("id",cid).execute()
                except Exception: st.error("Could not update course.")
                else: refresh("Course updated.")
            groups=[g for g in grading_groups if g["course_id"]==cid]
            with st.expander("Syllabus grading categories"):
                st.caption("Enter each category's percentage weight. Within a category, scores are combined by points.")
                with st.form("group_add_"+cid):
                    gn=st.text_input("Category name"); gw=st.number_input("Weight (%)",0.01,100.0,20.0); gs=st.form_submit_button("Add category")
                if gs:
                    if not gn.strip(): st.error("Enter a category name.")
                    else:
                        try: db.table("planner_grade_categories").insert(dict(course_id=cid,name=gn.strip(),weight=gw)).execute()
                        except Exception: st.error("Could not save category. Check for duplicates.")
                        else: refresh("Category saved.")
                for g in groups:
                    with st.form("group_"+g["id"]):
                        w=st.number_input(g["name"]+" weight (%)",0.01,100.0,float(g["weight"])); save_group=st.form_submit_button("Update weight")
                    if save_group:
                        try: db.table("planner_grade_categories").update({"weight":w}).eq("id",g["id"]).execute()
                        except Exception: st.error("Could not update weight.")
                        else: refresh("Weight updated.")
                st.caption(f"Total syllabus weight: {sum(float(g['weight']) for g in groups):g}% (should equal 100%).")
            method=st.radio("Grade calculation",["Points-based","Weighted assessments","Syllabus categories"],horizontal=True,key="method_"+cid)
            if records:
                if method=="Points-based": pct=100*sum(float(g["earned"]) for g in records)/sum(float(g["possible"]) for g in records)
                elif method=="Weighted assessments": pct=100*sum(float(g["weight"])*float(g["earned"])/float(g["possible"]) for g in records)/sum(float(g["weight"]) for g in records)
                else:
                    weighted=[]
                    for group in groups:
                        rows=[g for g in records if g.get("category_id")==group["id"]]
                        if rows:
                            avg=sum(float(g["earned"]) for g in rows)/sum(float(g["possible"]) for g in rows)
                            weighted.append((avg,float(group["weight"])))
                            st.caption(f"{group['name']}: {avg:.2%} · weight {group['weight']}%")
                    pct=100*sum(a*w for a,w in weighted)/sum(w for a,w in weighted) if weighted else None
                    if any(not g.get("category_id") for g in records): st.warning("Uncategorized assessments are excluded. Edit them to assign a syllabus category.")
                st.metric("Current grade (graded work only)",f"{pct:.2f}%" if pct is not None else "—")
            st.caption("Weighted modes normalize graded work only; ungraded categories are not treated as zero.")
            editing=st.selectbox("Assessment to add or edit",[None]+records,format_func=lambda g:g["title"] if g else "New assessment",key="grade_edit_"+cid)
            with st.form("grade_form_"+(editing["id"] if editing else cid)):
                title=st.text_input("Assessment",value=editing["title"] if editing else ""); a,b,c=st.columns(3); earned=a.number_input("Points earned",min_value=0.0,value=float(editing["earned"]) if editing else 0.0); possible=b.number_input("Points possible",min_value=0.01,value=float(editing["possible"]) if editing else 100.0); weight=c.number_input("Relative weight",min_value=0.01,value=float(editing["weight"]) if editing else 1.0)
                group_ids=[None]+[g["id"] for g in groups]; group_names={g["id"]:g["name"] for g in groups}; old_group=editing.get("category_id") if editing else None
                group_id=st.selectbox("Syllabus category",group_ids,index=group_ids.index(old_group) if old_group in group_ids else 0,format_func=lambda x:group_names.get(x,"Uncategorized")); save=st.form_submit_button("Save assessment")
            if save:
                if not title.strip(): st.error("Enter an assessment name.")
                else:
                    try: write_rows("planner_grades",dict(id=editing["id"] if editing else str(uuid.uuid4()),course_id=cid,title=title.strip(),earned=earned,possible=possible,weight=weight,category_id=group_id))
                    except Exception: st.error("Could not save assessment.")
                    else: refresh("Assessment saved.")
            for g in records:
                a,b=st.columns([4,1]); a.write(f"{g['title']} · {g['earned']}/{g['possible']} · weight {g['weight']}")
                if b.button("Delete",key="grade_delete_"+g["id"]): st.session_state["grade_delete"]=g["id"]
                if st.session_state.get("grade_delete")==g["id"]:
                    if st.button("Confirm assessment deletion",key="grade_confirm_"+g["id"]):
                        try: db.table("planner_grades").delete().eq("id",g["id"]).execute()
                        except Exception: st.error("Could not delete assessment.")
                        else: st.session_state.pop("grade_delete",None); refresh("Assessment deleted.")
            st.subheader("Course schedule"); show_tasks([t for t in tasks if t.get("course")==course["name"]],"course")
    with t2:
        st.caption("Enter official or estimated grade points on a 0–4 scale. No automatic conversion from percentages is assumed.")
        if courses:
            with st.form("gpa"):
                values=[]
                for c in courses:
                    a,b=st.columns([2,1]); a.write(f"{c['name']} · {c['credits']} credits"); opts=["Not graded"]+[f"{i/2:.1f}" for i in range(9)]; existing=c.get("grade_points"); default=f"{float(existing):.1f}" if existing is not None else "Not graded"; choice=b.selectbox("Grade points",opts,index=opts.index(default) if default in opts else 0,key="gp"+c["id"],label_visibility="collapsed"); values.append((c,None if choice=="Not graded" else float(choice)))
                saved=st.form_submit_button("Save GPA grades")
            used=[(c,g) for c,g in values if g is not None]; total=sum(float(c["credits"]) for c,g in used)
            st.metric("Credit-weighted GPA",f"{sum(float(c['credits'])*g for c,g in used)/total:.2f}" if total else "—")
            if saved:
                try:
                    for c,g in values: db.table("planner_courses").update({"grade_points":g}).eq("id",c["id"]).execute()
                except Exception: st.error("Some grade points may not have saved. Reload and verify.")
                else: refresh("GPA grades saved.")
        else: st.info("Add courses first.")
    with t4:
        st.subheader("What do I need on my final?")
        st.caption("Assumes your current grade covers all coursework other than the final exam.")
        current=st.number_input("Current grade (%)",0.0,200.0,85.0)
        weight=st.number_input("Final exam weight (%)",0.01,100.0,25.0)
        target=st.number_input("Target course grade (%)",0.0,100.0,90.0)
        required=(target-current*(1-weight/100))/(weight/100)
        st.metric("Required final exam score",f"{max(0,required):.2f}%")
        if required>100: st.warning("Target exceeds the result possible with a 100% final exam score, absent extra credit.")
        elif required<=0: st.success("Your target is already secured under these assumptions.")
    with t3:
        deadlines=[t for t in pending if t["category"]=="School" and t.get("type") in ["Assignment","Exam"]]
        for t in deadlines: st.caption(f"{t['title']} · {(day_of(t)-today).days} day(s) until deadline")
        show_tasks(deadlines,"academic")
elif page=="To-Do List":
    st.title("Your to-do list"); status=st.radio("Show",["Incomplete","Completed","All"],horizontal=True); show_tasks(filtered([t for t in tasks if status=="All" or bool(t.get("completed"))==(status=="Completed")],"todo"),"todo")
elif page=="Reminders":
    st.title("Reminders & deadlines")
    st.caption("In-app reminders appear when the website runs or refreshes. Export to your calendar for external alerts; the calendar app controls notification delivery.")
    for title,records in [("Scheduled reminders due",active_reminders),("Overdue",overdue),("Due today",[t for t in pending if day_of(t)==today]),("Next seven days",upcoming)]:
        st.header(title); show_tasks(records,"rem"+title)
    st.download_button("Export plans with reminders (.ics)",calendar_export(pending),"bloom_reminders.ics","text/calendar")
elif page=="Analytics":
    st.title("Your life in numbers"); a,b,c=st.columns(3); a.metric("Total plans",len(tasks)); b.metric("Completion",f"{(len(tasks)-len(pending))/len(tasks):.0%}" if tasks else "0%"); c.metric("Hours tracked",round(sum(t.get("minutes") or 0 for t in tasks)/60,2))
    data=pd.DataFrame([{"Category":k,"Plans":sum(t["category"]==k for t in tasks),"Hours":sum(t.get("minutes") or 0 for t in tasks if t["category"]==k)/60} for k in COLORS]); st.header("Plans by category"); st.bar_chart(data,x="Category",y="Plans",color="#C995A9"); st.header("Tracked hours"); st.bar_chart(data,x="Category",y="Hours",color="#A9B99A")
    st.header("Four-week workload"); first=today-timedelta(days=today.weekday()); weekly=[]
    for i in range(-3,1):
        d=first+timedelta(weeks=i); r=[t for t in tasks if d<=day_of(t)<d+timedelta(days=7)]; weekly.append({"Week":d.isoformat(),"Plans":len(r),"Completed":sum(bool(t.get("completed")) for t in r)})
    st.bar_chart(pd.DataFrame(weekly),x="Week",y=["Plans","Completed"])
elif page=="Settings":
    st.title("Make it yours"); name=st.text_input("What should Bloom call you?",value=(settings[0].get("planner_name") or "Lovely") if settings else "Lovely")
    if st.button("Save preferences"):
        try: write_rows("planner_settings",{"id":1,"planner_name":name.strip() or "Lovely","updated_at":now.isoformat()})
        except Exception: st.error("Could not save preferences.")
        else: refresh("Preferences saved.")
    st.header("Category colors")
    for k,v in COLORS.items(): render(f'<div class="event" style="background:{v};padding:14px">{esc(k)}</div>')
    st.header("Backups & exports")
    for label,records in [("Tasks",tasks),("Courses",courses),("Grades",grades),("Grade categories",grading_groups)]: st.download_button(f"Download {label.lower()} CSV",pd.DataFrame(records).to_csv(index=False),f"bloom_{label.lower()}.csv","text/csv")
    st.download_button("Download calendar (.ics)",calendar_export(pending),"bloom_calendar.ics","text/calendar")
    st.caption("Keep this single-user app private. CSV files are exports, not automatic restore files.")
st.divider(); st.caption("✿ Bloom Planner · Made for a beautifully organized life ♡")
