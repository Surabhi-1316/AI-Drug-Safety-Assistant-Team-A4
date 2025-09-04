# backend/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI Drug Safety Assistant")

# Allow CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Drug Database ---
drug_dosages = {
    "acetaminophen": {"adult": "500-1000mg q6h", "child_mg_per_kg": 15},
    "dolo 650": {"adult": "650mg q6h", "child_mg_per_kg": None},
    "adderall": {"adult": "5-30mg daily", "child_mg_per_kg": None},
    "amitriptyline": {"adult": "25-150mg daily", "child_mg_per_kg": None},
    "amlodipine": {"adult": "5-10mg daily", "child_mg_per_kg": None},
    "amoxicillin": {"adult": "500mg q8h", "child_mg_per_kg": 40},
    "atorvastatin": {"adult": "10-80mg daily", "child_mg_per_kg": None},
    "azithromycin": {"adult": "500mg day 1, 250mg day 2-5", "child_mg_per_kg": 10},
    "benzonatate": {"adult": "100-200mg TID", "child_mg_per_kg": None},
    "ciprofloxacin": {"adult": "250-750mg q12h", "child_mg_per_kg": 20},
    "cephalexin": {"adult": "500mg q6h", "child_mg_per_kg": 25},
    "citalopram": {"adult": "20-40mg daily", "child_mg_per_kg": None},
    "clindamycin": {"adult": "150-450mg q6-8h", "child_mg_per_kg": 10},
    "clonazepam": {"adult": "0.5-2mg daily", "child_mg_per_kg": 0.01},
    "cyclobenzaprine": {"adult": "5-10mg TID", "child_mg_per_kg": None},
    "doxycycline": {"adult": "100mg BID", "child_mg_per_kg": 2},
    "gabapentin": {"adult": "300-600mg TID", "child_mg_per_kg": None},
    "hydrochlorothiazide": {"adult": "12.5-50mg daily", "child_mg_per_kg": None},
    "ibuprofen": {"adult": "200-400mg q6-8h", "child_mg_per_kg": 10},
    "losartan": {"adult": "25-100mg daily", "child_mg_per_kg": None},
    "loratadine": {"adult": "10mg daily", "child_mg_per_kg": 0.2},
    "lisinopril": {"adult": "10-40mg daily", "child_mg_per_kg": None},
    "levothyroxine": {"adult": "25-200mcg daily", "child_mg_per_kg": None},
    "metformin": {"adult": "500-2000mg daily", "child_mg_per_kg": None},
    "metoprolol": {"adult": "50-200mg daily", "child_mg_per_kg": None},
    "naloxone": {"adult": "0.4-2mg IV/IM/SubQ", "child_mg_per_kg": 0.01},
    "naproxen": {"adult": "250-500mg q12h", "child_mg_per_kg": 10},
    "omeprazole": {"adult": "20-40mg daily", "child_mg_per_kg": None},
    "pantoprazole": {"adult": "40mg daily", "child_mg_per_kg": None},
    "prednisolone": {"adult": "5-60mg daily", "child_mg_per_kg": 1},
    "sertraline": {"adult": "50-200mg daily", "child_mg_per_kg": None},
    "simvastatin": {"adult": "10-40mg daily", "child_mg_per_kg": None},
    "tramadol": {"adult": "50-100mg q4-6h", "child_mg_per_kg": 1},
    "albuterol": {"adult": "2 puffs q4-6h", "child_mg_per_kg": None},
    "glipizide": {"adult": "5-20mg daily", "child_mg_per_kg": None},
    "escitalopram": {"adult": "10-20mg daily", "child_mg_per_kg": None},
    "fluoxetine": {"adult": "20-40mg daily", "child_mg_per_kg": None},
    "rosuvastatin": {"adult": "5-40mg daily", "child_mg_per_kg": None},
    "hydroxyzine": {"adult": "25-100mg daily", "child_mg_per_kg": None},
    "furosemide": {"adult": "20-80mg daily", "child_mg_per_kg": 1},
    "insulin": {"adult": "Individualized", "child_mg_per_kg": None},
    "paroxetine": {"adult": "20-50mg daily", "child_mg_per_kg": None},
    "pravastatin": {"adult": "10-40mg daily", "child_mg_per_kg": None},
    "venlafaxine": {"adult": "75-225mg daily", "child_mg_per_kg": None},
    "zolpidem": {"adult": "5-10mg nightly", "child_mg_per_kg": None},
    # ... include other drugs as before
}

# Simplified interactions
drug_interactions = [
    {"drug1": "acetaminophen", "drug2": "ibuprofen", "severity": "moderate",
     "mechanism": "Additive liver/kidney effect", "action": "Monitor liver/kidney function"},
    {"drug1": "aspirin", "drug2": "ibuprofen", "severity": "high",
     "mechanism": "Both inhibit platelet function", "action": "Avoid combination"},
    {"drug1": "naproxen", "drug2": "ibuprofen", "severity": "high",
     "mechanism": "Both inhibit platelet function", "action": "Avoid combination"},
]

# Alternatives
drug_alternatives = {
    "ibuprofen": ["acetaminophen", "naproxen"],
    "aspirin": ["acetaminophen"],
    "naproxen": ["acetaminophen", "ibuprofen"],
    "acetaminophen": ["ibuprofen"],
    "dolo 650": ["acetaminophen"],
}

# --- APIs ---
@app.get("/dosage/{drug_name}")
def get_dosage(drug_name: str, age: int = 30):
    drug_name = drug_name.lower()
    if drug_name not in drug_dosages:
        raise HTTPException(status_code=404, detail="Drug not found")
    dosage_info = drug_dosages[drug_name]
    if age < 18 and dosage_info.get("child_mg_per_kg"):
        return {"drug": drug_name, "age": age, "dosage": f"{dosage_info['child_mg_per_kg']} mg/kg"}
    else:
        return {"drug": drug_name, "age": age, "dosage": dosage_info["adult"]}

@app.get("/interactions/")
def get_interactions(drugs: list[str]):
    found = []
    drugs_lower = [d.lower() for d in drugs]
    for inter in drug_interactions:
        if inter["drug1"].lower() in drugs_lower and inter["drug2"].lower() in drugs_lower:
            found.append(inter)
    return {"interactions": found}

@app.get("/alternatives/{drug_name}")
def get_alternatives(drug_name: str):
    drug_name = drug_name.lower()
    if drug_name not in drug_dosages:
        raise HTTPException(status_code=404, detail="Drug not found")
    alternatives = drug_alternatives.get(drug_name, [])
    return {"drug": drug_name, "alternatives": alternatives}
