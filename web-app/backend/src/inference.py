"""
Inference engine for medical diagnosis.
Loads trained model and NLP components, provides prediction API.
"""

import torch
import numpy as np
import joblib
from pathlib import Path

from .model import DiseaseClassifier
from .nlp_engine import SymptomExtractor
from .data_utils import load_medicine_database, get_medicines_for_disease, get_disease_info


# Paths
PROJECT_DIR = Path(__file__).parent.parent
MODELS_DIR = PROJECT_DIR / "models"


class MedicalDiagnosisEngine:
    """
    Main inference engine that combines:
    - NLP symptom extraction from user text
    - Deep learning disease prediction
    - Medicine recommendation based on predicted disease
    """

    def __init__(self):
        """
        Initialize the diagnosis engine by loading all artifacts.
        """
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # Load model artifacts
        self._load_model()
        self._load_nlp_components()
        self._load_medicine_database()

    def _load_model(self):
        """Load the trained disease classification model."""
        # Load symptom names and label encoder
        self.symptom_names = joblib.load(MODELS_DIR / "symptom_list.pkl")
        self.label_encoder = joblib.load(MODELS_DIR / "label_encoder.pkl")

        # Initialize and load model
        self.model = DiseaseClassifier(
            input_dim=len(self.symptom_names),
            num_classes=len(self.label_encoder.classes_)
        )
        self.model.load_state_dict(
            torch.load(MODELS_DIR / "disease_model.pth", map_location=self.device, weights_only=True)
        )
        self.model.to(self.device)
        self.model.eval()

    def _load_nlp_components(self):
        """Load the NLP symptom extraction components."""
        symptom_vocabulary = joblib.load(MODELS_DIR / "symptom_vocabulary.pkl")
        vectorizer = joblib.load(MODELS_DIR / "tfidf_vectorizer.pkl")

        # Create symptom extractor
        self.symptom_extractor = SymptomExtractor(
            symptom_vocabulary=symptom_vocabulary,
            symptom_names=self.symptom_names,
            similarity_threshold=0.4
        )
        # Replace vectorizer with pre-fitted one
        self.symptom_extractor.vectorizer = vectorizer
        self.symptom_extractor.symptom_vectors = vectorizer.transform(symptom_vocabulary)

    def _load_medicine_database(self):
        """Load the medicine details database."""
        self.medicines_df = load_medicine_database()

    def predict(self, user_input, top_k=3, num_medicines=3):
        """
        Perform end-to-end prediction from user input.

        Args:
            user_input: Natural language description of symptoms
            top_k: Number of top disease predictions to return
            num_medicines: Number of medicine recommendations per disease

        Returns:
            dict with:
                - matched_symptoms: List of (symptom_text, confidence) tuples
                - predictions: List of dicts with disease name, confidence
                - medicines: Dict mapping disease name to list of medicine dicts
        """
        # Extract symptoms from user input
        matched_symptoms, binary_vector = self.symptom_extractor.extract_symptoms(user_input)

        # Check if any symptoms were matched
        if len(matched_symptoms) == 0:
            return {
                "matched_symptoms": [],
                "predictions": [],
                "medicines": {},
                "error": "No symptoms could be identified from your input. Please describe your symptoms more clearly."
            }

        # Convert to tensor and get predictions
        input_tensor = torch.FloatTensor(binary_vector).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.model(input_tensor)
            probabilities = torch.softmax(logits, dim=1)
            probs_np = probabilities.cpu().numpy()[0]

        # Get top-k predictions
        top_indices = np.argsort(probs_np)[-top_k:][::-1]

        predictions = []
        medicines = {}

        for idx in top_indices:
            disease_name = self.label_encoder.inverse_transform([idx])[0]
            confidence = float(probs_np[idx])

            # Get disease information
            disease_info = get_disease_info(disease_name)

            predictions.append({
                "disease": disease_name,
                "confidence": confidence,
                "severity": disease_info.get("severity", "Unknown"),
                "description": disease_info.get("description", ""),
                "precautions": disease_info.get("precautions", []),
                "specialist": disease_info.get("specialist", "General Physician")
            })

            # Get medicine recommendations for this disease
            disease_medicines = get_medicines_for_disease(
                disease_name,
                self.medicines_df,
                top_k=num_medicines
            )
            medicines[disease_name] = disease_medicines

        return {
            "matched_symptoms": matched_symptoms,
            "predictions": predictions,
            "medicines": medicines
        }

    def get_all_symptoms(self):
        """Get list of all known symptoms."""
        return list(self.symptom_extractor.symptom_vocabulary)

    def get_all_diseases(self):
        """Get list of all known diseases."""
        return list(self.label_encoder.classes_)

    def get_symptom_suggestions(self, partial_text, top_k=5):
        """Get symptom suggestions for autocomplete."""
        return self.symptom_extractor.get_symptom_suggestions(partial_text, top_k)
