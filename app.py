from calendar import monthrange
from datetime import date

import streamlit as st
from supabase import create_client

from scheduler import generate_roster
from views import show_views
from changes import show_leave_form
from manage import show_manage
from edit import show_edit

st.set_page_config(page_title="Smart Roster", layout="wide")
db = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

def load(table):
    return db.table(table).select("*").execute().data

st.title("Smart Roster Management System")
password = st.sidebar.text_input("Password", type="password")
if password != st.secrets["APP_PASSWORD"]:
    if password:
        st.error("Wrong password. Please try again.")
    else:
        st.info("Enter the password in the sidebar to continue.")
    st.stop()

st.sidebar.title("Smart Roster")
page = st.sidebar.radio("Menu", ["Roster", "Coverage gaps", "Leave",
                                 "Edit roster", "Manage data"])
year = st.sidebar.number_input("Year", 2026, 2030, 2027)
month = st.sidebar.number_input("Month", 1, 12, 1)
clicked = st.sidebar.button("Generate Roster", type="primary")

if clicked:
    tables = ["employees", "brands", "processes", "assignments",
              "leaves", "holidays", "overrides"]
    data = {t: load(t) for t in tables}
    roster, gaps = generate_roster(year, month, **data)
    st.session_state.result = (year, month, data, roster, gaps)

if "result" not in st.session_state:
    st.info("Choose a month and click Generate Roster.")
    st.stop()
    
y, m, data, roster, gaps = st.session_state.result
st.caption(f"Showing {m}/{y} · Coverage gaps: {len(gaps)}")

if page == "Roster":
    work = {}
    for r in roster:
        work.setdefault((r["employee"], r["date"]), set()).add(r["brand"])
    leave_set = {(l["employee_id"], l["leave_date"]) for l in data["leaves"]}

    grid = []
    for e in sorted(data["employees"], key=lambda e: e["id"]):
        row = {"Employee": e["name"]}
        for n in range(1, monthrange(y, m)[1] + 1):
            d = date(y, m, n)
            if (e["name"], d.isoformat()) in work:
                value = ", ".join(sorted(work[(e["name"], d.isoformat())]))
            elif (e["id"], d.isoformat()) in leave_set:
                value = "Leave"
            elif e["weekly_off"] == d.strftime("%a"):
                value = "Off"
            else:
                value = "-"
            row[d.strftime("%d %a")] = value
        grid.append(row)

    show_views(data, load("pods"), roster, gaps, grid, f"{y}-{m:02d}")

elif page == "Coverage gaps":
    if gaps:
        st.dataframe(gaps, hide_index=True)
    else:
        st.success("Every required job is covered.")

    owed = [r for r in roster if r["role"].startswith("Off day")]
    st.subheader(f"Worked on weekly off: {len(owed)}")
    st.dataframe(owed, hide_index=True)

    pref = {e["name"]: e["preferred_off"] for e in data["employees"]}
    broken = [r for r in roster if pref[r["employee"]] == r["day"]]
    st.subheader(f"Preferred off not met: {len(broken)}")
    st.dataframe(broken, hide_index=True)

elif page == "Leave":
    show_leave_form(db, load)

elif page == "Edit roster":
    show_edit(db, load)

else:
    show_manage(db, load)