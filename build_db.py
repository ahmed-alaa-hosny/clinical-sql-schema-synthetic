"""Builds clinical.db from schema.sql with SYNTHETIC data (fixed seed). No real person or patient data."""
import sqlite3, random, datetime as dt, os
random.seed(7)
if os.path.exists("clinical.db"): os.remove("clinical.db")
db = sqlite3.connect("clinical.db"); db.executescript(open("schema.sql").read())
DEPTS = ["Cardiology", "Respiratory", "Endocrinology", "General Medicine", "Orthopaedics"]
db.executemany("INSERT INTO department VALUES (?,?)", list(enumerate(DEPTS, 1)))
N = 3000
db.executemany("INSERT INTO patient VALUES (?,?,?)", [(i, random.choice("FM"), random.randint(1935, 2015)) for i in range(1, N + 1)])
# Planted rules (chosen by me, so queries can be checked against them):
# principal diagnosis -> (dept, mean length of stay in days, probability of a further emergency stay within 30 days)
DX = {"I50.9": (1, 6, .22), "J44.1": (2, 5, .18), "E11.9": (3, 3, .08), "I10": (4, 2, .05), "K35.8": (4, 3, .04), "S72.0": (5, 8, .06), "J18.9": (2, 6, .12)}
SECOND = ["I10", "E11.9", "E78.5", "N18.3", "J45.9"]
enc = 0; start = dt.date(2023, 1, 1)
for pid in range(1, N + 1):
    cursor = start + dt.timedelta(days=random.randint(0, 120))  # a patient's stays never overlap, and unplanned stays are 35+ days apart
    for _ in range(random.choice([1, 1, 1, 2, 2, 3])):
        code = random.choices(list(DX), weights=[14, 12, 15, 20, 10, 8, 13])[0]; dept, los, p = DX[code]
        a = cursor + dt.timedelta(days=random.randint(35, 200)); d = a + dt.timedelta(days=max(0, int(random.gauss(los, 1.5))))
        enc += 1; typ = "emergency" if random.random() < .7 or code in ("I50.9", "J44.1", "J18.9", "S72.0") else "elective"
        db.execute("INSERT INTO encounter VALUES (?,?,?,?,?,?)", (enc, pid, dept, a.isoformat(), d.isoformat(), typ))
        db.execute("INSERT INTO diagnosis VALUES (?,?,?)", (enc, 1, code))
        if random.random() < .5: db.execute("INSERT INTO diagnosis VALUES (?,?,?)", (enc, 2, random.choice(SECOND)))
        if code == "E11.9" or random.random() < .15:
            db.execute("INSERT INTO lab_result (encounter_id,test_code,value,unit) VALUES (?,?,?,?)", (enc, "HBA1C", round(random.gauss(58 if code == "E11.9" else 40, 9), 1), "mmol/mol"))
        cursor = d
        if random.random() < p:  # planted readmission
            a2 = d + dt.timedelta(days=random.randint(1, 30)); d2 = a2 + dt.timedelta(days=max(0, int(random.gauss(los, 1.5))))
            enc += 1; db.execute("INSERT INTO encounter VALUES (?,?,?,?,?,?)", (enc, pid, dept, a2.isoformat(), d2.isoformat(), "emergency"))
            db.execute("INSERT INTO diagnosis VALUES (?,?,?)", (enc, 1, code)); cursor = d2
db.commit(); print("encounters:", enc)
