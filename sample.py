days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

weekly_off = {"Asha": "Sun", "Neha": "Tue", "Riya": "Mon"}

brands = {
    "GlowCo": {"days": days, "owner": "Asha", "backups": ["Neha", "Riya"]},
    "FitKart": {"days": days[:6], "owner": "Neha", "backups": ["Asha", "Riya"]},
}

leaves = {("Asha", "Thu"), ("Neha", "Thu")}

def is_free(person, day):
    return weekly_off[person] != day and (person, day) not in leaves

for day in days:
    busy = []
    for brand, info in brands.items():
        if day not in info["days"]:
            continue
        people = [info["owner"]] + info["backups"]
        for person in people:
            if is_free(person, day) and person not in busy :
                print(day, brand, person)
                busy.append(person)
                break
        else:
            print(day, brand, "NO ONE AVAILABLE")