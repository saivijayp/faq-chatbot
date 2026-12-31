"""
Flask Backend Server for the College FAQ Chatbot.

Routes:
- GET  /          : Serves the chatbot web interface (index.html).
- POST /api/chat  : Accepts a user question in JSON and returns the best FAQ answer.
- GET  /api/faqs  : Returns the FAQ categories and sample questions for quick hints.
"""

import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from nlp_engine import FAQChatbotEngine

app = Flask(__name__)

# Locate the FAQ dataset relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAQ_PATH = os.path.join(BASE_DIR, "data", "faqs.json")

# Initialize the NLP matching engine once at server startup
chatbot_engine = FAQChatbotEngine(faq_file_path=FAQ_PATH, similarity_threshold=0.20)


@app.route("/")
def home():
    """Render the main chatbot page."""
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """Handle incoming chat messages and return a similarity-matched response."""
    data = request.get_json(silent=True) or {}
    user_message = str(data.get("message", "")).strip()

    # Validate empty input on the server side
    if not user_message:
        return (
            jsonify(
                {
                    "error": "Please enter a question before sending.",
                    "timestamp": datetime.now().strftime("%I:%M %p"),
                }
            ),
            400,
        )

    # Match the user's question against the FAQ dataset
    result = chatbot_engine.get_answer(user_message)
    result["timestamp"] = datetime.now().strftime("%I:%M %p")
    return jsonify(result)


@app.route("/api/faqs", methods=["GET"])
def get_faqs():
    """Return available FAQ categories and total question count."""
    return jsonify(
        {
            "total": len(chatbot_engine.faqs),
            "categories": chatbot_engine.get_categories(),
            "suggestions": [
                "How can I apply for admission?",
                "What is the fee structure?",
                "What is the minimum attendance?",
                "What are the library timings?",
                "Are hostel facilities available?",
                "Tell me about campus placements",
                "What scholarships are available?",
                "How can I contact the college?",
            ],
        }
    )


if __name__ == "__main__":
    # Run the local Flask development server
    app.run(host="127.0.0.1", port=5000, debug=True)
