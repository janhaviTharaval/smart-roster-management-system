import streamlit as st

def daily_coverage(rows, gaps):
    table = {}
    for r in rows:
        line = table.setdefault(r["date"], {"Date": r["date"], "Day": r["day"]})
        old = line.get(r["process"])
        line[r["process"]] = f'{old}, {r["employee"]}' if old else r["employee"]
    for g in gaps:
        line = table.setdefault(g["date"], {"Date": g["date"], "Day": g["day"]})
        names = line.get(g["process"], "")
        line[g["process"]] = f'{names} ⚠ short {g["needed"] - g["got"]}'.strip()
    return [table[d] for d in sorted(table)]

def show_views(data, pods, roster, gaps, grid, month_key):
    company, pod, brand, process, person = st.tabs(
        ["Company", "Pod", "Brand", "Process", "Employee"])

    with company:
        st.dataframe(grid, hide_index=True)

    with pod:
        p = st.selectbox("Pod", sorted(pods, key=lambda x: x["id"]),
                         format_func=lambda x: f'{x["name"]} (Lead: {x["lead_name"]})')
        names = {e["name"] for e in data["employees"] if e["pod_id"] == p["id"]}
        st.dataframe([r for r in grid if r["Employee"] in names], hide_index=True)

    with brand:
        b = st.selectbox("Brand", sorted(data["brands"], key=lambda x: x["id"]),
                         format_func=lambda x: x["name"])
        emp = {e["id"]: e["name"] for e in data["employees"]}
        team = [{"Process": pr["name"], "Employee": emp[a["employee_id"]],
                 "Role": "Backup" if a["is_backup"] else "Main"}
                for pr in data["processes"] if pr["brand_id"] == b["id"]
                for a in data["assignments"] if a["process_id"] == pr["id"]]
        st.write("Assigned team")
        st.dataframe(team, hide_index=True)
        st.write("Daily coverage")
        st.dataframe(daily_coverage(
            [r for r in roster if r["brand"] == b["name"]],
            [g for g in gaps if g["brand"] == b["name"]]), hide_index=True)

    with process:
        name = st.selectbox("Process", sorted({x["name"] for x in data["processes"]}))
        st.write("Gaps")
        st.dataframe([g for g in gaps if g["process"] == name], hide_index=True)
        st.write("Schedule")
        st.dataframe([r for r in roster if r["process"] == name], hide_index=True)

    with person:
        who = st.selectbox("Employee", [r["Employee"] for r in grid])
        row = next(r for r in grid if r["Employee"] == who)
        holidays = {h["holiday_date"]: h["name"] for h in data["holidays"]}
        days = []
        for label, value in row.items():
            if label == "Employee":
                continue
            key = f"{month_key}-{label[:2]}"
            if value == "-" and key in holidays:
                value = f"Holiday: {holidays[key]}"
            elif value == "Off":
                value = "Weekly off"
            days.append({"Day": label, "Status": value})
        st.dataframe(days, hide_index=True)