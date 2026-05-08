"""
Data utilities for loading datasets, preprocessing, and disease-to-medicine mapping.
"""

import csv
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from pathlib import Path


# Base path for datasets
DATA_DIR = Path(__file__).parent.parent


# Disease to keyword mapping for medicine search
# Maps each of the 41 diseases to relevant keywords to search in Medicine_Details "Uses" column
DISEASE_TO_KEYWORDS = {
    "(vertigo) Paroymsal  Positional Vertigo": ["vertigo", "dizziness", "motion sickness"],
    "AIDS": ["hiv", "aids", "antiretroviral"],
    "Acne": ["acne", "pimple"],
    "Alcoholic hepatitis": ["hepatitis", "liver"],
    "Allergy": ["allergy", "allergic", "antihistamine"],
    "Arthritis": ["arthritis", "joint pain", "anti-inflammatory"],
    "Bronchial Asthma": ["asthma", "bronchial", "bronchodilator"],
    "Cervical spondylosis": ["spondylosis", "neck pain", "cervical", "muscle relaxant"],
    "Chicken pox": ["chicken pox", "chickenpox", "varicella", "antiviral"],
    "Chronic cholestasis": ["cholestasis", "liver", "bile"],
    "Common Cold": ["cold", "cough", "runny nose", "nasal congestion"],
    "Dengue": ["dengue", "fever", "platelet"],
    "Diabetes": ["diabetes", "blood sugar", "glucose", "insulin"],
    "Dimorphic hemmorhoids(piles)": ["piles", "hemorrhoid", "haemorrhoid"],
    "Drug Reaction": ["allergy", "allergic", "antihistamine", "corticosteroid"],
    "Fungal infection": ["fungal", "antifungal", "fungus"],
    "GERD": ["acid reflux", "gerd", "gastroesophageal", "heartburn", "antacid"],
    "Gastroenteritis": ["gastroenteritis", "diarrhea", "diarrhoea", "stomach infection"],
    "Heart attack": ["heart", "cardiac", "chest pain", "cardiovascular"],
    "Hepatitis B": ["hepatitis b", "hepatitis", "liver"],
    "Hepatitis C": ["hepatitis c", "hepatitis", "liver"],
    "Hepatitis D": ["hepatitis d", "hepatitis", "liver"],
    "Hepatitis E": ["hepatitis e", "hepatitis", "liver"],
    "Hypertension": ["hypertension", "high blood pressure", "blood pressure"],
    "Hyperthyroidism": ["hyperthyroidism", "thyroid", "overactive thyroid"],
    "Hypoglycemia": ["hypoglycemia", "blood sugar", "glucose"],
    "Hypothyroidism": ["hypothyroidism", "thyroid", "underactive thyroid"],
    "Impetigo": ["impetigo", "skin infection", "bacterial infection", "antibiotic"],
    "Jaundice": ["jaundice", "liver", "bilirubin"],
    "Malaria": ["malaria", "antimalarial"],
    "Migraine": ["migraine", "headache"],
    "Osteoarthristis": ["osteoarthritis", "arthritis", "joint pain"],
    "Paralysis (brain hemorrhage)": ["stroke", "paralysis", "brain hemorrhage", "blood thinner"],
    "Peptic ulcer diseae": ["peptic ulcer", "ulcer", "stomach ulcer"],
    "Pneumonia": ["pneumonia", "lung infection", "respiratory infection"],
    "Psoriasis": ["psoriasis", "skin"],
    "Tuberculosis": ["tuberculosis", "tb", "anti-tubercular"],
    "Typhoid": ["typhoid", "enteric fever"],
    "Urinary tract infection": ["urinary tract", "uti", "urinary infection"],
    "Varicose veins": ["varicose", "vein"],
    "hepatitis A": ["hepatitis a", "hepatitis", "liver"],
}


def load_training_data():
    """
    Load Training.csv and prepare for model training.

    Returns:
        X: numpy array of shape (n_samples, 132) - binary symptom features
        y: numpy array of shape (n_samples,) - encoded disease labels
        symptom_names: list of 132 symptom column names
        label_encoder: fitted LabelEncoder for diseases
    """
    df = pd.read_csv(DATA_DIR / "Training.csv")

    # Strip whitespace from disease names (fixes "Diabetes ", "Hypertension " issue)
    df["prognosis"] = df["prognosis"].str.strip()

    # Separate features and labels
    X = df.drop(columns=["prognosis"]).values.astype(np.float32)
    symptom_names = list(df.columns[:-1])

    # Encode disease labels
    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(df["prognosis"])

    return X, y, symptom_names, label_encoder


