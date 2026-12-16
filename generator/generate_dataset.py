"""
Medina Harness Works (fictional) - fake factory quality-inspection data.

Creates two files:
  medina_harness_inspections.csv  one row per checkpoint question (22 columns)
  medina_harness_roster.csv       the people: operators, supervisors, inspectors

Everything is random. No real company, person, ID or record is used.
Scoring rule: each defect row carries a penalty (Score Modifier). An inspection's
Quality Score = 100 + the worst penalty of each checkpoint question, never below 0.
"""
import random
import pandas as pd

SEED = 42
N_OPERATORS = 120
N_INSPECTORS = 12
N_SUPERVISORS = 8
N_INSPECTIONS = 4000
START, END = "2026-07-01", "2026-12-11"
PERFECT_RATE = 0.88        # share of inspections with no defect
CRITICAL_RATE = 0.12       # among flawed inspections, share with a critical defect

random.seed(SEED)

# ---------------- People ----------------
FIRST = ["Amine", "Sarra", "Yassine", "Ines", "Mehdi", "Nour", "Karim", "Rania", "Hamza", "Salma", "Walid", "Mariem",
         "Aziz", "Emna", "Fares", "Lina", "Bilel", "Hiba", "Oussama", "Yosra", "Skander", "Dorra", "Anis", "Chaima"]
LAST = ["Ben Salah", "Trabelsi", "Jaziri", "Mansouri", "Hamdi", "Ayari", "Khelifi", "Gharbi", "Riahi", "Saidi",
        "Bouzid", "Chaabane", "Dridi", "Zouari", "Mejri", "Ferchichi", "Haddad", "Karoui", "Louati", "Nasri"]

def make_people(n, id_low, id_high, title):
    ids = random.sample(range(id_low, id_high), n)
    return [{"Badge ID": i, "First Name": random.choice(FIRST), "Last Name": random.choice(LAST), "Title": title} for i in ids]

days = pd.bdate_range(START, END)
supervisors = make_people(N_SUPERVISORS, 2000, 2999, "TL")
inspectors = make_people(N_INSPECTORS, 3000, 3999, "INSP")
operators = make_people(N_OPERATORS, 10000, 99999, "OP")

for i, s in enumerate(supervisors):
    s["Hall"] = "Hall A" if i < 5 else "Hall B"
for i, s in enumerate(inspectors):
    s["Hall"] = "Hall A" if i < 8 else "Hall B"

roster = []
def email(p):
    return (p["First Name"] + "." + p["Last Name"] + "." + str(p["Badge ID"])).lower().replace(" ", "") + "@medina-harness.example"

for p in supervisors + inspectors:
    roster.append({**p, "Team Name": p["Hall"], "Email": email(p), "Direct Lead": "",
                   "Joining Date": "2024-01-15", "Team Change Date": "", "Reason For Leave": "", "Leaving Date": ""})

op_first_day = {}
for p in operators:
    hall = "Hall A" if random.random() < 0.65 else "Hall B"
    sups = [s for s in supervisors if s["Hall"] == hall]
    p["Title"] = "SOP" if random.random() < 0.15 else "OP"
    new_joiner = random.random() < 0.15
    joining = random.choice(days[:90]).date() if new_joiner else pd.Timestamp("2025-03-01") + pd.Timedelta(days=random.randint(0, 400))
    joining = pd.Timestamp(joining).date()
    op_first_day[p["Badge ID"]] = pd.Timestamp(joining)
    base = {**p, "Team Name": hall, "Email": email(p), "Joining Date": str(joining)}
    leaving, reason = "", ""
    if random.random() < 0.08:
        leaving = str(random.choice(days[100:]).date()); reason = random.choice(["Voluntary", "Involuntary"])
    elif random.random() < 0.03:
        reason = "Long leave"
    if random.random() < 0.10:          # moved to another supervisor during the period
        move = random.choice(days[30:120]).date()
        old, new = random.sample(sups, 2)
        roster.append({**base, "Direct Lead": email(old), "Team Change Date": "", "Reason For Leave": "Team change", "Leaving Date": str(move)})
        roster.append({**base, "Direct Lead": email(new), "Team Change Date": str(move), "Reason For Leave": reason, "Leaving Date": leaving})
    else:
        roster.append({**base, "Direct Lead": email(random.choice(sups)), "Team Change Date": "", "Reason For Leave": reason, "Leaving Date": leaving})

