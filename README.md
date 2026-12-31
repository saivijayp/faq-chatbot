# CampusAssist — College FAQ Chatbot

A beginner-friendly **FAQ Chatbot** built as an internship mini project using **Python Flask**, **NLTK**, **Scikit-learn** (TF-IDF & Cosine Similarity), and a responsive **HTML/CSS/JavaScript** chat interface.

No paid APIs or external AI services are used — all question matching runs locally on your computer.

---

## Features

- Clean, responsive chat interface (desktop & mobile) with a light blue-and-purple theme
- Welcome message displayed automatically when the chatbot opens
- User messages on the right, bot responses with avatar icon on the left
- Message timestamps, matched FAQ preview, and similarity percentage badge
- Quick-suggestion question chips for easy testing
- **Clear Chat** button to reset the conversation
- Empty-input validation on both frontend and backend
- 27 predefined **College & Student FAQs** covering:
  - College admission
  - Course details
  - Fees structure
  - Examination schedules
  - Attendance requirements
  - Library facilities
  - Hostel facilities
  - Placement opportunities
  - Scholarships
  - Contact information
- Exact fallback reply for unmatched queries:
  `"Sorry, I couldn't understand your question. Please try asking differently."`

---

## Project Structure

```text
college-faq-chatbot/
├── app.py                  # Flask backend server and API routes
├── nlp_engine.py           # NLTK preprocessing, TF-IDF vectorization & Cosine Similarity
├── requirements.txt        # Python dependencies
├── README.md               # Setup guide & NLP explanation
├── data/
│   └── faqs.json           # 27 predefined College & Student FAQs
├── templates/
│   └── index.html          # Chatbot HTML template
└── static/
    ├── css/
    │   └── style.css       # Light blue & purple responsive styles
    └── js/
        └── chat.js         # Chat interaction, timestamps & API calls
```

---

## How to Install Dependencies

1. Open a terminal inside the project folder (`college-faq-chatbot`).
2. *(Recommended)* Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

4. *(Optional)* Download the NLTK datasets in advance (the app also downloads them automatically on first run):
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"
   ```

---

## How to Run the Project Locally

1. Start the Flask backend server:
   ```bash
   python app.py
   ```
2. Open your web browser and visit:
   ```text
   http://127.0.0.1:5000
   ```
3. Type any college-related question (or click a suggestion chip) to test the chatbot.

---

## How It Works (NLP, TF-IDF & Cosine Similarity)

### 1. NLP Text Preprocessing (`nltk`)
Before comparing text, both the stored FAQ entries and the user's question are cleaned so small wording differences do not hurt matching:
- **Lowercasing:** `"Fees?"` and `"fees"` are treated identically.
- **Punctuation Removal:** Symbols like `?`, `.`, `!`, and `,` are stripped out.
- **Tokenization:** Sentences are split into individual words (tokens) using NLTK's `word_tokenize`.
- **Stopword Removal:** Common filler words like `"is"`, `"the"`, `"what"`, `"for"`, and `"can"` are removed using NLTK's English stopwords list so important keywords stand out.
- **Stemming:** NLTK's `PorterStemmer` reduces related words to a common root (for example, `"exams"` → `"exam"`, `"scholarships"` → `"scholarship"`, `"applying"` → `"appli"`).

### 2. TF-IDF Vectorization (`scikit-learn`)
Computers cannot compare raw text directly, so `TfidfVectorizer` converts each cleaned FAQ and the user's question into a numerical vector:
- **TF (Term Frequency):** How often a word appears in a specific FAQ.
- **IDF (Inverse Document Frequency):** Gives higher weight to rare, informative words (like `"hostel"` or `"scholarship"`) and lower weight to words appearing across many FAQs.

### 3. Cosine Similarity (`scikit-learn`)
`cosine_similarity` measures the angle between the user question's TF-IDF vector and every FAQ's vector, producing a score between **0.0** (no overlap) and **1.0** (identical direction):
- The FAQ with the **highest score** is selected.
- If that score is at or above the threshold (`0.20`), the chatbot returns that FAQ's answer.
- If it falls below `0.20`, the chatbot returns:
  `"Sorry, I couldn't understand your question. Please try asking differently."`
