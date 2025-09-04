# Example local drug interaction & dosage DB

drug_interactions = [
    {"drug1": "Aspirin", "drug2": "Ibuprofen", "severity": "high",
     "mechanism": "Both inhibit platelet function", "action": "Avoid combination"},
    {"drug1": "Paracetamol", "drug2": "Ibuprofen", "severity": "moderate",
     "mechanism": "Potential additive liver/kidney effects", "action": "Monitor liver/kidney"}
]

drug_dosages = {
    "Paracetamol": {"adult": "500-1000mg q6h", "child_mg_per_kg": 15},
    "Ibuprofen": {"adult": "200-400mg q6-8h", "child_mg_per_kg": 10}
}

drug_alternatives = {
    "Ibuprofen": ["Paracetamol"],
    "Aspirin": ["Acetaminophen"]
}
