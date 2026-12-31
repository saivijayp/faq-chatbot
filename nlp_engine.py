"""
NLP Matching Engine for the College FAQ Chatbot.

Uses:
1. NLTK for text preprocessing (lowercasing, punctuation removal,
   tokenization, stopword removal, and Porter stemming).
2. Scikit-learn's TfidfVectorizer to convert text into numerical vectors.
3. Scikit-learn's Cosine Similarity to find the closest matching FAQ.
"""

import json
import os
import re
import string
from typing import Dict, List, Set

import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Exact fallback message required when no FAQ matches well enough
FALLBACK_MESSAGE = (
    "Sorry, I couldn't understand your question. Please try asking differently."
)

# Small built-in stopword fallback used only if NLTK's stopwords corpus
# cannot be loaded (for example, in an offline environment on first run).
FALLBACK_STOPWORDS: Set[str] = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "the", "this", "to", "what", "when", "where", "which", "who",
    "will", "with", "you", "your", "tell", "about", "get", "please",
}


def ensure_nltk_data() -> None:
    """Download required NLTK corpora quietly if they are not already present."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
    ]
    for path, package in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            try:
                nltk.download(package, quiet=True)
            except Exception:
                # Gracefully continue; fallback handlers will be used if offline
                pass


class FAQChatbotEngine:
    """Matches user questions to the most relevant predefined FAQ using TF-IDF."""

    def __init__(self, faq_file_path: str, similarity_threshold: float = 0.20):
        self.faq_file_path = faq_file_path
        self.similarity_threshold = similarity_threshold
        self.stemmer = PorterStemmer()

        ensure_nltk_data()
        self.stop_words = self._load_stopwords()
        self.faqs: List[Dict] = self._load_faqs()

        # Preprocess each FAQ by combining its question and helper keywords
        # so the chatbot understands varied student phrasings.
        self.processed_corpus = [
            self.preprocess_text(f"{faq['question']} {faq.get('keywords', '')}")
            for faq in self.faqs
        ]

        # Build the TF-IDF vectorizer and transform all FAQ documents
        self.vectorizer = TfidfVectorizer()
        self.faq_vectors = self.vectorizer.fit_transform(self.processed_corpus)

    def _load_stopwords(self) -> Set[str]:
        """Load English stopwords from NLTK, with a safe fallback set."""
        try:
            return set(stopwords.words("english"))
        except LookupError:
            return FALLBACK_STOPWORDS

    def _load_faqs(self) -> List[Dict]:
        """Read the FAQ dataset from a JSON file."""
        if not os.path.exists(self.faq_file_path):
            raise FileNotFoundError(f"FAQ dataset not found at: {self.faq_file_path}")
        with open(self.faq_file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def preprocess_text(self, text: str) -> str:
        """
        Clean and normalize text:
        1. Convert to lowercase
        2. Remove punctuation and extra symbols
        3. Tokenize into individual words (using NLTK)
        4. Remove stopwords (common filler words like 'is', 'the', 'what')
        5. Stem words to their root form (e.g., 'exams' -> 'exam')
        """
        if not text:
            return ""

        # Step 1: Lowercase
        text = text.lower()

        # Step 2: Remove punctuation (replace with space so words don't merge)
        translator = str.maketrans(string.punctuation, " " * len(string.punctuation))
        text = text.translate(translator)
        text = re.sub(r"[^a-z0-9\s]", " ", text)

        # Step 3: Tokenize with NLTK (fallback to simple split if punkt is absent)
        try:
            tokens = word_tokenize(text)
        except LookupError:
            tokens = text.split()

        # Step 4 & 5: Remove stopwords and apply Porter stemming
        cleaned_tokens = [
            self.stemmer.stem(token)
            for token in tokens
            if token not in self.stop_words and len(token) > 1
        ]

        return " ".join(cleaned_tokens)

    def get_answer(self, user_question: str) -> Dict:
        """
        Compare the user's question with all FAQ vectors using Cosine Similarity
        and return the best matching answer (or the fallback message).
        """
        cleaned_query = self.preprocess_text(user_question)

        # If nothing meaningful remains after preprocessing, return fallback
        if not cleaned_query.strip():
            return {
                "matched": False,
                "answer": FALLBACK_MESSAGE,
                "matched_question": None,
                "category": None,
                "similarity": 0.0,
            }

        # Convert the cleaned user question into a TF-IDF vector
        query_vector = self.vectorizer.transform([cleaned_query])

        # Calculate cosine similarity between the user query and every FAQ
        similarity_scores = cosine_similarity(query_vector, self.faq_vectors).flatten()

        # Find the index and score of the highest similarity match
        best_index = int(similarity_scores.argmax())
        best_score = float(similarity_scores[best_index])

        # Return the matched FAQ only if it meets the similarity threshold
        if best_score < self.similarity_threshold:
            return {
                "matched": False,
                "answer": FALLBACK_MESSAGE,
                "matched_question": None,
                "category": None,
                "similarity": round(best_score, 4),
            }

        best_faq = self.faqs[best_index]
        return {
            "matched": True,
            "answer": best_faq["answer"],
            "matched_question": best_faq["question"],
            "category": best_faq["category"],
            "similarity": round(best_score, 4),
        }

    def get_categories(self) -> List[str]:
        """Return unique FAQ categories while preserving their original order."""
        seen = set()
        categories = []
        for faq in self.faqs:
            cat = faq["category"]
            if cat not in seen:
                seen.add(cat)
                categories.append(cat)
        return categories
