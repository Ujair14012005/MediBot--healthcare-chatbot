"""
NLP engine for extracting symptoms from natural language user input.
Uses TF-IDF with character n-grams for fuzzy symptom matching.
"""

import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SymptomExtractor:
    """
    Extracts symptoms from free-form text input using TF-IDF similarity matching.

    The extractor uses character n-grams (2-4) to handle:
    - Typos and misspellings
    - Partial matches
    - Different phrasings of the same symptom
    """

    def __init__(self, symptom_vocabulary, symptom_names, similarity_threshold=0.4):
        """
        Initialize the symptom extractor.

        Args:
            symptom_vocabulary: Set of known symptom text strings (e.g., "skin rash", "itching")
            symptom_names: List of column names from Training.csv (ordered, for binary vector)
            similarity_threshold: Minimum cosine similarity to consider a match (0.0 to 1.0)
        """
        self.symptom_vocabulary = list(symptom_vocabulary)
        self.symptom_names = symptom_names
        self.similarity_threshold = similarity_threshold

        # Create mapping from text symptoms to column indices
        self.text_to_col = {s: s.replace(" ", "_") for s in self.symptom_vocabulary}
        self.col_to_idx = {col: idx for idx, col in enumerate(symptom_names)}

        # Build TF-IDF vectorizer using character n-grams
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(2, 4),
            lowercase=True
        )

        # Fit on known symptoms
        self.symptom_vectors = self.vectorizer.fit_transform(self.symptom_vocabulary)

    def preprocess_input(self, text):
        """
        Preprocess user input text.

        Args:
            text: Raw user input string

        Returns:
            Cleaned and normalized text
        """
        # Convert to lowercase
        text = text.lower()

        # Replace common separators with commas
        text = re.sub(r"\band\b", ",", text)
        text = re.sub(r"\bwith\b", ",", text)
        text = re.sub(r"\balso\b", ",", text)
        text = re.sub(r";", ",", text)

        # Remove filler words
        text = re.sub(r"\bi have\b", "", text)
        text = re.sub(r"\bi am having\b", "", text)
        text = re.sub(r"\bi feel\b", "", text)
        text = re.sub(r"\bfeeling\b", "", text)
        text = re.sub(r"\bsuffering from\b", "", text)
        text = re.sub(r"\bexperiencing\b", "", text)

        # Clean up extra whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def extract_candidates(self, text):
        """
        Split preprocessed text into candidate symptom phrases.

        Args:
            text: Preprocessed text

        Returns:
            List of candidate phrases
        """
        # Split by commas
        candidates = [c.strip() for c in text.split(",")]

        # Filter out empty strings and very short phrases
        candidates = [c for c in candidates if len(c) >= 3]

        return candidates

    def match_symptoms(self, candidates):
        """
        Match candidate phrases to known symptoms using TF-IDF similarity.

        Args:
            candidates: List of candidate symptom phrases

        Returns:
            List of tuples (matched_symptom, confidence_score)
        """
        if not candidates:
            return []

        # Vectorize candidates
        candidate_vectors = self.vectorizer.transform(candidates)

        # Compute similarities
        similarities = cosine_similarity(candidate_vectors, self.symptom_vectors)

        matched = []
        seen = set()

        for i, candidate in enumerate(candidates):
            # Find best matching symptom for this candidate
            best_idx = np.argmax(similarities[i])
            best_score = similarities[i][best_idx]

            if best_score >= self.similarity_threshold:
                symptom = self.symptom_vocabulary[best_idx]
                if symptom not in seen:
                    matched.append((symptom, float(best_score)))
                    seen.add(symptom)

        return matched

    def extract_symptoms(self, user_input):
        """
        Extract symptoms from user's natural language input.

        Args:
            user_input: Raw text describing symptoms

        Returns:
            matched_symptoms: List of (symptom_text, confidence) tuples
            binary_vector: numpy array of shape (132,) with 1s for matched symptoms
        """
        # Preprocess
        cleaned = self.preprocess_input(user_input)

        # Extract candidates
        candidates = self.extract_candidates(cleaned)

        # If no comma-separated phrases found, try splitting by spaces
        # and looking for multi-word matches
        if len(candidates) <= 1:
            words = cleaned.split()
            # Try 1, 2, and 3-word combinations
            candidates = []
            for i in range(len(words)):
                candidates.append(words[i])
                if i + 1 < len(words):
                    candidates.append(f"{words[i]} {words[i+1]}")
                if i + 2 < len(words):
                    candidates.append(f"{words[i]} {words[i+1]} {words[i+2]}")

        # Match to known symptoms
        matched_symptoms = self.match_symptoms(candidates)

        # Create binary vector
        binary_vector = np.zeros(len(self.symptom_names), dtype=np.float32)

        for symptom_text, _ in matched_symptoms:
            col_name = self.text_to_col.get(symptom_text)
            if col_name and col_name in self.col_to_idx:
                idx = self.col_to_idx[col_name]
                binary_vector[idx] = 1.0

        return matched_symptoms, binary_vector

    def get_symptom_suggestions(self, partial_input, top_k=5):
        """
        Get symptom suggestions based on partial input (for autocomplete).

        Args:
            partial_input: Partial symptom text
            top_k: Number of suggestions to return

        Returns:
            List of suggested symptom strings
        """
        if len(partial_input) < 2:
            return []

        partial_vector = self.vectorizer.transform([partial_input.lower()])
        similarities = cosine_similarity(partial_vector, self.symptom_vectors)[0]

        # Get top-k similar symptoms
        top_indices = np.argsort(similarities)[-top_k:][::-1]

        suggestions = []
        for idx in top_indices:
            if similarities[idx] > 0.2:  # Minimum threshold for suggestions
                suggestions.append(self.symptom_vocabulary[idx])

        return suggestions