def load_testing_data(label_encoder):
    """
    Load Testing.csv using the same label encoder from training.

    Args:
        label_encoder: LabelEncoder fitted on training data

    Returns:
        X_test: numpy array of shape (n_samples, 132)
        y_test: numpy array of encoded labels
    """
    df = pd.read_csv(DATA_DIR / "Testing.csv")

    # Strip whitespace from disease names
    df["prognosis"] = df["prognosis"].str.strip()

    X_test = df.drop(columns=["prognosis"]).values.astype(np.float32)
    y_test = label_encoder.transform(df["prognosis"])

    return X_test, y_test


def build_symptom_vocabulary():
    """
    Extract unique symptom text strings from DiseaseAndSymptoms.csv.
    These are natural language symptom names (e.g., "skin rash", "itching").

    Returns:
        symptoms: set of unique symptom strings
        symptom_to_column: dict mapping symptom text to Training.csv column name
    """
    symptoms = set()

    with open(DATA_DIR / "DiseaseAndSymptoms.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for i in range(1, 18):
                val = row[f"Symptom{i}"].strip()
                if val:
                    symptoms.add(val)

    # Create mapping from text symptoms to column names
    # Text: "skin rash" -> Column: "skin_rash"
    symptom_to_column = {}
    for s in symptoms:
        col_name = s.replace(" ", "_")
        symptom_to_column[s] = col_name

    return symptoms, symptom_to_column


def load_medicine_database():
    """
    Load Medicine_Details.csv into a pandas DataFrame.

    Returns:
        DataFrame with medicine details
    """
    df = pd.read_csv(DATA_DIR / "Medicine_Details.csv", encoding="utf-8", quotechar='"')
    # Ensure review columns are numeric
    for col in ['Excellent Review %', 'Average Review %', 'Poor Review %']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(33)
    return df


def get_medicines_for_disease(disease_name, medicines_df, top_k=5):
    """
    Find medicines relevant to a given disease by searching the "Uses" column
    for keywords associated with the disease.

    Args:
        disease_name: Name of the disease (must match DISEASE_TO_KEYWORDS keys)
        medicines_df: DataFrame from load_medicine_database()
        top_k: Number of medicines to return

    Returns:
        List of dicts with medicine details, sorted by review quality
    """
    keywords = DISEASE_TO_KEYWORDS.get(disease_name, [])

    if not keywords:
        # Fallback: use disease name words as keywords
        keywords = disease_name.lower().replace("(", " ").replace(")", " ").split()

    # Search for medicines where Uses contains any keyword
    matches = []
    for _, row in medicines_df.iterrows():
        uses_lower = str(row["Uses"]).lower()
        if any(kw in uses_lower for kw in keywords):
            # Get review values safely
            try:
                excellent = float(row["Excellent Review %"]) if pd.notna(row["Excellent Review %"]) else 33
                average = float(row["Average Review %"]) if pd.notna(row["Average Review %"]) else 33
                poor = float(row["Poor Review %"]) if pd.notna(row["Poor Review %"]) else 34
            except:
                excellent, average, poor = 33, 33, 34

            quality_score = excellent - poor + (average * 0.5)

            matches.append({
                "name": row["Medicine Name"],
                "composition": row["Composition"],
                "uses": row["Uses"],
                "side_effects": row["Side_effects"],
                "image_url": row["Image URL"],
                "manufacturer": row["Manufacturer"],
                "excellent_review": excellent,
                "average_review": average,
                "poor_review": poor,
                "quality_score": quality_score
            })

    # Sort by quality score and return top_k
    matches.sort(key=lambda x: x["quality_score"], reverse=True)
    return matches[:top_k]


def get_symptom_column_mapping():
    """
    Create a mapping from natural language symptom text to Training.csv column names.
    Also includes the reverse mapping.

    Returns:
        text_to_col: dict mapping "skin rash" -> "skin_rash"
        col_to_text: dict mapping "skin_rash" -> "skin rash"
    """
    symptoms, symptom_to_column = build_symptom_vocabulary()

    text_to_col = symptom_to_column
    col_to_text = {v: k for k, v in symptom_to_column.items()}

    return text_to_col, col_to_text


# Disease information database with severity, description, and precautions
DISEASE_INFO = {
    "(vertigo) Paroymsal  Positional Vertigo": {
        "severity": "Moderate",
        "description": "A type of dizziness caused by certain head movements, occurring when tiny calcium crystals in the inner ear become dislodged.",
        "precautions": ["Avoid sudden head movements", "Sleep with head elevated", "Avoid bending over", "Move slowly when getting up"],
        "specialist": "ENT Specialist / Neurologist"
    },
    "AIDS": {
        "severity": "Critical",
        "description": "Acquired Immunodeficiency Syndrome, a chronic condition caused by HIV that damages the immune system.",
        "precautions": ["Take antiretroviral medications", "Regular medical checkups", "Practice safe behaviors", "Maintain good nutrition"],
        "specialist": "Infectious Disease Specialist"
    },
    "Acne": {
        "severity": "Mild",
        "description": "A skin condition that occurs when hair follicles become plugged with oil and dead skin cells, causing pimples.",
        "precautions": ["Keep face clean", "Avoid touching face", "Use non-comedogenic products", "Stay hydrated"],
        "specialist": "Dermatologist"
    },
    "Alcoholic hepatitis": {
        "severity": "Severe",
        "description": "Liver inflammation caused by excessive alcohol consumption over time.",
        "precautions": ["Stop alcohol consumption", "Follow a healthy diet", "Regular liver function tests", "Avoid hepatotoxic drugs"],
        "specialist": "Hepatologist / Gastroenterologist"
    },
    "Allergy": {
        "severity": "Mild to Moderate",
        "description": "An immune system response to a foreign substance that isn't typically harmful to the body.",
        "precautions": ["Identify and avoid triggers", "Carry antihistamines", "Wear medical alert bracelet", "Keep environment clean"],
        "specialist": "Allergist / Immunologist"
    },
    "Arthritis": {
        "severity": "Moderate to Severe",
        "description": "Inflammation of one or more joints, causing pain, swelling, and stiffness.",
        "precautions": ["Regular exercise", "Maintain healthy weight", "Protect joints", "Apply hot/cold therapy"],
        "specialist": "Rheumatologist"
    },
    "Bronchial Asthma": {
        "severity": "Moderate to Severe",
        "description": "A condition in which airways narrow and swell, producing extra mucus and making breathing difficult.",
        "precautions": ["Avoid triggers", "Use inhalers as prescribed", "Monitor peak flow", "Have action plan ready"],
        "specialist": "Pulmonologist"
    },
    "Cervical spondylosis": {
        "severity": "Moderate",
        "description": "Age-related wear and tear affecting the spinal disks in the neck.",
        "precautions": ["Maintain good posture", "Regular neck exercises", "Use ergonomic furniture", "Avoid prolonged screen time"],
        "specialist": "Orthopedist / Neurologist"
    },
    "Chicken pox": {
        "severity": "Mild to Moderate",
        "description": "A highly contagious viral infection causing an itchy, blister-like rash.",
        "precautions": ["Isolate patient", "Keep skin clean", "Avoid scratching", "Use calamine lotion"],
        "specialist": "General Physician / Pediatrician"
    },
    "Chronic cholestasis": {
        "severity": "Moderate to Severe",
        "description": "A condition where bile flow from the liver is reduced or blocked.",
        "precautions": ["Low-fat diet", "Avoid alcohol", "Regular monitoring", "Take prescribed medications"],
        "specialist": "Hepatologist"
    },
    "Common Cold": {
        "severity": "Mild",
        "description": "A viral infection of the nose and throat, usually harmless.",
        "precautions": ["Rest adequately", "Stay hydrated", "Wash hands frequently", "Avoid close contact with others"],
        "specialist": "General Physician"
    },
    "Dengue": {
        "severity": "Severe",
        "description": "A mosquito-borne viral infection causing high fever and flu-like symptoms.",
        "precautions": ["Monitor platelet count", "Stay hydrated", "Rest completely", "Avoid aspirin/NSAIDs"],
        "specialist": "Infectious Disease Specialist"
    },
    "Diabetes": {
        "severity": "Moderate to Severe",
        "description": "A metabolic disease causing high blood sugar due to insulin problems.",
        "precautions": ["Monitor blood sugar", "Follow diabetic diet", "Regular exercise", "Take medications on time"],
        "specialist": "Endocrinologist"
    },
    "Dimorphic hemmorhoids(piles)": {
        "severity": "Mild to Moderate",
        "description": "Swollen blood vessels in the rectal area causing discomfort and bleeding.",
        "precautions": ["High-fiber diet", "Stay hydrated", "Avoid straining", "Regular exercise"],
        "specialist": "Proctologist / General Surgeon"
    },
    "Drug Reaction": {
        "severity": "Moderate to Critical",
        "description": "An adverse reaction to a medication, ranging from mild rashes to severe anaphylaxis.",
        "precautions": ["Stop the medication", "Seek immediate care", "Document the reaction", "Inform all doctors"],
        "specialist": "Allergist / Emergency Medicine"
    },
    "Fungal infection": {
        "severity": "Mild to Moderate",
        "description": "An infection caused by fungi, commonly affecting skin, nails, or other areas.",
        "precautions": ["Keep area dry", "Wear loose clothing", "Don't share personal items", "Complete treatment course"],
        "specialist": "Dermatologist"
    },
    "GERD": {
        "severity": "Moderate",
        "description": "Gastroesophageal reflux disease, where stomach acid frequently flows back into the esophagus.",
        "precautions": ["Avoid trigger foods", "Eat smaller meals", "Don't lie down after eating", "Elevate head while sleeping"],
        "specialist": "Gastroenterologist"
    },
    "Gastroenteritis": {
        "severity": "Mild to Moderate",
        "description": "Inflammation of the stomach and intestines, typically resulting from bacterial or viral infection.",
        "precautions": ["Stay hydrated", "Eat bland foods", "Rest adequately", "Practice good hygiene"],
        "specialist": "Gastroenterologist"
    },
    "Heart attack": {
        "severity": "Critical",
        "description": "A medical emergency where blood flow to part of the heart muscle is blocked.",
        "precautions": ["Call emergency immediately", "Chew aspirin if advised", "Stay calm", "Don't drive yourself"],
        "specialist": "Cardiologist / Emergency Medicine"
    },
    "Hepatitis B": {
        "severity": "Severe",
        "description": "A serious liver infection caused by the hepatitis B virus.",
        "precautions": ["Get vaccinated", "Avoid alcohol", "Practice safe behaviors", "Regular liver monitoring"],
        "specialist": "Hepatologist"
    },
    "Hepatitis C": {
        "severity": "Severe",
        "description": "A viral infection that causes liver inflammation and can lead to serious liver damage.",
        "precautions": ["Antiviral treatment", "Avoid alcohol", "Don't share needles", "Regular monitoring"],
        "specialist": "Hepatologist"
    },
    "Hepatitis D": {
        "severity": "Severe",
        "description": "A liver infection caused by the hepatitis D virus, only occurs with hepatitis B.",
        "precautions": ["Hepatitis B vaccination", "Avoid alcohol", "Regular liver tests", "Safe practices"],
        "specialist": "Hepatologist"
    },
    "Hepatitis E": {
        "severity": "Moderate to Severe",
        "description": "A liver disease caused by the hepatitis E virus, usually spread through contaminated water.",
        "precautions": ["Drink clean water", "Good sanitation", "Avoid raw meat", "Rest and hydrate"],
        "specialist": "Hepatologist / Gastroenterologist"
    },
    "Hypertension": {
        "severity": "Moderate to Severe",
        "description": "High blood pressure, a condition where the force of blood against artery walls is too high.",
        "precautions": ["Reduce salt intake", "Regular exercise", "Maintain healthy weight", "Monitor BP regularly"],
        "specialist": "Cardiologist"
    },
    "Hyperthyroidism": {
        "severity": "Moderate",
        "description": "A condition where the thyroid gland produces too much thyroid hormone.",
        "precautions": ["Take medications regularly", "Regular thyroid tests", "Manage stress", "Adequate rest"],
        "specialist": "Endocrinologist"
    },
    "Hypoglycemia": {
        "severity": "Moderate to Severe",
        "description": "A condition where blood sugar drops below normal levels.",
        "precautions": ["Carry glucose tablets", "Regular meals", "Monitor blood sugar", "Know warning signs"],
        "specialist": "Endocrinologist"
    },
    "Hypothyroidism": {
        "severity": "Moderate",
        "description": "A condition where the thyroid gland doesn't produce enough thyroid hormone.",
        "precautions": ["Take thyroid medication", "Regular blood tests", "Balanced diet", "Exercise regularly"],
        "specialist": "Endocrinologist"
    },
    "Impetigo": {
        "severity": "Mild",
        "description": "A highly contagious bacterial skin infection, mostly affecting infants and children.",
        "precautions": ["Keep sores clean", "Don't share items", "Wash hands frequently", "Complete antibiotics"],
        "specialist": "Dermatologist / Pediatrician"
    },
    "Jaundice": {
        "severity": "Moderate to Severe",
        "description": "A condition causing yellowing of skin and eyes due to high bilirubin levels.",
        "precautions": ["Rest adequately", "Stay hydrated", "Avoid alcohol", "Follow prescribed diet"],
        "specialist": "Hepatologist / Gastroenterologist"
    },
    "Malaria": {
        "severity": "Severe",
        "description": "A mosquito-borne disease caused by parasites, causing high fever and chills.",
        "precautions": ["Complete antimalarial course", "Use mosquito nets", "Stay hydrated", "Monitor for complications"],
        "specialist": "Infectious Disease Specialist"
    },
    "Migraine": {
        "severity": "Moderate",
        "description": "A neurological condition causing intense, debilitating headaches often with nausea.",
        "precautions": ["Identify triggers", "Maintain sleep schedule", "Stay hydrated", "Manage stress"],
        "specialist": "Neurologist"
    },
    "Osteoarthristis": {
        "severity": "Moderate to Severe",
        "description": "The most common form of arthritis, caused by wear and tear of joint cartilage.",
        "precautions": ["Low-impact exercise", "Maintain healthy weight", "Use joint support", "Physical therapy"],
        "specialist": "Rheumatologist / Orthopedist"
    },
    "Paralysis (brain hemorrhage)": {
        "severity": "Critical",
        "description": "Loss of muscle function due to bleeding in the brain.",
        "precautions": ["Immediate medical attention", "Rehabilitation therapy", "Prevent pressure sores", "Regular monitoring"],
        "specialist": "Neurologist / Neurosurgeon"
    },
    "Peptic ulcer diseae": {
        "severity": "Moderate",
        "description": "Open sores that develop on the inside lining of the stomach and small intestine.",
        "precautions": ["Avoid NSAIDs", "Quit smoking", "Limit alcohol", "Eat regular meals"],
        "specialist": "Gastroenterologist"
    },
    "Pneumonia": {
        "severity": "Moderate to Severe",
        "description": "An infection that inflames the air sacs in one or both lungs.",
        "precautions": ["Complete antibiotics", "Rest adequately", "Stay hydrated", "Use humidifier"],
        "specialist": "Pulmonologist"
    },
    "Psoriasis": {
        "severity": "Mild to Moderate",
        "description": "A skin disease causing red, itchy, scaly patches, commonly on knees, elbows, and scalp.",
        "precautions": ["Moisturize regularly", "Avoid triggers", "Manage stress", "Protect skin from injury"],
        "specialist": "Dermatologist"
    },
    "Tuberculosis": {
        "severity": "Severe",
        "description": "A serious bacterial infection that mainly affects the lungs.",
        "precautions": ["Complete full treatment", "Isolate if infectious", "Cover mouth when coughing", "Good ventilation"],
        "specialist": "Pulmonologist / Infectious Disease"
    },
    "Typhoid": {
        "severity": "Severe",
        "description": "A bacterial infection spread through contaminated food and water.",
        "precautions": ["Complete antibiotics", "Strict hygiene", "Eat safe food/water", "Get vaccinated"],
        "specialist": "Infectious Disease Specialist"
    },
    "Urinary tract infection": {
        "severity": "Mild to Moderate",
        "description": "An infection in any part of the urinary system, most commonly in the bladder.",
        "precautions": ["Stay hydrated", "Urinate frequently", "Complete antibiotics", "Good hygiene"],
        "specialist": "Urologist"
    },
    "Varicose veins": {
        "severity": "Mild to Moderate",
        "description": "Enlarged, twisted veins usually appearing in the legs.",
        "precautions": ["Elevate legs", "Avoid prolonged standing", "Wear compression stockings", "Regular exercise"],
        "specialist": "Vascular Surgeon"
    },
    "hepatitis A": {
        "severity": "Moderate",
        "description": "A highly contagious liver infection caused by the hepatitis A virus.",
        "precautions": ["Get vaccinated", "Practice good hygiene", "Avoid contaminated food/water", "Rest and hydrate"],
        "specialist": "Hepatologist / Gastroenterologist"
    },
}


def get_disease_info(disease_name):
    """
    Get detailed information about a disease.

    Args:
        disease_name: Name of the disease

    Returns:
        dict with severity, description, precautions, and specialist info
    """
    return DISEASE_INFO.get(disease_name, {
        "severity": "Unknown",
        "description": "Information not available for this condition.",
        "precautions": ["Consult a healthcare professional"],
        "specialist": "General Physician"
    })
