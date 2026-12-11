"""Settings and schema for Samiksha. Every other file imports from here."""
import os
from dotenv import load_dotenv

load_dotenv()  # reads .env so the key never sits in code

# ---- LLM settings: comment one block, uncomment the other to switch ----
BASE_URL = "https://api.groq.com/openai/v1"
MODEL = "qwen/qwen3.8-27b"
API_KEY = os.getenv("GROQ_API_KEY", "")

# BASE_URL = "http://localhost:11434/v1"   # Ollama runs locally, no cloud
# MODEL = "qwen3:4b"                       # small enough for 4 GB VRAM
# API_KEY = "ollama"                       # client needs some value, Ollama ignores it

TEMPERATURE = 0      # 0 = same input gives the same output, needed for evaluation
RETRY_WAIT_SEC = 5   # wait this long, then retry once on a rate limit

# ---- File paths ----
TURNS_CSV = "logs/turns.csv"           # real calls from Sahayak
SAMPLE_CSV = "data/sample_calls.csv"   # fake calls for testing
LABELS_CSV = "data/labels.csv"         # my hand-written answers
EXTRACTED_CSV = "output/extracted.csv"
MISTAKES_CSV = "output/mistakes.csv"
ACCURACY_CSV = "output/accuracy.csv"   # app.py reads this to draw its chart
ACCURACY_PNG = "output/accuracy.png"

# ---- Schema: fields with a fixed list of allowed values ----
ALLOWED = {
    "intent": ["book", "reschedule", "cancel", "enquiry", "other"],
    "call_successful": ["yes", "no"],
    "language": ["hindi", "english", "hinglish"],
    "sentiment": ["positive", "neutral", "negative"],
    "failure_mode": ["none", "misheard", "wrong_tool", "no_confirmation",
                     "off_topic", "agent_confused", "caller_dropped"],
}

# ---- Schema: fields that must match a pattern (regex) ----
PATTERNS = {
    "phone": r"^\d{10}$",                    # exactly 10 digits
    "date": r"^\d{4}-\d{2}-\d{2}$",          # YYYY-MM-DD
    "time": r"^([01]\d|2[0-3]):[0-5]\d$",    # HH:MM, 24-hour
}

# ---- Schema: free text, no validation except "not empty" ----
FREE_TEXT = ["patient_name", "doctor", "summary"]

# Output column order, also used when comparing with labels
FIELDS = ["intent", "call_successful", "patient_name", "phone", "doctor",
          "date", "time", "language", "sentiment", "failure_mode", "summary"]

# summary is a sentence, so exact-match accuracy makes no sense for it
SCORED_FIELDS = [f for f in FIELDS if f != "summary"]
