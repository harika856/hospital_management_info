import csv, json, os
from datetime import datetime

patients = {}   # this is dict  pid -> {name, diagnosis, medications[]}
appointments = []  # this is tuple(date, time, doctor, pid)
PATIENTS_CSV = "patients_info.csv"
AUDIT_LOG = "audit_info.log"
BACKUP_JSON = "backup_info.json"

def log(msg):#this is function used to get current time
    t = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(AUDIT_LOG, "a") as f:
        f.write(f"[{t}] {msg}\n")

def load_patients():#this function is used to load patients info
    if not os.path.exists(PATIENTS_CSV):
        return
    with open(PATIENTS_CSV) as f:
        for r in csv.DictReader(f):
            patients[r["patient_id"]] = {
                "name": r["name"],
                "diagnosis": r["diagnosis"],
                "medications": r["medications"].split(';') if r["medications"] else []
            }

def save_patients():#this function used to save patient info
    with open(PATIENTS_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["patient_id","name","diagnosis","medications"])
        w.writeheader()
        for pid, p in patients.items():
            w.writerow({
                "patient_id": pid,
                "name": p["name"],
                "diagnosis": p["diagnosis"],
                "medications": ";".join(p["medications"])
            })

def backup(): #this is used for backup info
    try:
        with open(BACKUP_JSON, "w") as f:
            json.dump(patients, f, indent=4)
        log("backup completed")
        print("backup done.")
    except:
        log("backup failed")
        print("backup failed!")

def add_patient():#add patient info by using this function
    pid = input("patient ID: ")
    if pid in patients:
        print("ID exists!"); return
    name = input("name: ")
    diag = input("diagnosis: ")
    meds = input("medications (comma): ").split(',')
    patients[pid] = {"name": name, "diagnosis": diag, "medications": [m.strip() for m in meds]}
    save_patients()
    log(f"ADD_PATIENT {pid}")
    print("added successfully.")

def view_patients():#view patient info
    for pid,p in patients.items():
        print(pid, p["name"], p["diagnosis"], p["medications"])

def slot_free(d,t):#this function is used to check slot is free or not based on time and date
    return all(not (a[0]==d and a[1]==t) for a in appointments)

# this function is used to schedule doctor appointment
def schedule():
    pid = input("patient ID: ")
    if pid not in patients:
        print("dnvalid ID"); return
    d = input("date YYYY-MM-DD: ")
    t = input("time HH:MM: ")
    dr = input("doctor: ")
    if not slot_free(d,t):
        print("slot busy"); return
    appointments.append((d,t,dr,pid))
    log(f"add_appointment {pid} {d} {t}")
    print("scheduled.")

def cancel():#cancel appointment
    pid = input("patient ID: ")
    d = input("date: "); t = input("time: ")
    for a in appointments:
        if a[0]==d and a[1]==t and a[3]==pid:
            appointments.remove(a)
            log(f"del_appointment {pid} {d} {t}")
            print("canceled."); return
    print("not found any patient id.")

#view all appointment for cheking
def view_appts():
    for a in appointments:
        print(a[0], a[1], a[2], patients[a[3]]["name"])

#genarate report
def report():
    diag_map = {}
    for pid,p in patients.items():
        diag_map.setdefault(p["diagnosis"], []).append(p["name"])
    for d,names in diag_map.items():
        print(d, "->", ", ".join(names))

def rollback(n=3):
    if not os.path.exists(AUDIT_LOG):
        print("No audit log found.")
        return

    # Read all log lines
    lines = open(AUDIT_LOG).readlines()
    if not lines:
        print("Audit log is empty.")
        return

    # Take last n actions
    actions = lines[-n:]
    print("\n--- performing rollback (last", n, "actions) ---")
    for line in reversed(actions):
        parts = line.strip().split()
        if len(parts) < 3:
            continue
        action = parts[1]
        if action == "ADD_PATIENT":
            pid = parts[2]
            if pid in patients:
                del patients[pid]
                print(f"Undid: Added patient {pid}")

        elif action == "add_appointment":
            pid = parts[2]
            d = parts[3]
            t = parts[4]
            appointments[:] = [
                a for a in appointments
                if not (a[0] == d and a[1] == t and a[3] == pid)
            ]
            print(f"undid appointment for {pid} on {d} at {t}")

        # DEL_APPT cannot be recovered
        elif action == "del_appointment":
            pid = parts[2]
            print(f"cannot undo: canceled appointment for {pid}")

    # Remove last n entries from log file
    with open(AUDIT_LOG, "w") as f:
        f.writelines(lines[:-n])

    save_patients()
    print("rollback completed.\n")

def main():
    load_patients()
    while True:
        print("\n1.Add Patient 2.View Patients 3.Schedule 4.Cancel 5.View Appts")
        print("6.Report 7.Backup 8.Rollback 9.Exit")
        ch = input("Choice: ")

        if ch=="1": add_patient()
        elif ch=="2": view_patients()
        elif ch=="3": schedule()
        elif ch=="4": cancel()
        elif ch=="5": view_appts()
        elif ch=="6": report()
        elif ch=="7": backup()
        elif ch=="8": rollback()
        elif ch=="9":
            save_patients()
            print("Goodbye bye bye")
            break

main()