leave_day = {r["Badge ID"]: pd.Timestamp(r["Leaving Date"]) for r in roster if r["Leaving Date"] and r["Reason For Leave"] != "Team change"}

# ---------------- Inspections ----------------
AREAS = ["Assembly", "Crimping", "Molding", "Testing", "Packaging"]
AREA_W = [50, 20, 12, 10, 8]
PRODUCT_LINES = ["harness_automotive", "harness_ev_battery", "connector_automotive", "connector_industrial",
                 "sensor_cable", "power_cable", "harness_appliance", "custom_orders"]
LINE_W = [40, 14, 10, 12, 8, 6, 8, 2]
QUESTIONS = ["Are there any critical safety defects?", "Are there any electrical function defects?",
             "Are there any wrong-part defects?", "Are there any assembly process defects?",
             "Are there any dimension defects?", "Are there any labelling defects?",
             "Are there any documentation defects?", "Are there any cosmetic defects?"]
CRITICAL = QUESTIONS[:3]
DEFECTS = {
    QUESTIONS[0]: ["Exposed conductor", "Melted sleeve"],
    QUESTIONS[1]: ["Open circuit", "Short circuit"],
    QUESTIONS[2]: ["Wrong connector", "Wrong wire gauge"],
    QUESTIONS[3]: ["Loose terminal", "Wrong route", "Loose tape", "Missing clip"],
    QUESTIONS[4]: ["Too short", "Too long", "Over-stripped"],
    QUESTIONS[5]: ["Missing label", "Wrong batch code"],
    QUESTIONS[6]: ["Step not signed", "Missing count"],
    QUESTIONS[7]: ["Scratched housing", "Dirty connector"],
}
# Defect category path = what the batch was flagged for (like a ticket category)
PATHS = ["Electrical > Continuity > Intermittent signal", "Electrical > Crimping > Pull-test fail",
         "Process > Routing > Bundle layout", "Process > Taping > Wrap spec", "Material > Supplier > Terminal lot",
         "Material > Part > Connector housing", "Dimension > Length > Cut length", "Labelling > Traceability > Batch code",
         "Documentation > Traveller > Count sheet", "Cosmetic > Surface > Housing finish", "Safety > Insulation > Sleeve fit",
         "Packaging > Box > Count and seal"]
PATH_W = [10, 16, 14, 8, 6, 5, 9, 7, 7, 6, 4, 8]
FEEDBACK = ["Re-check the {d} before closing the batch.", "Good batch overall; watch the {d} on the next run.",
            "Please review the work instruction for {d}.", "Same {d} seen last week; let's review it together."]
REASONS = ["Routine sample", "Customer complaint", "Line stop", "New operator check", "Supplier part issue",
           "Rework verification", "Audit request"]
REASON_W = [60, 8, 6, 10, 5, 8, 3]
OUT_OK = ["Released", "False alarm", "Self-corrected"]
OUT_BAD = ["Sent to rework", "Scrapped", "Escalated to engineering", "On hold", "Escalated to supplier"]
NONCRIT_MOD = [-10, -15, -20, -30, -40]
NONCRIT_W = [70, 3, 5, 10, 12]

# each operator gets a skill level so some are consistently better than others
skill = {p["Badge ID"]: random.uniform(-0.08, 0.08) for p in operators}
weights_by_hall = {p["Badge ID"]: p for p in operators}

