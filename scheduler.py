from calendar import monthrange
from datetime import date

def generate_roster(year, month, employees, brands, processes,
                    assignments, leaves, holidays, overrides=()):
    emp = {e["id"]: e for e in employees}
    brand_name = {b["id"]: b["name"] for b in brands}
    leave_set = {(l["employee_id"], l["leave_date"]) for l in leaves}
    holiday_set = {h["holiday_date"] for h in holidays}

    mains = {p["id"]: [] for p in processes}
    backups = {p["id"]: [] for p in processes}
    for a in assignments:
        group = backups if a["is_backup"] else mains
        group[a["process_id"]].append(a["employee_id"])

    roster, gaps = [], []
    extra = {} 

    for n in range(1, monthrange(year, month)[1] + 1):
        current = date(year, month, n)
        day, today = current.strftime("%a"), current.isoformat()
        working = {e: set() for e in emp}   # brands each person has today

        def blocked(e, brand_id):
            if emp[e]["weekly_off"] == day:
                return "weekly off"
            if (e, today) in leave_set:
                return "on leave"
            if brand_id not in working[e] and len(working[e]) >= emp[e]["max_brands_per_day"]:
                return "brand limit reached"
            return None

        # Step 1: which processes run today?
        running = [p for p in processes
                   if day in p["operating_days"]
                   and not (p["off_on_holidays"] and today in holiday_set)]
        running.sort(key=lambda p: len(mains[p["id"]]) + len(backups[p["id"]]))
        chosen = {p["id"]: [] for p in running}

        def assign(p, e, role):
            chosen[p["id"]].append((e, role))
            working[e].add(p["brand_id"])

        def can_take(p, e):
            done = [x for x, _ in chosen[p["id"]]]
            return (e not in done and (p["id"], e) not in removed
                    and not blocked(e, p["brand_id"]))

        def needed(p):
            peak = day in p["peak_days"] and p["peak_min_staff"]
            return p["peak_min_staff"] if peak else p["min_staff"]

        # Manual edits made by the manager
        edits = [o for o in overrides if o["work_date"] == today]
        removed = {(o["process_id"], o["employee_id"])
                   for o in edits if o["action"] == "remove"}
        for o in edits:
            p = next((x for x in running if x["id"] == o["process_id"]), None)
            if p and o["action"] == "add" and (o["employee_id"], today) not in leave_set:
                assign(p, o["employee_id"], "Manual")

        # Step 2: main people first
        for p in running:
            for e in mains[p["id"]]:
                if can_take(p, e):
                    assign(p, e, "Main")

        # Step 3: backups only if still short
        for p in running:
            for e in backups[p["id"]]:
                if len(chosen[p["id"]]) >= needed(p):
                    break
                if can_take(p, e):
                    assign(p, e, "Backup")
        
        # Step 3b: coverage is mandatory, so use an off day if still short
        for p in running:
            for e in mains[p["id"]] + backups[p["id"]]:
                if len(chosen[p["id"]]) >= needed(p):
                    break
                full = (p["brand_id"] not in working[e]
                        and len(working[e]) >= emp[e]["max_brands_per_day"])
                taken = e in [x for x, _ in chosen[p["id"]]]
                if (emp[e]["weekly_off"] == day and (e, today) not in leave_set
                        and not full and not taken and (p["id"], e) not in removed
                        and extra.get(e, today) == today):
                    extra[e] = today
                    assign(p, e, "Off day (comp-off due)")

        # Step 4: save the roster and the gaps
        for p in running:
            brand = brand_name[p["brand_id"]]
            for e, role in chosen[p["id"]]:
                roster.append({"date": today, "day": day, "brand": brand,
                               "process": p["name"], "employee": emp[e]["name"],
                               "role": role})

            need, got = needed(p), len(chosen[p["id"]])
            if got < need:
                picked = [e for e, _ in chosen[p["id"]]]
                trained = mains[p["id"]] + backups[p["id"]]
                reason = ", ".join(
                    f'{emp[e]["name"]}: {blocked(e, p["brand_id"]) or "removed by manager"}'
                    for e in trained if e not in picked)
                free = [e for e in emp
                        if e not in trained and not blocked(e, p["brand_id"])]
                free.sort(key=lambda e: len(working[e]))
                gaps.append({"date": today, "day": day, "brand": brand,
                             "process": p["name"], "needed": need, "got": got,
                             "reason": reason or "no trained backup",
                             "free but needs training": ", ".join(emp[e]["name"] for e in free[:3])})

    return roster, gaps