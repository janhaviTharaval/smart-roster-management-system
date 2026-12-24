import streamlit as st
from scheduler import generate_roster

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
TABLES = ["employees", "brands", "processes", "assignments",
          "leaves", "holidays", "overrides"]

def by_id(rows):
    return sorted(rows, key=lambda r: r["id"])

def show_manage(db, load):
    y, m, data, roster, gaps = st.session_state.result
    brands = {b["id"]: b["name"] for b in data["brands"]}

    def refresh(before=len(gaps)):
        new = {t: load(t) for t in TABLES}
        r, g = generate_roster(y, m, **new)
        st.session_state.result = (y, m, new, r, g)
        st.session_state.pop("impact", None)
        st.session_state.msg = f"Saved. Gaps: {before} → {len(g)}"
        st.rerun()

    st.subheader("Manage data")
    if "msg" in st.session_state:
        st.success(st.session_state.msg)
    t1, t2, t3, t4, t5 = st.tabs(["Assignments", "Employees",
                                  "Brands & processes", "Holidays", "Pods"])

    with t1:
        e = st.selectbox("Employee", by_id(data["employees"]),
                         format_func=lambda x: x["name"], key="a_emp")
        b = st.selectbox("Brand", by_id(data["brands"]),
                         format_func=lambda x: x["name"], key="a_brand")
        procs = st.multiselect("Processes",
                               [p for p in data["processes"] if p["brand_id"] == b["id"]],
                               format_func=lambda x: x["name"])
        role = st.radio("Role", ["Backup", "Main"], horizontal=True)
        if st.button("Save assignment") and procs:
            db.table("assignments").upsert(
                [{"employee_id": e["id"], "process_id": p["id"],
                  "is_backup": role == "Backup"} for p in procs],
                on_conflict="employee_id,process_id").execute()
            refresh()
        if st.button("Remove assignment") and procs:
            db.table("assignments").delete().eq("employee_id", e["id"]) \
                .in_("process_id", [p["id"] for p in procs]).execute()
            refresh()

    with t2:
        pods = by_id(load("pods"))
        e = st.selectbox("Employee", [None] + by_id(data["employees"]),
                         format_func=lambda x: x["name"] if x else "+ New employee")
        k = e["id"] if e else 0
        name = st.text_input("Name", e["name"] if e else "", key=f"n{k}")
        pod = st.selectbox("Pod", pods, format_func=lambda x: x["name"], key=f"p{k}",
                           index=[p["id"] for p in pods].index(e["pod_id"]) if e else 0)
        off = st.selectbox("Weekly off", DAYS, key=f"w{k}",
                           index=DAYS.index(e["weekly_off"]) if e else 6)
        limit = st.number_input("Max brands per day", 1, 5,
                                e["max_brands_per_day"] if e else 2, key=f"l{k}")
        if st.button("Save employee") and name.strip():
            row = {"name": name.strip(), "pod_id": pod["id"],
                   "weekly_off": off, "max_brands_per_day": limit}
            if e:
                db.table("employees").update(row).eq("id", e["id"]).execute()
            else:
                db.table("employees").insert(row).execute()
            refresh()
        if e and st.checkbox("Confirm delete", key=f"c{k}") and st.button("Delete employee"):
            db.table("employees").delete().eq("id", e["id"]).execute()
            refresh()

    with t3:
        new_brand = st.text_input("New brand name")
        if st.button("Add brand") and new_brand.strip():
            db.table("brands").upsert({"name": new_brand.strip()},
                                      on_conflict="name").execute()
            refresh()

        b = st.selectbox("Brand", by_id(data["brands"]),
                         format_func=lambda x: x["name"], key="p_brand")
        pname = st.selectbox("Process", ["CS", "ACC", "NDR", "Retention"])
        old = next((p for p in data["processes"]
                    if p["brand_id"] == b["id"] and p["name"] == pname), None)
        k = f'{b["id"]}{pname}'
        days = st.multiselect("Operating days", DAYS,
                              old["operating_days"] if old else DAYS[:6], key=f"d{k}")
        holiday_off = st.checkbox("Off on public holidays",
                                  old["off_on_holidays"] if old else True, key=f"h{k}")
        staff = st.number_input("Minimum staff", 1, 5,
                                old["min_staff"] if old else 1, key=f"s{k}")
        peak = st.multiselect("Busy days", DAYS,
                              old["peak_days"] if old else [], key=f"pd{k}")
        peak_staff = st.number_input("Minimum staff on busy days", 1, 5,
                                     (old or {}).get("peak_min_staff") or staff, key=f"ps{k}")
        if st.button("Save process") and days:
            db.table("processes").upsert(
                {"brand_id": b["id"], "name": pname, "operating_days": days,
                 "off_on_holidays": holiday_off, "min_staff": staff,
                 "peak_days": peak, "peak_min_staff": peak_staff if peak else None},
                on_conflict="brand_id,name").execute()
            refresh()
        if old and st.checkbox("Confirm delete", key=f"dp{k}") and st.button("Delete process"):
            db.table("processes").delete().eq("id", old["id"]).execute()
            refresh()

    with t4:
        st.dataframe(data["holidays"], hide_index=True)
        day = st.date_input("Holiday date")
        label = st.text_input("Holiday name")
        if st.button("Save holiday") and label.strip():
            db.table("holidays").upsert(
                {"holiday_date": day.isoformat(), "name": label.strip()}).execute()
            refresh()
        if st.button("Remove holiday on this date"):
            db.table("holidays").delete().eq("holiday_date", day.isoformat()).execute()
            refresh()

    with t5:
        pods = by_id(load("pods"))
        st.dataframe(pods, hide_index=True)
        pod = st.selectbox("Pod", pods, format_func=lambda x: x["name"], key="pod_edit")
        lead = st.text_input("Pod lead", pod["lead_name"], key=f'lead{pod["id"]}')
        if st.button("Save pod lead") and lead.strip():
            db.table("pods").update({"lead_name": lead.strip()}).eq("id", pod["id"]).execute()
            refresh()