rows = []
iid = 500000
while iid < 500000 + N_INSPECTIONS:
    op = random.choice(operators)
    day = random.choice(days)
    if day < op_first_day[op["Badge ID"]] or (op["Badge ID"] in leave_day and day > leave_day[op["Badge ID"]]):
        continue                                   # no inspections before joining or after leaving
    insp = random.choice(inspectors)
    line = random.choices(PRODUCT_LINES, LINE_W)[0]
    path = random.choices(PATHS, PATH_W)[0]
    defects = {}                                   # question -> list of (detail, modifier)
    if random.random() > PERFECT_RATE + skill[op["Badge ID"]]:
        if random.random() < CRITICAL_RATE:
            q = random.choice(CRITICAL)
            defects[q] = [(random.choice(DEFECTS[q]), -100)]
        else:
            for _ in range(random.choices([1, 2, 3, 4], [62, 20, 11, 7])[0]):
                q = random.choice(QUESTIONS[3:])
                defects.setdefault(q, []).append((random.choice(DEFECTS[q]), random.choices(NONCRIT_MOD, NONCRIT_W)[0]))
    score = max(0, 100 + sum(min(m for _, m in v) for v in defects.values()))
    n_def = sum(len(v) for v in defects.values())
    flawed, critical = n_def > 0, any(m == -100 for v in defects.values() for _, m in v)
    common = {
        "Inspection Date": day.date(), "Operator ID": op["Badge ID"], "Inspector ID": insp["Badge ID"],
        "Work Order ID": random.randint(100000000, 999999999), "Batch ID": random.randint(1000000, 9999999),
        "Inspection ID": iid, "Production Area": random.choices(AREAS, AREA_W)[0],
        "Declared Product Line": line,
        "Inspector Product Line": line if random.random() > 0.02 else random.choice(PRODUCT_LINES),
        "Operator Defect Path": path if random.random() > 0.3 else None,
        "Inspector Defect Path": path, "Final Defect Path": path,
        "Units Re-checked": random.choices([0, 1, 2, 3, 4, 5], [60, 36, 2, 1, 0.5, 0.5])[0],
        "Inspection Status": "submitted" if day >= days[-4] and random.random() < 0.5 else "closed",
        "Inspection Reason": "New operator check" if day - op_first_day[op["Badge ID"]] < pd.Timedelta(days=30) and random.random() < 0.5
                             else random.choices(REASONS, REASON_W)[0],
        "Batch Outcome": random.choice(OUT_BAD) if critical or (flawed and random.random() > 0.4)
                         else random.choices(OUT_OK, [65, 30, 5])[0],
    }
    for q in QUESTIONS:
        for detail, mod in defects.get(q, [(None, 0)]):
            rows.append({**common, "Checkpoint Question": q, "Defect Detail": detail,
                         "Feedback for Operator": random.choice(FEEDBACK).format(d=detail.lower()) if detail else None,
                         "Score Modifier": mod, "Defect Count": n_def, "Quality Score": score})
    iid += 1

COLUMNS = ["Inspection Date", "Operator ID", "Inspector ID", "Work Order ID", "Batch ID", "Inspection ID",
           "Production Area", "Declared Product Line", "Inspector Product Line", "Operator Defect Path",
           "Inspector Defect Path", "Final Defect Path", "Checkpoint Question", "Defect Detail",
           "Feedback for Operator", "Units Re-checked", "Inspection Status", "Inspection Reason",
           "Batch Outcome", "Score Modifier", "Defect Count", "Quality Score"]
df = pd.DataFrame(rows)[COLUMNS].sort_values(["Inspection Date", "Inspection ID"])
df.to_csv("medina_harness_inspections.csv", index=False)
pd.DataFrame(roster).drop(columns=["Hall"]).to_csv("medina_harness_roster.csv", index=False)

per_insp = df.groupby("Inspection ID")["Quality Score"].first()
print("Rows:", len(df), "| Inspections:", len(per_insp), "| Roster rows:", len(roster))
print("Average per ROW:        %.2f" % df["Quality Score"].mean())
print("Average per INSPECTION: %.2f" % per_insp.mean())
print(per_insp.value_counts().head(8))
