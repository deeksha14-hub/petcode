import csv
import json
from collections import Counter
from datetime import date, datetime, timedelta

FIELDS = ["pet_id", "name", "animal_type", "breed", "age", "owner", "active"]
pets, appointments, treatments, vaccinations = {}, {}, {}, {}


# ---------- Files ----------
def load_json(filename):
    try:
        with open(filename) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)


def load_all():
    try:
        with open("pets.csv", newline="") as f:
            for row in csv.DictReader(f):
                pets[row["pet_id"]] = row
    except FileNotFoundError:
        print("pets.csv not found, starting empty.")
    appointments.update(load_json("appointments.json"))
    treatments.update(load_json("treatments.json"))
    vaccinations.update(load_json("vaccinations.json"))


def save_all():
    with open("pets.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(pets.values())
    save_json("appointments.json", appointments)
    save_json("treatments.json", treatments)
    save_json("vaccinations.json", vaccinations)


# ---------- Input checks ----------
def ask(prompt):
    while True:
        value = input(prompt + ": ").strip()
        if value:
            return value
        print("This cannot be blank.")


def ask_number(prompt):
    while True:
        value = ask(prompt)
        if value.isdigit():
            return int(value)
        print("Enter a whole number, 0 or more.")


def ask_format(prompt, fmt):
    while True:
        value = ask(prompt)
        try:
            return datetime.strptime(value, fmt).strftime(fmt)
        except ValueError:
            print("Wrong format.")


def ask_date(prompt):
    return ask_format(prompt + " (YYYY-MM-DD)", "%Y-%m-%d")


def new_id(prompt, records):
    while True:
        value = ask(prompt).upper()
        if value not in records:
            return value
        print("That ID already exists.")


def find_pet():
    pid = ask("Pet ID").upper()
    if pid in pets and pets[pid]["active"] == "True":
        return pid
    print("Pet not found.")


def active_pets():
    return [p for p in pets.values() if p["active"] == "True"]


def show_pet(p):
    print(f'{p["pet_id"]:6}{p["name"]:12}{p["animal_type"]:8}'
          f'{p["breed"]:18}{p["age"]:>3}  {p["owner"]}')


# ---------- A. Pet registration ----------
def register_pet():
    pid = new_id("New Pet ID", pets)
    pets[pid] = {"pet_id": pid, "name": ask("Pet name"),
                 "animal_type": ask("Animal type").title(),
                 "breed": ask("Breed"), "age": ask_number("Age in years"),
                 "owner": ask("Owner name").title(), "active": "True"}
    save_all()
    print("Pet registered.")


def display_pets():
    for p in active_pets():
        show_pet(p)


def search_pet():
    key = ask("Pet ID or name").lower()
    found = [p for p in active_pets()
             if key == p["pet_id"].lower() or key in p["name"].lower()]
    for p in found:
        show_pet(p)
    if not found:
        print("Not found.")


def update_pet():
    pid = find_pet()
    if pid:
        for field in FIELDS[1:-1]:
            value = input(f"{field} [{pets[pid][field]}]: ").strip()
            if field == "age" and value and not value.isdigit():
                print("Age not changed: enter a whole number.")
            elif value:
                pets[pid][field] = value
        save_all()
        print("Updated.")


def delete_pet():
    pid = find_pet()
    if pid and ask("Are you sure? (y/n)").lower() == "y":
        pets[pid]["active"] = "False"   # history and revenue are kept
        for a in appointments.values():
            if a["pet_id"] == pid and a["status"] == "Scheduled":
                a["status"] = "Cancelled"
        save_all()
        print("Pet deleted.")


def owner_wise():
    owners = {}
    for p in active_pets():
        owners.setdefault(p["owner"], []).append(p)
    for owner, group in sorted(owners.items()):
        print("\nOwner:", owner)
        for p in group:
            show_pet(p)


# ---------- B. Appointments and treatment ----------
def schedule():
    aid = new_id("New Appointment ID", appointments)
    pid = find_pet()
    if not pid:
        return
    doctor = ask("Doctor name (e.g. Dr. Rao)").title()
    day = ask_date("Date")
    time = ask_format("Time (HH:MM, 24-hour)", "%H:%M")
    for a in appointments.values():
        if (a["doctor"].lower(), a["date"], a["time"]) == (doctor.lower(), day, time) \
                and a["status"] != "Cancelled":
            print("Slot already booked.")
            return
    appointments[aid] = {"pet_id": pid, "doctor": doctor, "date": day,
                         "time": time, "status": "Scheduled"}
    save_all()
    print("Appointment scheduled.")


def record_treatment():
    aid = ask("Appointment ID").upper()
    if aid not in appointments or appointments[aid]["status"] == "Cancelled":
        print("No valid appointment with that ID.")
        return
    if aid in treatments and ask("Record exists. Overwrite? (y/n)").lower() != "y":
        return
    treatments[aid] = {"pet_id": appointments[aid]["pet_id"],
                       "diagnosis": ask("Diagnosis"),
                       "treatment": ask("Treatment"),
                       "category": ask("Category (Checkup/Dental/Injury...)").title(),
                       "medicine_charge": ask_number("Medicine charge"),
                       "treatment_charge": ask_number("Treatment charge")}
    appointments[aid]["status"] = "Completed"
    save_all()
    t = treatments[aid]
    print("Saved. Total bill:", t["medicine_charge"] + t["treatment_charge"])


def update_status():
    aid = ask("Appointment ID").upper()
    if aid not in appointments:
        print("Not found.")
        return
    status = ask("Status (Scheduled/Completed/Cancelled)").title()
    if status not in ("Scheduled", "Completed", "Cancelled"):
        print("Invalid status.")
    elif aid in treatments and status != "Completed":
        print("A treated appointment must stay Completed.")
    else:
        a = appointments[aid]
        clash = any(k != aid and b["status"] != "Cancelled" and
                    (b["doctor"], b["date"], b["time"]) == (a["doctor"], a["date"], a["time"])
                    for k, b in appointments.items())
        if status != "Cancelled" and clash:
            print("Slot already booked.")
        else:
            a["status"] = status
            save_all()
            print("Status updated.")


def add_vaccination():
    vid = new_id("New Vaccination ID", vaccinations)
    pid = find_pet()
    if pid:
        vaccinations[vid] = {"pet_id": pid, "vaccine": ask("Vaccine").title(),
                             "date_given": ask_date("Date given"),
                             "next_due": ask_date("Next due date")}
        save_all()
        print("Vaccination saved.")


def history():
    pid = ask("Pet ID").upper()
    if pid not in pets:
        print("Pet not found.")
        return
    print("\nHistory of", pets[pid]["name"])
    for aid, a in appointments.items():
        if a["pet_id"] == pid:
            print(aid, a["date"], a["time"], a["doctor"], a["status"])
            t = treatments.get(aid)
            if t:
                print(f'    {t["diagnosis"]} -> {t["treatment"]}, '
                      f'Rs {t["medicine_charge"] + t["treatment_charge"]}')
    for v in vaccinations.values():
        if v["pet_id"] == pid:
            print("Vaccine:", v["vaccine"], "| given", v["date_given"], "| due", v["next_due"])


# ---------- C. Analytics ----------
def analytics_text():
    types = Counter(pets[t["pet_id"]]["animal_type"]
                    for t in treatments.values() if t["pet_id"] in pets)
    categories = Counter(t["category"] for t in treatments.values())
    revenue = sum(t["medicine_charge"] + t["treatment_charge"] for t in treatments.values())
    average = revenue / len(treatments) if treatments else 0

    lines = ["Top 3 treated animal types:"]
    lines += [f"  {name}: {count}" for name, count in types.most_common(3)]
    lines.append(f"Total revenue: Rs {revenue}")
    top = max(categories.values(), default=0)
    common = ", ".join(c for c, n in categories.items() if n == top) or "None"
    lines.append(f"Most common treatment category: {common}")
    lines.append(f"Average treatment cost: Rs {average:.2f}")

    # only the latest record of each vaccine for each pet counts
    latest = {}
    for v in vaccinations.values():
        key = (v["pet_id"], v["vaccine"])
        latest[key] = max(v["next_due"], latest.get(key, ""))
    limit = str(date.today() + timedelta(days=7))
    lines.append("Vaccinations overdue or due within 7 days:")
    for (pid, vaccine), due in sorted(latest.items(), key=lambda x: x[1]):
        if due <= limit and pid in pets and pets[pid]["active"] == "True":
            lines.append(f'  {pid} {pets[pid]["name"]}: {vaccine} on {due}')

    lines.append("Doctor-wise appointments:")
    for doctor in sorted({a["doctor"] for a in appointments.values()}):
        s = Counter(a["status"] for a in appointments.values() if a["doctor"] == doctor)
        lines.append(f'  {doctor}: {sum(s.values())} total, {s["Completed"]} completed, '
                     f'{s["Scheduled"]} scheduled, {s["Cancelled"]} cancelled')
    return "\n".join(lines)


def show_analytics():
    print(analytics_text())


# ---------- D. Report ----------
def report():
    with open("report.txt", "w") as f:
        f.write(f"PETCARE CLINIC ACTIVITY REPORT - {date.today()}\n\n")
        f.write(f"Registered pets: {len(active_pets())}\n")
        f.write(f"Total appointments: {len(appointments)}\n")
        f.write(analytics_text() + "\n")
    print("Report saved to report.txt")


# ---------- Menu ----------
MENU = [("Register pet", register_pet), ("Display pets", display_pets),
        ("Search pet", search_pet), ("Update pet", update_pet),
        ("Delete pet", delete_pet), ("Owner-wise pets", owner_wise),
        ("Schedule appointment", schedule), ("Record treatment and charges", record_treatment),
        ("Update appointment status", update_status), ("Add vaccination", add_vaccination),
        ("Pet medical history", history), ("Clinic analytics", show_analytics),
        ("Generate report", report)]


def main():
    load_all()
    while True:
        print("\n===== PETCARE =====")
        for number, (label, _) in enumerate(MENU, 1):
            print(f"{number}. {label}")
        print("0. Exit")
        choice = input("Choice: ").strip()
        if choice == "0":
            save_all()
            print("Goodbye!")
            break
        if choice.isdigit() and 1 <= int(choice) <= len(MENU):
            MENU[int(choice) - 1][1]()
        else:
            print("Invalid choice.")


main()
