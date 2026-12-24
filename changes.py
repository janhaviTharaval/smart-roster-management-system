from calendar import monthrange
from datetime import date

import streamlit as st
from scheduler import generate_roster

def show_leave_form(db, load):
    y, m, data, roster, gaps = st.session_state.result
    st.subheader("Add or cancel leave")

    emp = st.selectbox("Who", sorted(data["employees"], key=lambda e: e["id"]),
                       format_func=lambda e: e["name"])
    day = st.date_input("Date", value=date(y, m, 1), min_value=date(y, m, 1),
                        max_value=date(y, m, monthrange(y, m)[1]), key=f"d{y}{m}")
    kind = st.selectbox("Type", ["leave", "comp_off"])

    left, right = st.columns(2)
    add = left.button("Add leave")
    cancel = right.button("Cancel leave")

    if add or cancel:
        today = day.isoformat()
        if add:
            db.table("leaves").upsert(
                {"employee_id": emp["id"], "leave_date": today, "leave_type": kind},
                on_conflict="employee_id,leave_date").execute()
        else:
            db.table("leaves").delete().eq("employee_id", emp["id"]) \
                .eq("leave_date", today).execute()

        new_data = {**data, "leaves": load("leaves")}
        new_roster, new_gaps = generate_roster(y, m, **new_data)

        def jobs(rows):
            return {(r["brand"], r["process"]) for r in rows
                    if r["date"] == today and r["employee"] == emp["name"]}

        impact = []
        for brand, process in sorted(jobs(roster) | jobs(new_roster)):
            people = [r["employee"] for r in new_roster
                      if (r["date"], r["brand"], r["process"]) == (today, brand, process)]
            gap = next((g for g in new_gaps
                        if (g["date"], g["brand"], g["process"]) == (today, brand, process)), None)
            impact.append({
                "brand": brand, "process": process,
                "now covered by": ", ".join(people) or "NO ONE",
                "status": "GAP" if gap else "Covered",
                "suggestion": gap["free but needs training"] if gap else ""})

        st.session_state.result = (y, m, new_data, new_roster, new_gaps)
        st.session_state.impact = (emp["name"], today, len(gaps), len(new_gaps), impact)
        st.rerun()

    if "impact" in st.session_state:
        who, when, before, after, impact = st.session_state.impact
        st.info(f"Last change: {who} on {when}. Gaps: {before} → {after}")
        if impact:
            st.dataframe(impact, hide_index=True)
        else:
            st.write("No assigned work was affected.")