from calendar import monthrange
from datetime import date

import streamlit as st
from scheduler import generate_roster

def show_edit(db, load):
    y, m, data, roster, gaps = st.session_state.result
    st.subheader("Edit the roster manually")
    if "edit_msg" in st.session_state:
        st.info(st.session_state.edit_msg)

    day = st.date_input("Work date", value=date(y, m, 1), min_value=date(y, m, 1),
                        max_value=date(y, m, monthrange(y, m)[1]), key=f"e{y}{m}")
    brands = {b["id"]: b["name"] for b in data["brands"]}
    p = st.selectbox("Job", data["processes"],
                     format_func=lambda x: f'{brands[x["brand_id"]]} {x["name"]}')
    e = st.selectbox("Person", sorted(data["employees"], key=lambda x: x["id"]),
                     format_func=lambda x: x["name"], key="edit_emp")
    action = st.radio("Action", ["add", "remove", "undo my edit"], horizontal=True)

    if not st.button("Apply change"):
        return

    today, weekday = day.isoformat(), day.strftime("%a")
    errors, warnings = [], []
    if action == "add":
        holiday = any(h["holiday_date"] == today for h in data["holidays"])
        if weekday not in p["operating_days"] or (holiday and p["off_on_holidays"]):
            errors.append("this job does not run that day")
        if any(l["employee_id"] == e["id"] and l["leave_date"] == today
               for l in data["leaves"]):
            errors.append(f'{e["name"]} is on leave')
        others = {r["brand"] for r in roster
                  if r["date"] == today and r["employee"] == e["name"]}
        others.discard(brands[p["brand_id"]])
        if len(others) >= e["max_brands_per_day"]:
            errors.append("brand limit reached")
        if e["weekly_off"] == weekday:
            warnings.append("this is their weekly off")
        if not any(a["employee_id"] == e["id"] and a["process_id"] == p["id"]
                   for a in data["assignments"]):
            warnings.append("not trained for this job")

    if errors:
        st.error("Not saved: " + ", ".join(errors))
        return

    match = {"work_date": today, "process_id": p["id"], "employee_id": e["id"]}
    if action == "undo my edit":
        db.table("overrides").delete().match(match).execute()
    else:
        db.table("overrides").upsert(
            {**match, "action": action},
            on_conflict="work_date,process_id,employee_id").execute()

    new = {**data, "overrides": load("overrides")}
    r, g = generate_roster(y, m, **new)
    st.session_state.result = (y, m, new, r, g)
    note = f" Warning: {', '.join(warnings)}." if warnings else ""
    st.session_state.edit_msg = f"Saved. Gaps: {len(gaps)} → {len(g)}.{note}"
    st.rerun()